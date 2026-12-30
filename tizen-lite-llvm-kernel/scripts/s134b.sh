[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && cat > /tmp/s134b.sh <<'EOS'
#!/bin/bash
# s134 (sudo, ~30 min): fix the LLVM-image boot crash in utpa2k (UtopiaOpen NULL+0x34).
# Cause (x70/x71): utopia.c includes utopia_driver_id_private.h only for CONFIG_CC_IS_CLANG (vendor clang design: real <X>Open strong, dummy
# = weak alias fallback). The real AUDIOOpen/CECOpen exist only as WEAK definitions in the vendor GCC prebuilt objects; two weak definitions ->
# the linker keeps the first (utopia.o) = the dummy (returns 0, no instance). Fix (s134b): for every <X>Open defined by a prebuilt object, the
# dummy alias becomes a weak DECLARATION (= the GCC path for that module): prebuilt present -> its function; absent -> NULL, skipped by
# autoRegisterModule's "&& MODULE_TYPE_X_FULL" check. The other dummies stay; the header is clang-only, GCC builds unchanged.
# Tree = mdp_core_mtk @14573863 + shelve 14601030 (checked by md5) + this fix; GBS against the A image's product repo (LLVM kernel-devel)
# + OBS 1225.1; checks: AUDIOOpen/CECOpen real in perf/debug/release utpa2k.ko, every Open real in the GCC (MODS) .ko also real here.
set -u
die() { echo "S134B_STOP: $*"; exit 1; }
sudo -n -v 2>/dev/null || die "sudo not active (start with sudo -v)"; ( while true; do sudo -n -v 2>/dev/null; sleep 60; done ) & KA=$!; trap 'kill $KA 2>/dev/null' EXIT
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; C4=DEV-Toolchain-Tizen_Lite; P="p4 -c $C4"; XB=14573863; OLD=14601030
MC='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_core_mtk'
AIMG=http://repos.vd.sec.samsung.net/priv/168.219.236.62:81/PRV/builds/b101/19784101/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.6/
MODS=http://repos.vd.sec.samsung.net/priv/168.219.246.249:81/PRV/builds/b253/19784253/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.5/
PROD=${AIMG}repos/product/armv7l/packages/
BASE=http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261225.1/repos/base/armv7l/packages/
SRC=$ROOT/gbs/s108d-20261225T054042Z/src/mdp_core_mtk; W29=$(ls -1d $ROOT/gbs/s129-* | tail -1)
W=$ROOT/gbs/s134b-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p $W/src $W/tmp || die "work dir"; exec > >(tee "$W/report.txt") 2>&1; echo "W $W"
AV=$(df -Pk "$W" | awk 'NR==2{print $4}'); echo "free $((AV/1024/1024)) GB"; [ "$AV" -gt 31457280 ] || die "need > 30 GB free"
$P login -s >/dev/null 2>&1 || die "p4 ticket expired: p4 -c $C4 login"
G="git -c core.hooksPath=/dev/null -c commit.gpgsign=false -c user.name=s134b -c user.email=s134b@localhost"
echo "== 1 tree = s108d tree; check it equals @$XB + shelve $OLD"
$G clone -q $SRC $W/src/mdp_core_mtk || die clone; T=$W/src/mdp_core_mtk; git -C $T status --porcelain | grep -q . && die "tree dirty"
SHF=$($P describe -s -S $OLD | sed -n 's/^\.\.\. \(\/\/[^#]*\)#.*/\1/p'); n=0; bad=0
for dp in $SHF; do rel=${dp#"$MC/"}; n=$((n+1)); [ "$($P print -q "$dp@=$OLD" | md5sum | cut -c1-32)" = "$(md5sum < "$T/$rel" | cut -c1-32)" ] || { bad=1; echo "   differs from shelve: $rel"; }; done
echo "   shelve $OLD files: $n, all equal in tree: $([ $bad = 0 ] && echo yes || echo NO)"; [ $bad = 0 ] || die "tree != shelve $OLD"
echo "== 2 fix: dummy alias -> weak declaration for every <X>Open defined by a prebuilt object"
python3 - $T <<'PY' || die patch
import os, re, subprocess, sys, glob
T = sys.argv[1]; B = T + '/X24UL/utopia3k'; H = B + '/mxlib/utopia_core/utopia_driver_id_private.h'
pre = set()
for o in glob.glob(B + '/projects/build/prebuilt_obj/6.12/MT5873/*/*.o_shipped'):
    if '/KASAN' in o or '/KBOT' in o: continue
    for l in subprocess.run(['nm', o], capture_output=True, text=True).stdout.split('\n'):
        m = re.match(r'^[0-9a-f]+ [TW] ([A-Za-z0-9_]+Open)$', l)
        if m: pre.add(m.group(1))
L = open(H).read().split('\n'); out = []; gone = []
for l in L:
    m = re.match(r'^\s*MS_U32\s+([A-Za-z0-9_]+Open)\s*\(.*__attribute__\(\(weak, alias\("([A-Za-z0-9_]+_DUMMY)"\)\)\);', l)
    if m and m.group(1) in pre:
        gone.append(m.group(1))
        out.append('/* %s is provided by a vendor GCC prebuilt object as a WEAK definition: a weak dummy alias here would be linked first and win. */' % m.group(1))
        out.append('/* Weak declaration instead (as in the GCC path): prebuilt present -> its function, absent -> NULL (skipped by autoRegisterModule). */')
        out.append(re.sub(r'__attribute__\(\(weak, alias\("[A-Za-z0-9_]+_DUMMY"\)\)\);', '__attribute__((weak));', l)); continue
    out.append(l)
print('   prebuilt objects (debug/perf/release) define: %s' % sorted(pre))
print('   dummy aliases turned into weak declarations: %s' % sorted(gone))
if not gone: sys.exit('nothing to remove')
open(H, 'w').write('\n'.join(out))
PY
( cd $T && $G add -A . && $G commit -q -m "s134 fix" ) || die commit; git -C $T diff HEAD~1 | grep -E '^[-+][^-+]' | cut -c1-200 | sed 's/^/   /'
echo "== 3 GBS (product = A image repo with the LLVM kernel-devel, base = OBS 1225.1)"
cp $W29/build.conf $W/build.conf || die build.conf
printf '[general]\nprofile = profile.x24\ntmpdir = %s\n[profile.x24]\nrepos = repo.product, repo.base\n[repo.product]\nurl = %s\n[repo.base]\nurl = %s\n' "$W/tmp" "$PROD" "$BASE" > $W/gbs.conf
T0=$(date +%s)
( cd $W/src && env -u CC -u CXX -u CFLAGS -u CXXFLAGS -u CPPFLAGS -u LDFLAGS -u MAKEFLAGS -u KCFLAGS no_proxy="${no_proxy:-}${no_proxy:+,}repos.vd.sec.samsung.net" NO_PROXY="${NO_PROXY:-}${NO_PROXY:+,}repos.vd.sec.samsung.net" \
  LC_ALL=C CCACHE_DISABLE=1 TMPDIR="$W/tmp" gbs -c "$W/gbs.conf" build -A armv7l -B "$W/GBS-ROOT" -D "$W/build.conf" --threads 1 --fallback-to-native > "$W/gbs.log" 2>&1; echo $? > $W/rc )
LG=$(ls -1d $W/GBS-ROOT/local/repos/*/armv7l/logs 2>/dev/null | head -1); RP=$(ls -1d $W/GBS-ROOT/local/repos/*/armv7l/RPMS 2>/dev/null | head -1)
echo "-- GBS_EXIT $(cat $W/rc) after $(( ($(date +%s)-T0)/60 )) min  success: $(ls $LG/success 2>/dev/null | tr '\n' ' ') fail: $(ls $LG/fail 2>/dev/null | tr '\n' ' ')"
if [ "$(cat $W/rc)" != 0 ]; then for lf in $LG/fail/*/log.txt; do sed -E 's/^\[ *[0-9.]+s\] ?//' $lf | grep -E 'error|Error [0-9]+' | awk '!s[$0]++' | head -15 | cut -c1-200 | sed 's/^/      /'; done; die "build failed"; fi
L=$(ls $LG/success/*/log.txt | head -1); echo "   kernel-devel in build root: $(grep -a -o 'installing tztv-kernel-devel-[^ ]*' $L | head -1); prebuilt lines: $(grep -a -c 'Add prebuilt obj : "perf"' $L)"
echo "== 4 checks: perf/debug/release utpa2k.ko vs the GCC (MODS) one"
X=$W/x; mkdir -p $X; for r in $RP/tztv-media-mtk-core-tv-*.rpm; do (cd $X && rpm2cpio $r | cpio -idmu --quiet 2>/dev/null); done
env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - $X "$MODS" $W <<'PY'; RC=$?
import gzip, os, re, struct, subprocess, sys, urllib.request, xml.etree.ElementTree as ET
X, MODS, W = sys.argv[1:4]
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=600).read()
M = '{http://linux.duke.edu/metadata/repo}'; C = '{http://linux.duke.edu/metadata/common}'
def opens(p):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    st = [i for i, s in enumerate(S) if s[1] == 2][0]; strt = S[S[st][6]][4]; fn = []
    for k in range(S[st][5] // 16):
        a, v, z, info, o, sh = struct.unpack_from('<IIIBBH', d, S[st][4] + k * 16)
        if info & 15 == 2 and sh: fn.append((d[strt + a:d.index(b'\0', strt + a)].decode('latin1'), sh, v, z))
    dum = {(sh, v) for nm, sh, v, z in fn if nm.endswith('_Open_DUMMY')}
    return {nm: ((sh, v) not in dum, z) for nm, sh, v, z in fn if nm.endswith('Open') and not nm.endswith('_DUMMY')}
pb = MODS + 'repos/product/armv7l/packages/'; md = ET.fromstring(g(pb + 'repodata/repomd.xml')); loc = {x.get('type'): x.find(M + 'location').get('href') for x in md.findall(M + 'data')}
raw = g(pb + loc['primary']); pr = ET.fromstring(gzip.decompress(raw) if loc['primary'].endswith('.gz') else raw); bad = 0
for v, rpm in (('perf', 'tztv-media-mtk-core-tv-perf'), ('release', 'tztv-media-mtk-core-tv-release'), ('debug', 'tztv-media-mtk-core-tv')):
    pk = [p for p in pr.findall(C + 'package') if p.find(C + 'name').text == rpm][0]; d = os.path.join(W, 'mods_' + v); os.makedirs(d, exist_ok=True)
    open(d + '/p.rpm', 'wb').write(g(pb + pk.find(C + 'location').get('href'))); subprocess.run('cd %s && rpm2cpio p.rpm | cpio -idmu --quiet 2>/dev/null' % d, shell=True)
    gk = opens('%s/lib/modules/linux/kernel/soc/%s/utpa2k.ko' % (d, v)); ck = opens('%s/lib/modules/linux/kernel/soc/%s/utpa2k.ko' % (X, v))
    greal = {n for n, (r, z) in gk.items() if r}; creal = {n for n, (r, z) in ck.items() if r}
    miss = sorted(greal - creal)
    print('   %-7s AUDIOOpen real %s (size %s), CECOpen real %s (size %s); Open real: GCC %d, new clang %d; real in GCC but not here: %s' % (v, ck.get('AUDIOOpen', (None,))[0], ck.get('AUDIOOpen', (0, 0))[1], ck.get('CECOpen', (None,))[0], ck.get('CECOpen', (0, 0))[1], len(greal), len(creal), miss or 'none'))
    bad += bool(miss) + (not ck.get('AUDIOOpen', (False,))[0]) + (not ck.get('CECOpen', (False,))[0])
print('S134B_CHECK %s' % ('OK' if not bad else 'FAIL')); sys.exit(0 if not bad else 3)
PY
[ $RC = 0 ] || die "checks failed; not shelved"
sudo rm -rf --one-file-system "${W:?}/GBS-ROOT/local/BUILD-ROOTS" "${W:?}/GBS-ROOT/local/cache"
echo "== 5 shelve the new mdp_core_mtk change (= $OLD + fix) on @$XB"
[ "$($P opened "$MC/..." 2>/dev/null | wc -l)" = 0 ] || die "files under mdp_core_mtk opened in $C4"
printf 'mdp_core_mtk_x24ul\t%s\n' "$MC" > $W/view.tsv; python3 $ROOT/bin/p4cl.py view $C4 $W/view.tsv >/dev/null || die view
printf 'TEST-ONLY: X24UL mdp_core_mtk @%s: LLVM build fixes + Utopia weak-alias fix (LLVM images boot)\n\nTEST-ONLY s134b (12-30): = shelve %s plus: utopia_driver_id_private.h (included by utopia.c only for CONFIG_CC_IS_CLANG): AUDIOOpen and CECOpen are weak declarations instead of weak aliases of the dummies. The vendor prebuilt objects define both as weak symbols; with two weak definitions the linker kept the first one (utopia.o) = the dummy, which returns 0 without an instance -> UtopiaOpen NULL pointer write at boot (utpa2k). As weak declarations they resolve to the prebuilt functions, or to NULL (skipped by autoRegisterModule) if a build has no prebuilts; the other dummies are unchanged. GCC builds do not include this header (unchanged). Verified: local GBS against the LLVM kernel-devel (QB 38405241 repo) + tizen-10.0-base-dev-llvm 20261225.1: AUDIOOpen/CECOpen are the real functions in perf/release/debug utpa2k.ko; every Open that is real in the GCC build is real here.\n' $XB $OLD > $W/c.desc
c=$(python3 $ROOT/bin/p4cl.py new $C4 $W/c.desc | tail -1); [ -n "$c" ] && [ -z "${c//[0-9]/}" ] || die "CL creation: $c"
for dp in $SHF; do rel=${dp#"$MC/"}; lp=$($P -ztag where "$dp" | sed -n 's/^\.\.\. path //p' | head -1)
  if $P files "$dp@$XB" >/dev/null 2>&1; then $P sync -q "$dp@$XB" >/dev/null 2>&1; $P edit -c $c "$dp" >/dev/null || die "edit $rel"; chmod u+w "$lp"; else mkdir -p "$(dirname "$lp")"; fi
  cp "$T/$rel" "$lp" || die "copy $rel"; $P files "$dp@$XB" >/dev/null 2>&1 || $P add -c $c "$dp" >/dev/null || die "add $rel"; done
$P shelve -c $c >/dev/null || die "shelve $c"; $P revert -k -c $c //... >/dev/null 2>&1
bad=0; for dp in $SHF; do rel=${dp#"$MC/"}; [ "$($P print -q "$dp@=$c" | md5sum | cut -c1-32)" = "$(md5sum < "$T/$rel" | cut -c1-32)" ] || { bad=1; echo "   MISMATCH $rel"; }
  [ "$($P print -q "$dp@=$c" | md5sum)" = "$($P print -q "$dp@=$OLD" | md5sum)" ] || echo "   differs from $OLD: $rel"; done
[ $bad = 0 ] || die "shelve $c content"; echo $c > $W/c.cl; echo "== shelve $c: $(echo "$SHF" | wc -w) files, md5 OK"
echo "S134B_DONE  mdp_core_mtk=$c (replaces $OLD in the LLVM-kernel manifests)"
EOS
chmod +x /tmp/s134b.sh && sha256sum /tmp/s134b.sh | cut -c1-12 && sudo -v && bash /tmp/s134b.sh
