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
chmod +x /tmp/s129.sh && sha256sum /tmp/s129.sh | cut -c1-12 && sudo -v && bash /tmp/s129.sh
