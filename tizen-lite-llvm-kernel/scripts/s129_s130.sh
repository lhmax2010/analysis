[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && cat > /tmp/s129.sh <<'EOF'
#!/bin/bash
# s129 (sudo, ~40 min, 2 GBS in parallel): MLGO selector detection that really works (x53). Tree N = D tree (shelve 14609768) +
#  init/Kconfig: MLGO probe (inline $(success,...)) = -O2 compile of a 3-line C file with a call (runs the model); MLGO depends on the
#   probe without or with a selector; new hidden MLGO_INLINER_COMBINED (clang needs a selector); MLGO_INLINER_MODEL now has a prompt
#   (defconfig can choose the model), default "custom", only visible for a combined model.
#  Makefile: selector only ifdef CONFIG_MLGO_INLINER_COMBINED.
# Built on our OBS 1225.1 (combined model) and on HQ bbs 1223.5 (single model). Pass = both build, .config as expected, and the OBS
# perf vmlinux code = D's (the patch changes nothing on a combined clang). Then TEST-ONLY shelve N.
set -u
die() { echo "S129_STOP: $*"; exit 1; }
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; C4=DEV-Toolchain-Tizen_Lite; P="p4 -c $C4"; XB=14571061; CU=14604996; DS=14609768
VX='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSARCH/Sysarch/bsp/vdlinux'
PROD=http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/repos/product/armv7l/packages/
B_OBS=http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261225.1/repos/base/armv7l/packages/
B_BBS=http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/repos/base/armv7l/packages/
W19=$(ls -1d $ROOT/gbs/s119-* | tail -1); S0=$W19/custom/vdlinux; W25=$(ls -1d $ROOT/gbs/s125-* | tail -1); W28=$(ls -1d $ROOT/gbs/s128-* | tail -1)
W=$ROOT/gbs/s129-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p $W || die "work dir"; exec > >(tee "$W/report.txt") 2>&1; echo "W $W   s128 $W28"
grep -q 'S128_DONE' $W28/report.txt || die "s128 not finished"; [ "$(cat $W28/D.cl 2>/dev/null)" = $DS ] || die "s128 D shelve"
AV=$(df -Pk "$W" | awk 'NR==2{print $4}'); echo "free $((AV/1024/1024)) GB"; [ "$AV" -gt 52428800 ] || die "need > 50 GB free"
G="git -c core.hooksPath=/dev/null -c commit.gpgsign=false -c user.name=s129 -c user.email=s129@localhost"
echo "== 1 tree N = D + real MLGO probe"
$G clone -q $W28/D/vdlinux $W/N/vdlinux || die clone
python3 - $W/N/vdlinux/linux-6.12 <<'PY' || die patch
import sys, re
K = sys.argv[1]
p = K + '/init/Kconfig'; t = open(p).read()
old_dep = '\tdepends on $(cc-option,-mllvm -enable-ml-inliner=release) || $(cc-option,-mllvm -enable-ml-inliner=release -mllvm -ml-inliner-model-selector=custom)\n'
if t.count(old_dep) != 1: sys.exit('Kconfig: MLGO_INLINER depends line found %d times' % t.count(old_dep))
i = t.index(old_dep); hdr = list(re.finditer(r'^(menuconfig|config|choice|menu|if|comment|source|endif|endmenu|endchoice)\b.*$', t[:i], re.M))
if not hdr or not re.match(r'(menu)?config[ \t]+MLGO(_INLINER)?[ \t]*$', hdr[-1].group(0)):
    a = t.rfind('\n', 0, max(0, (hdr[-1].start() if hdr else i) - 200)); print('\n'.join('   | ' + x for x in t[a + 1:i + len(old_dep)].split('\n')))
    sys.exit('Kconfig: entry holding the depends line is %r, not config MLGO_INLINER' % (hdr[-1].group(0) if hdr else None))
print('   depends line is in entry %r' % hdr[-1].group(0)); s = hdr[-1].start() - 1
if not re.search(r'^(menu)?config[ \t]+MLGO_INLINER[ \t]*$', t, re.M): sys.exit('Kconfig: no config MLGO_INLINER entry')
for e in re.finditer(r'^(?:menu)?config[ \t]+(MLGO\w*)[ \t]*\n((?:[ \t].*\n|[ \t]*\n(?=[ \t]))*)', t, re.M):
    print('   entry %-24s %s' % (e.group(1), ' | '.join(x.strip() for x in e.group(2).split('\n') if re.match(r'\s*(bool|string|def_bool|depends|select|default)\b', x))[:230]))
PR = lambda sel: ("$(success,echo 'int a(int);static int b(int x){return x*3+1;}int c(int y){return b(y)+a(y);}' | $(CC) -Werror $(CLANG_FLAGS)"
                   " -O2 -mllvm -enable-ml-inliner=release%s -x c - -c -o /dev/null)" % ((' ' + sel) if sel else ''))
# no Kconfig macro: an assignment right after a help text is not lexed as an assignment (kconfig only enters ASSIGN_VAL after T_EOL)
macro = ('# MLGO probe: compile a function with a call at -O2 (cc-option at -O0 on an empty file never runs the model, so it cannot\n'
         '# tell a single-model clang, which rejects a model selector, from a combined "Multi-Select" one, which requires it).\n')
t = t[:s + 1] + macro + t[s + 1:]
new_dep = '\tdepends on %s || %s\n' % (PR(''), PR('-mllvm -ml-inliner-model-selector=custom'))
t = t.replace(old_dep, new_dep)
m = re.search(r'\n(?:menu)?config[ \t]+MLGO_INLINER_MODEL[ \t]*\n(?:[ \t].*\n|[ \t]*\n(?=[ \t]))*', t)
if not m: sys.exit('Kconfig: MLGO_INLINER_MODEL block not found')
blk = ('\nconfig MLGO_INLINER_COMBINED\n\tdef_bool ' + PR('-mllvm -ml-inliner-model-selector=custom') + '\n\tdepends on MLGO_INLINER\n'
       '\thelp\n\t  clang embeds a combined ("Multi-Select") MLGO inliner model and needs\n\t  -mllvm -ml-inliner-model-selector=<name>. Detected by compiling a call at -O2.\n\n'
       'config MLGO_INLINER_MODEL\n\tstring "MLGO inliner sub-model of a combined clang model"\n\tdepends on MLGO_INLINER_COMBINED\n\tdefault "custom"\n'
       '\thelp\n\t  Sub-model passed as -mllvm -ml-inliner-model-selector=<name>, e.g.\n\t  "official" (reference model) or "custom" (SR model). Only used when\n'
       '\t  clang has a combined model (MLGO_INLINER_COMBINED); a single-model clang\n\t  gets no selector. clang does not reject an unknown name.\n')
t = t[:m.start()] + blk + t[m.end():]
open(p, 'w').write(t)
p = K + '/Makefile'; t = open(p).read(); old = 'ifneq ($(CONFIG_MLGO_INLINER_MODEL:"%"=%),)\n'
if t.count(old) != 1: sys.exit('Makefile: selector condition found %d times' % t.count(old))
open(p, 'w').write(t.replace(old, 'ifdef CONFIG_MLGO_INLINER_COMBINED\n'))
print('   patched init/Kconfig and Makefile')
PY
( cd $W/N/vdlinux && $G add -A . && $G commit -q -m "s129 N" ) || die commit
git -C $W/N/vdlinux diff HEAD~1 | grep -E '^[-+][^-+]' | cut -c1-200 | sed 's/^/   /'
echo "== 2 GBS on OBS 1225.1 (combined) and bbs 1223.5 (single), in parallel"
$P login -s >/dev/null 2>&1 || die "p4 ticket expired: p4 -c $C4 login"; cp $W28/build.conf $W/build.conf || die build.conf
sudo -v || die sudo; ( while true; do sudo -n -v 2>/dev/null; sleep 60; done ) & KA=$!; trap 'kill $KA 2>/dev/null' EXIT
gbsrun() { V=$1; BASE=$2; B=$W/$V/T; mkdir -p $B/tmp
  printf '[general]\nprofile = profile.x24\ntmpdir = %s\n[profile.x24]\nrepos = repo.product, repo.base\n[repo.product]\nurl = %s\n[repo.base]\nurl = %s\n' "$B/tmp" "$PROD" "$BASE" > $B/gbs.conf
  ( cd $W/N/vdlinux && env -u CC -u CXX -u CFLAGS -u CXXFLAGS -u CPPFLAGS -u LDFLAGS -u MAKEFLAGS no_proxy="${no_proxy:-}${no_proxy:+,}repos.vd.sec.samsung.net" NO_PROXY="${NO_PROXY:-}${NO_PROXY:+,}repos.vd.sec.samsung.net" \
    LC_ALL=C CCACHE_DISABLE=1 TMPDIR="$B/tmp" gbs -c "$B/gbs.conf" build -A armv7l -B "$B/GBS-ROOT" -D "$W/build.conf" --threads 1 --fallback-to-native > "$B/gbs.log" 2>&1; echo $? > $B/rc ); }
collect() { V=$1; B=$W/$V/T; R=$B/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.0; LG=$(ls -1d $B/GBS-ROOT/local/repos/*/armv7l/logs 2>/dev/null | head -1)
  echo "-- $V: GBS_EXIT $(cat $B/rc)  success: $(ls $LG/success 2>/dev/null | tr '\n' ' ') fail: $(ls $LG/fail 2>/dev/null | tr '\n' ' ')"
  if [ "$(cat $B/rc)" != 0 ]; then for lf in $LG/fail/*/log.txt; do sed -E 's/^\[ *[0-9.]+s\] ?//' $lf | grep -E 'error:|Error [0-9]+' | awk '!s[$0]++' | head -10 | cut -c1-200 | sed 's/^/      /'; done
  else mkdir -p $W/$V/vm; for f in $(sudo find $R/home/abuild/rpmbuild/BUILD -maxdepth 7 -type f -name vmlinux 2>/dev/null); do sudo cp $f $W/$V/vm/$(echo ${f#$R/home/abuild/rpmbuild/BUILD/} | tr '/' '_'); done
    RP=$(ls -1d $B/GBS-ROOT/local/repos/*/armv7l/RPMS | head -1); X=$W/$V/x; mkdir -p $X; sudo chown -R $(id -u):$(id -g) $W/$V/vm
    (cd $X && rpm2cpio $(ls $RP/tztv-kernel-devel-[0-9]*.rpm | head -1) | cpio -idmu --quiet 2>/dev/null)
    for v in perf release debug; do echo "   $v .config: $(grep -E '^(# )?CONFIG_(MLGO|MLGO_INLINER|MLGO_INLINER_COMBINED|MLGO_INLINER_MODEL|MLGO_REGALLOC|LD_DEAD_CODE_DATA_ELIMINATION)[= ]' $X/usr/include/kernel_header/$v/.config | tr '\n' ' ')"; done
    echo "   clang in build root: $(sudo chroot $R clang --version 2>/dev/null | head -1)"
    echo "   kernel-devel Makefile selector lines: $(grep -n -E 'ml-inliner-model-selector|MLGO_INLINER_COMBINED' $X/usr/include/kernel_header/perf/Makefile | tr '\n' ' ')"; fi
  sudo rm -rf --one-file-system "${B:?}/GBS-ROOT/local/BUILD-ROOTS" "${B:?}/GBS-ROOT/local/cache"; }
T0=$(date +%s); gbsrun obs $B_OBS & P1=$!; sleep 30; gbsrun bbs $B_BBS & P2=$!; wait $P1 $P2; echo "   done after $(( ($(date +%s)-T0)/60 )) min"
collect obs; collect bbs
echo "== 3 checks"
python3 - $W $W28 <<'PY'; RC=$?
import sys, glob, os, struct, hashlib
W, W28 = sys.argv[1:3]; bad = 0
def code(p):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    nm = lambda o: d[S[si][4] + o:d.index(b'\0', S[si][4] + o)].decode('latin1')
    return {nm(s[0]): hashlib.md5(d[s[4]:s[4] + s[5]]).hexdigest()[:12] for s in S if s[2] & 4 and s[5]}
def cfg(v, k):
    f = glob.glob('%s/%s/x/usr/include/kernel_header/perf/.config' % (W, v))
    return [l.strip() for l in open(f[0]) if l.startswith(k + '=') or l.startswith('# ' + k + ' ')] if f else ['missing']
o, b = cfg('obs', 'CONFIG_MLGO_INLINER_COMBINED'), cfg('bbs', 'CONFIG_MLGO_INLINER_COMBINED')
print('   OBS  : %s %s %s' % (cfg('obs', 'CONFIG_MLGO_INLINER'), o, cfg('obs', 'CONFIG_MLGO_INLINER_MODEL')))
print('   bbs  : %s %s %s' % (cfg('bbs', 'CONFIG_MLGO_INLINER'), b, cfg('bbs', 'CONFIG_MLGO_INLINER_MODEL')))
bad += cfg('obs', 'CONFIG_MLGO_INLINER') != ['CONFIG_MLGO_INLINER=y'] or o != ['CONFIG_MLGO_INLINER_COMBINED=y'] or cfg('obs', 'CONFIG_MLGO_INLINER_MODEL') != ['CONFIG_MLGO_INLINER_MODEL="custom"']
bad += cfg('bbs', 'CONFIG_MLGO_INLINER') != ['CONFIG_MLGO_INLINER=y'] or b != ['# CONFIG_MLGO_INLINER_COMBINED is not set'] and b != []
for tag in ('perf', 'release', 'debug'):
    n = glob.glob('%s/obs/vm/*%s*vmlinux' % (W, tag)); d = glob.glob('%s/D/vm/*%s*vmlinux' % (W28, tag))
    if not n or not d: print('   %s: vmlinux missing' % tag); bad += 1; continue
    cn, cd = code(n[0]), code(d[0]); diff = sorted(k for k in set(cn) | set(cd) if cn.get(k) != cd.get(k))
    print('   %s: OBS N vs D, executable sections differing: %s' % (tag, diff or 'none'))
    bad += bool(diff)
print('S129_CHECK %s' % ('OK' if not bad else 'FAIL')); sys.exit(0 if not bad else 3)
PY
[ $RC = 0 ] || die "checks failed (see above); N not shelved"
echo "== 4 shelve N"
SHF=$($P describe -s -S $CU | sed -n 's/^\.\.\. \(\/\/[^#]*\)#.*/\1/p'); [ "$($P opened "$VX/..." 2>/dev/null | wc -l)" = 0 ] || die "files under vdlinux opened in $C4"
printf 'vdlinux_x24ul\t%s\n' "$VX" > $W/view.tsv; python3 $ROOT/bin/p4cl.py view $C4 $W/view.tsv >/dev/null || die view
T=$W/N/vdlinux; FL=$( (echo "$SHF"; diff -r -q -x .git $S0 $T | sed -n "s|^Files $S0/\(.*\) and .*differ$|\1|p" | sed "s|^|$VX/|") | sort -u)
printf 'TEST-ONLY: X24UL vdlinux @%s: LLVM kernel, ld.lld -O2 + DCE, MLGO model selection that works for single and combined models\n\nTEST-ONLY s129 (12-29): = shelve %s plus a real MLGO probe in init/Kconfig (config MLGO and new MLGO_INLINER_COMBINED): the probe compiles a call at -O2 (cc-option at -O0 on an empty file never runs the model and passes on every clang). MLGO_INLINER_COMBINED (new, hidden) = clang needs -mllvm -ml-inliner-model-selector; MLGO_INLINER_MODEL (now with a prompt, default "custom") is used only then; Makefile adds the selector only ifdef CONFIG_MLGO_INLINER_COMBINED. Verified by local GBS on tizen-10.0-base-dev-llvm 20261225.1 (combined model: COMBINED=y, MODEL custom, vmlinux code identical to %s) and on tizen-10.1-base 20261223.5 (single model: MLGO_INLINER=y, no selector, build OK).\n' $XB $DS $DS > $W/N.desc
c=$(python3 $ROOT/bin/p4cl.py new $C4 $W/N.desc | tail -1); [ -n "$c" ] && [ -z "${c//[0-9]/}" ] || die "CL creation: $c"
for dp in $FL; do rel=${dp#"$VX/"}; lp=$($P -ztag where "$dp" | sed -n 's/^\.\.\. path //p' | head -1)
  if $P files "$dp@$XB" >/dev/null 2>&1; then $P sync -q "$dp@$XB" >/dev/null 2>&1; $P edit -c $c "$dp" >/dev/null || die "edit $rel"; chmod u+w "$lp"; else mkdir -p "$(dirname "$lp")"; fi
  cp "$T/$rel" "$lp" || die "copy $rel"; $P files "$dp@$XB" >/dev/null 2>&1 || $P add -c $c "$dp" >/dev/null || die "add $rel"; done
$P shelve -c $c >/dev/null || die "shelve $c"; $P revert -k -c $c //... >/dev/null 2>&1
bad=0; for dp in $FL; do rel=${dp#"$VX/"}; [ "$($P print -q "$dp@=$c" | md5sum | cut -c1-32)" = "$(md5sum < $T/$rel | cut -c1-32)" ] || { bad=1; echo "   MISMATCH $rel"; }
  [ "$($P print -q "$dp@=$c" | md5sum)" = "$($P print -q "$dp@=$DS" 2>/dev/null | md5sum)" ] || echo "   differs from D $DS: $rel"; done
[ $bad = 0 ] || die "shelve $c content"; echo $c > $W/N.cl; echo "== N shelve $c: $(echo "$FL" | wc -l) files, md5 OK"
echo "S129_DONE  N=$c"
EOF
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && cat > /tmp/s130.sh <<'EOF'
#!/bin/bash
# s130 (sudo, ~35 min; run AFTER s129): image D2 = final optimum = N (s129: D + real MLGO probe) + the new full-kernel-trained model
# CONFIG_MLGO_INLINER_MODEL="VD_KERNEL_DEV" in X24UL_{debug,perf,release}_defconfig (x47: exact name found in the OBS r21 model,
# OBS 1225.1 = llvm r21). Proof that the model is really selected: an unknown name falls back to "custom" on r21 (x47), so the D2
# vmlinux code must DIFFER from N (custom). Plus the s128 static check v2 (DCE safety) vs A and E. Then TEST-ONLY shelve D2 +
# GCC-server command for its manifest.
set -u
die() { echo "S130_STOP: $*"; exit 1; }
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; C4=DEV-Toolchain-Tizen_Lite; P="p4 -c $C4"; XB=14571061; CU=14604996
VX='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSARCH/Sysarch/bsp/vdlinux'
PROD=http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/repos/product/armv7l/packages/
BASE=http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261225.1/repos/base/armv7l/packages/
W19=$(ls -1d $ROOT/gbs/s119-* | tail -1); S0=$W19/custom/vdlinux; W21=$(ls -1d $ROOT/gbs/s121-* | tail -1); W25=$(ls -1d $ROOT/gbs/s125-* | tail -1)
W28=$(ls -1d $ROOT/gbs/s128-* | tail -1); W29=$(ls -1d $ROOT/gbs/s129-* | tail -1)
W=$ROOT/gbs/s130-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p $W || die "work dir"; exec > >(tee "$W/report.txt") 2>&1; echo "W $W   s129 $W29"
grep -q 'S129_DONE' $W29/report.txt || die "s129 not finished (run s130 after s129 printed S129_DONE)"; NS=$(cat $W29/N.cl) || die "no N shelve"
AV=$(df -Pk "$W" | awk 'NR==2{print $4}'); [ "$AV" -gt 31457280 ] || die "need > 30 GB free"
G="git -c core.hooksPath=/dev/null -c commit.gpgsign=false -c user.name=s130 -c user.email=s130@localhost"
echo "== 1 tree D2 = N ($NS) + CONFIG_MLGO_INLINER_MODEL=\"VD_KERNEL_DEV\""
$G clone -q $W29/N/vdlinux $W/D2/vdlinux || die clone
python3 - $W/D2/vdlinux/linux-6.12 <<'PY' || die patch
import sys
K = sys.argv[1]
for v in ('debug', 'perf', 'release'):
    p = '%s/arch/arm/configs/X24UL_%s_defconfig' % (K, v); L = open(p).read().split('\n')
    if any(x.startswith('CONFIG_MLGO_INLINER_MODEL=') for x in L): sys.exit('%s already sets the model' % p)
    i = [k for k, x in enumerate(L) if x == 'CONFIG_MLGO=y']
    if len(i) != 1: sys.exit('%s: CONFIG_MLGO=y lines %d' % (p, len(i)))
    L.insert(i[0] + 1, 'CONFIG_MLGO_INLINER_MODEL="VD_KERNEL_DEV"'); open(p, 'w').write('\n'.join(L))
print('   3 defconfigs patched')
PY
( cd $W/D2/vdlinux && $G add -A . && $G commit -q -m "s130 D2" ) || die commit
git -C $W/D2/vdlinux diff HEAD~1 | grep -E '^[-+][^-+]' | sed 's/^/   /'
echo "== 2 GBS (OBS 1225.1)"
$P login -s >/dev/null 2>&1 || die "p4 ticket expired: p4 -c $C4 login"; cp $W29/build.conf $W/build.conf || die build.conf
sudo -v || die sudo; ( while true; do sudo -n -v 2>/dev/null; sleep 60; done ) & KA=$!; trap 'kill $KA 2>/dev/null' EXIT
B=$W/D2/T; mkdir -p $B/tmp; T0=$(date +%s)
printf '[general]\nprofile = profile.x24\ntmpdir = %s\n[profile.x24]\nrepos = repo.product, repo.base\n[repo.product]\nurl = %s\n[repo.base]\nurl = %s\n' "$B/tmp" "$PROD" "$BASE" > $B/gbs.conf
( cd $W/D2/vdlinux && env -u CC -u CXX -u CFLAGS -u CXXFLAGS -u CPPFLAGS -u LDFLAGS -u MAKEFLAGS no_proxy="${no_proxy:-}${no_proxy:+,}repos.vd.sec.samsung.net" NO_PROXY="${NO_PROXY:-}${NO_PROXY:+,}repos.vd.sec.samsung.net" \
  LC_ALL=C CCACHE_DISABLE=1 TMPDIR="$B/tmp" gbs -c "$B/gbs.conf" build -A armv7l -B "$B/GBS-ROOT" -D "$W/build.conf" --threads 1 --fallback-to-native > "$B/gbs.log" 2>&1; echo $? > $B/rc )
R=$B/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.0; LG=$(ls -1d $B/GBS-ROOT/local/repos/*/armv7l/logs 2>/dev/null | head -1)
echo "-- D2: GBS_EXIT $(cat $B/rc) after $(( ($(date +%s)-T0)/60 )) min  success: $(ls $LG/success 2>/dev/null | tr '\n' ' ') fail: $(ls $LG/fail 2>/dev/null | tr '\n' ' ')"
if [ "$(cat $B/rc)" != 0 ]; then for lf in $LG/fail/*/log.txt; do sed -E 's/^\[ *[0-9.]+s\] ?//' $lf | grep -E 'error:|Error [0-9]+' | awk '!s[$0]++' | head -12 | cut -c1-200 | sed 's/^/      /'; done; die "D2 build failed"; fi
mkdir -p $W/D2/vm; for f in $(sudo find $R/home/abuild/rpmbuild/BUILD -maxdepth 7 -type f -name vmlinux 2>/dev/null); do sudo cp $f $W/D2/vm/$(echo ${f#$R/home/abuild/rpmbuild/BUILD/} | tr '/' '_'); done
RP=$(ls -1d $B/GBS-ROOT/local/repos/*/armv7l/RPMS | head -1); X=$W/D2/x; mkdir -p $X
for r in $RP/tztv-kernel-perf-[0-9]*.rpm $RP/tztv-kernel-devel-[0-9]*.rpm; do (cd $X && rpm2cpio $r | cpio -idmu --quiet 2>/dev/null); done; sudo chown -R $(id -u):$(id -g) $W/D2/vm
for v in perf release debug; do echo "   $v .config: $(grep -E '^(# )?CONFIG_(MLGO_INLINER|MLGO_INLINER_COMBINED|MLGO_INLINER_MODEL|LD_DEAD_CODE_DATA_ELIMINATION)[= ]' $X/usr/include/kernel_header/$v/.config | tr '\n' ' ')"; done
for v in perf release debug; do grep -q '^CONFIG_MLGO_INLINER_MODEL="VD_KERNEL_DEV"' $X/usr/include/kernel_header/$v/.config && grep -q '^CONFIG_MLGO_INLINER_COMBINED=y' $X/usr/include/kernel_header/$v/.config || die "$v .config: model not VD_KERNEL_DEV / not combined"; done
sudo rm -rf --one-file-system "${B:?}/GBS-ROOT/local/BUILD-ROOTS" "${B:?}/GBS-ROOT/local/cache"
echo "== 3a the model is really selected: D2 (VD_KERNEL_DEV) vs N (custom), executable sections; sizes vs A and N"
python3 - $W21/lld $W29/obs $W/D2 <<'PY' || die "model check"
import sys, glob, os, struct, hashlib
A, N, D2 = sys.argv[1:4]
def secs(p):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    nm = lambda o: d[S[si][4] + o:d.index(b'\0', S[si][4] + o)].decode('latin1')
    return {nm(s[0]): (s[5], hashlib.md5(d[s[4]:s[4] + s[5]]).hexdigest()[:12], s[2]) for s in S if s[2] & 2 and s[5]}
ok = True
for tag in ('perf', 'release', 'debug'):
    a, n, d = [glob.glob('%s/vm/*%s*vmlinux' % (x, tag)) for x in (A, N, D2)]
    if not (a and n and d): print('   %s: vmlinux missing' % tag); ok = False; continue
    sa, sn, sd = secs(a[0]), secs(n[0]), secs(d[0])
    ex = [k for k in sd if sd[k][2] & 4]; diff = [k for k in ex if sn.get(k, (0, ''))[1] != sd[k][1]]
    tot = lambda s: sum(v[0] for v in s.values())
    print('   %s: exec sections differing D2 vs N(custom): %s' % (tag, diff or 'NONE -> model not selected'))
    print('      .text  A %d  N %d  D2 %d (D2-N %+d, D2-A %+d);  ALLOC total D2-N %+d, D2-A %+d' % (sa['.text'][0], sn['.text'][0], sd['.text'][0], sd['.text'][0] - sn['.text'][0], sd['.text'][0] - sa['.text'][0], tot(sd) - tot(sn), tot(sd) - tot(sa)))
    ok &= bool(diff)
sys.exit(0 if ok else 3)
PY
echo "== 3b static check v2 (DCE safety): D2 vs A and vs E"
/usr/bin/python3 - $W21/lld $W25/L2 $W/D2 <<'PY'; RC=$?
import glob, os, re, struct, sys, collections
A, L2, D = sys.argv[1:4]
def elf(p):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e)
    S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]; nm = lambda t, o: d[t + o:d.index(b'\0', t + o)].decode('latin1')
    sec = [(nm(S[si][4], s[0]), s) for s in S]; syms = []
    for name, s in sec:
        if s[1] != 2: continue
        st = S[s[6]][4]
        for k in range(s[5] // 16):
            a, v, z, info, o, shn = struct.unpack_from('<IIIBBH', d, s[4] + k * 16); syms.append((nm(st, a), v, z, info & 15, info >> 4, shn))
    return sec, syms
ksym = lambda y: {n[10:] for n, v, z, t, b, s in y if n.startswith('__ksymtab_') and n != '__ksymtab_strings' and s}
TABLE = re.compile(r'(__initcall|__setup_|__param_|__exitcall|__con_initcall|__earlycon|__of_table|__clk_of_table|__irqchip_of_table|__timer_of_table|__reservedmem_of_table|__cpu_method_of_table|__dtb_|__kcrctab|__mod_|__tracepoint_|__event_|__syscall_meta|_note_|__UNIQUE_ID_)')
bad = 0
for va in sorted(glob.glob(A + '/vm/*vmlinux')):
    tag = os.path.basename(va); vd = os.path.join(D, 'vm', tag); v2 = os.path.join(L2, 'vm', tag)
    if not os.path.exists(vd): print('-- %s: no D vmlinux' % tag); bad += 1; continue
    sa, ya = elf(va); sd, yd = elf(vd); s2, y2 = elf(v2) if os.path.exists(v2) else (sa, ya)
    al = lambda sec: {n: s[5] for n, s in sec if s[2] & 2 and s[5] > 0}
    xa, xd = al(sa), al(sd); lost = sorted(set(xa) - set(xd))
    ea, e2, ed = ksym(ya), ksym(y2), ksym(yd)
    gone = {(n, t) for n, v, z, t, b, s in ya if n and s and b in (0, 1, 2)} - {(n, t) for n, v, z, t, b, s in yd if n and s and b in (0, 1, 2)}
    crit = sorted(n for n, t in gone if TABLE.match(n)); size = {(n, t): z for n, v, z, t, b, s in ya}
    f = sorted(((size[x], x[0]) for x in gone if x[1] == 2), reverse=True); o = sorted(((size[x], x[0]) for x in gone if x[1] == 1), reverse=True)
    print('-- %s' % tag)
    print('   ALLOC sections lost vs A: %s; size changes vs A: %s' % (lost or 'none', ', '.join('%s %+d' % (k, xd.get(k, 0) - v) for k, v in sorted(xa.items(), key=lambda kv: xd.get(kv[0], 0) - kv[1]) if xd.get(k, 0) != v)))
    print('   exports (__ksymtab_* symbols): A %d, E(L2) %d, D %d; lost vs A %d %s; lost vs E %d' % (len(ea), len(e2), len(ed), len(ea - ed), sorted(ea - ed)[:8], len(e2 - ed)))
    print('   only in A: %d functions (%d B), %d objects (%d B); table-type: %d %s' % (len(f), sum(z for z, _ in f), len(o), sum(z for z, _ in o), len(crit), crit[:8]))
    bad += len(lost) + len(ea - ed) + len(crit)
    if len(ea) < 1000 or len(ed) < 1000: print('   too few __ksymtab_* symbols found -> export check not possible'); bad += 1
def unres(R):
    kos = glob.glob(R + '/x/lib/modules/*/**/*.ko', recursive=True); vm = sorted(glob.glob(R + '/vm/*perf*vmlinux'))
    ex = ksym(elf(vm[0])[1]) if vm else set(); und = {}; mex = set()
    for k in kos:
        s, y = elf(k); mex |= ksym(y); und[os.path.relpath(k, R + '/x')] = {n for n, v, z, t, b, sh in y if n and sh == 0 and b in (1, 2)}
    return len(kos), {k: u - ex - mex for k, u in und.items()}
nb, ub = unres(L2); nd, ud = unres(D)
miss = {k: sorted(u - ub.get(k, set())) for k, u in ud.items() if u - ub.get(k, set())}
print('-- in-tree .ko: D %d, E(L2) %d; unresolved only in D: %d %s; unresolved in both (E baseline): %d modules %s' % (nd, nb, len(miss), list(miss.items())[:4], sum(1 for u in ub.values() if u), [sorted(u)[:4] for u in ub.values() if u][:3]))
bad += len(miss) + (0 if nd and nd == nb else 1)
print('STATIC_V2 %s' % ('OK' if bad == 0 else 'FAIL (%d)' % bad)); sys.exit(0 if bad == 0 else 3)
PY
[ $RC = 0 ] || die "static check v2 failed; D2 not shelved"
echo "== 4 shelve D2"
SHF=$($P describe -s -S $CU | sed -n 's/^\.\.\. \(\/\/[^#]*\)#.*/\1/p'); [ "$($P opened "$VX/..." 2>/dev/null | wc -l)" = 0 ] || die "files under vdlinux opened in $C4"
printf 'vdlinux_x24ul\t%s\n' "$VX" > $W/view.tsv; python3 $ROOT/bin/p4cl.py view $C4 $W/view.tsv >/dev/null || die view
T=$W/D2/vdlinux; FL=$( (echo "$SHF"; diff -r -q -x .git $S0 $T | sed -n "s|^Files $S0/\(.*\) and .*differ$|\1|p" | sed "s|^|$VX/|") | sort -u)
printf 'TEST-ONLY: X24UL vdlinux @%s: LLVM kernel, ld.lld -O2 + DCE, MLGO model VD_KERNEL_DEV (full-kernel-trained)\n\nTEST-ONLY s130 (12-29): = shelve %s (ld.lld -O2 for vmlinux and modules, CONFIG_LD_DEAD_CODE_DATA_ELIMINATION, KEEP(*(.alt.smp.init)), MLGO probe that works for single and combined models) plus CONFIG_MLGO_INLINER_MODEL="VD_KERNEL_DEV" in X24UL_{debug,perf,release}_defconfig: the full-kernel-trained inliner sub-model of the combined model (llvm r21). Verified: local GBS on tizen-10.0-base-dev-llvm 20261225.1; .config MODEL VD_KERNEL_DEV; vmlinux code differs from the custom model build (an unknown name would fall back to custom); DCE static check passed.\n' $XB $NS > $W/D2.desc
c=$(python3 $ROOT/bin/p4cl.py new $C4 $W/D2.desc | tail -1); [ -n "$c" ] && [ -z "${c//[0-9]/}" ] || die "CL creation: $c"
for dp in $FL; do rel=${dp#"$VX/"}; lp=$($P -ztag where "$dp" | sed -n 's/^\.\.\. path //p' | head -1)
  if $P files "$dp@$XB" >/dev/null 2>&1; then $P sync -q "$dp@$XB" >/dev/null 2>&1; $P edit -c $c "$dp" >/dev/null || die "edit $rel"; chmod u+w "$lp"; else mkdir -p "$(dirname "$lp")"; fi
  cp "$T/$rel" "$lp" || die "copy $rel"; $P files "$dp@$XB" >/dev/null 2>&1 || $P add -c $c "$dp" >/dev/null || die "add $rel"; done
$P shelve -c $c >/dev/null || die "shelve $c"; $P revert -k -c $c //... >/dev/null 2>&1
bad=0; for dp in $FL; do rel=${dp#"$VX/"}; [ "$($P print -q "$dp@=$c" | md5sum | cut -c1-32)" = "$(md5sum < $T/$rel | cut -c1-32)" ] || { bad=1; echo "   MISMATCH $rel"; }; done
[ $bad = 0 ] || die "shelve $c content"; echo $c > $W/D2.cl; echo "== D2 shelve $c: $(echo "$FL" | wc -l) files, md5 OK"
echo "== 5 GCC server: write the D2 manifest (paste this there)"
cat <<GCC
[ "\$(hostname)" = riscv-Alienware-Aurora-R16 ] || { echo "STOP: not the GCC server"; false; } && python3 - <<'PY'
import os, re, sys, hashlib
D = '/home1/chengkai/vd_tree/qb_manifest'; S = os.path.join(D, 'X24UL_O2_LLVMK_CustomMLGO_obs1225_QB.txt'); N = os.path.join(D, 'X24UL_O2_LLVMK_VDKERNELDEV_LLDO2_DCE_obs1225_QB.txt')
s = open(S).read()
if hashlib.md5(s.encode()).hexdigest() != 'a980c312cdcc810dac46387d90314c1b': sys.exit('STOP: A manifest md5 changed')
if os.path.exists(N): sys.exit('STOP: %s exists' % N)
L = s.split('\n'); k = [i for i, l in enumerate(L) if l.strip().endswith('vdlinux/...@$CU')]
if len(k) != 1: sys.exit('STOP: %d lines with vdlinux/...@$CU' % len(k))
L[k[0]] = L[k[0]].replace('vdlinux/...@$CU', 'vdlinux/...@$c'); n = '\n'.join(L)
dep = lambda t: [l for l in t.split('\n') if re.search(r'/\.\.\.@', l)]; a, b = dep(s), dep(n)
if len(a) != len(b) or sum(x != y for x, y in zip(a, b)) != 1: sys.exit('STOP: depot lines changed unexpectedly')
open(N, 'w').write(n); print('%s: kernel shelve $CU -> $c; depot %d, md5(file) %s, -ssc-service %d' % (os.path.basename(N), len(b), hashlib.md5(n.encode()).hexdigest(), sum(l.strip() == '-ssc-service' for l in L)))
PY
GCC
echo "S130_DONE  D2=$c  (N=$NS)"
EOF
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] && chmod +x /tmp/s129.sh /tmp/s130.sh && sha256sum /tmp/s129.sh /tmp/s130.sh | cut -c1-12 && sudo -v && { bash /tmp/s129.sh && bash /tmp/s130.sh || echo "S129_S130_STOPPED (see the S129_STOP / S130_STOP line above)"; }
