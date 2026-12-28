#!/bin/bash
# s119b (no sudo, ~3 min): finish s119 WITHOUT rebuilding. s119 built both kernels (GBS 0, .config MLGO_INLINER_MODEL custom/official,
# kernel-devel Makefile has the selector line) but stopped on its .o.cmd check: the spec does not leave .o.cmd files in the build root, so that
# check found nothing. Proof that the selector reached clang instead: OBS 1225.1 clang errors without a selector (x34), both builds passed,
# and the two kernels differ (official perf uImage 13,670,272 vs custom 13,455,616). This script re-checks the s119 report, compares the perf
# images by md5 (custom vs the bbs-built s102d kernel vs official), then shelves the two s119 trees and prints the GCC-server command.
# --- original s119 header:
# s119 (sudo, ~40 min): X24UL Official vs Custom MLGO kernels for the O2 line on our OBS base tizen-10.0-base-dev-llvm 20261225.1
# (llvm 22.1.8-20.1 = OBS llvm r21: combined "Multi-Select" inliner model; x34: selector names "custom" / "official" verified by MD5;
#  without a selector clang errors -> the old Kconfig probe would silently drop MLGO).
# Two trees = vdlinux @14571061 + shelve 14600285 (s102d staged tree) + selector support:
#   init/Kconfig: MLGO also accepted when clang needs a selector; new hidden string MLGO_INLINER_MODEL = "<sel>" when clang accepts it
#                 (old clang without a selector model: "" -> unchanged behaviour)
#   Makefile:     -mllvm -ml-inliner-model-selector=<sel> next to -enable-ml-inliner=release (kernel and, via kernel-devel, modules)
# Local GBS of both on OBS 1225.1 + X24UL RELEASE_20261223.7 + TIZEN_X24UL_build.conf@14565651, in parallel; checks .config, compile
# commands, kernel-devel, image/module sizes; only if both pass: 2 TEST-ONLY shelves + the GCC-server command for the 2 QB manifests.
set -u
die() { echo "STOP: $*"; exit 1; }
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || die "not the LLVM Native Server"
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; C4=DEV-Toolchain-Tizen_Lite; P="p4 -c $C4"; XB=14571061; SH=14600285
VX='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSARCH/Sysarch/bsp/vdlinux'
BCP='//SHARED/PLATFORM_LICENSE/REL_BUILD_CONFIG/TV/26_Tizen_Lite_Prj/DEV/Trunk_2027_MP/1GB_UHD/TIZEN_X24UL_build.conf@14565651'
PROD=http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/repos/product/armv7l/packages/
OBSROOT=http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261225.1/
BASE=${OBSROOT}repos/base/armv7l/packages/
W2=$(ls -1d $ROOT/gbs/s102d-* | tail -1); W=$(ls -1d $ROOT/gbs/s119-* | tail -1); echo "W $W (s119 run)"
$P login -s >/dev/null 2>&1 || die "p4 ticket expired: p4 -c $C4 login"
curl -s -o /dev/null -w '%{http_code}' --noproxy repos.vd.sec.samsung.net ${BASE}repodata/repomd.xml | grep -q 200 || die "OBS 1225.1 repo not reachable"
S0=$W2/src/vdlinux; [ "$(git -C $S0 log -1 --format=%s)" = "vdlinux @$XB + $SH" ] || die "s102d tree HEAD is not 'vdlinux @$XB + $SH'"
[ -z "$(git -C $S0 status --porcelain | head -1)" ] || die "s102d tree has local changes"
G="git -c core.hooksPath=/dev/null -c commit.gpgsign=false -c user.name=s119 -c user.email=s119@localhost"
[ -f $W/custom.cl ] && die "already shelved: custom $(cat $W/custom.cl) official $(cat $W/official.cl 2>/dev/null)"
for SEL in custom official; do
  [ "$(git -C $W/$SEL/vdlinux log -1 --format=%s)" = "s119 $SEL selector" ] || die "$SEL tree HEAD"
  [ -z "$(git -C $W/$SEL/vdlinux status --porcelain | head -1)" ] || die "$SEL tree has local changes"
  grep -q "^== 3 $SEL: GBS_EXIT 0 " $W/report.txt || die "$SEL: no GBS_EXIT 0 in the s119 report"
  [ "$(grep -A8 "^== 3 $SEL:" $W/report.txt | grep -c "CONFIG_MLGO_INLINER_MODEL=\"$SEL\" CONFIG_MLGO_REGALLOC=y")" = 3 ] || die "$SEL: .config lines (debug/perf/release)"
  grep -A8 "^== 3 $SEL:" $W/report.txt | grep -q 'kernel-devel perf Makefile selector line: 1' || die "$SEL: kernel-devel Makefile"
  echo "   $SEL: s119 report OK (GBS 0, MODEL=\"$SEL\" in debug/perf/release, kernel-devel selector line)"; done
echo "-- custom vs official trees: $(diff -r -q -x .git $W/custom/vdlinux $W/official/vdlinux | sed "s|$W/||g" | tr '\n' ' ')"
B4=$(ls -1d $ROOT/gbs/s104-* | tail -1); X102=$W/x102; [ -d $X102 ] || { mkdir -p $X102; (cd $X102 && rpm2cpio $(ls $B4/krepo/tztv-kernel-perf-[0-9]*.rpm | head -1) | cpio -idmu --quiet 2>/dev/null); }
echo "-- perf image md5: s102d (bbs 1223.5, old single custom model) / custom / official"
for f in uImage zImage; do echo "   $f: $(md5sum < $X102/perf/$f | cut -c1-12) / $(md5sum < $W/custom/x/perf/$f | cut -c1-12) / $(md5sum < $W/official/x/perf/$f | cut -c1-12)"; done
python3 - $X102 $W/custom/x $W/official/x <<'PY'
import sys, glob, os, hashlib
A, C, O = sys.argv[1:4]; f = lambda d: {os.path.relpath(p, d): hashlib.md5(open(p, 'rb').read()).hexdigest() for p in glob.glob(d + '/**/*.ko', recursive=True)}
a, c, o = f(A), f(C), f(O)
print('   in-tree .ko identical: s102d vs custom %d/%d, custom vs official %d/%d' % (sum(a.get(k) == v for k, v in c.items()), len(c), sum(o.get(k) == v for k, v in c.items()), len(c)))
PY
$P login -s >/dev/null 2>&1 || die "p4 ticket expired: p4 -c $C4 login"
SHF=$($P describe -s -S $SH | sed -n 's/^\.\.\. \(\/\/[^#]*\)#.*/\1/p'); [ "$(echo "$SHF" | wc -l)" = 28 ] || die "shelve $SH file list"
echo "== 5 TEST-ONLY shelves"
open_cnt=$($P opened "$VX/..." 2>/dev/null | wc -l); [ "$open_cnt" = 0 ] || die "files under vdlinux opened in $C4"
printf 'vdlinux_x24ul\t%s\n' "$VX" > $W/view.tsv; python3 $ROOT/bin/p4cl.py view $C4 $W/view.tsv >/dev/null || die view
for SEL in custom official; do T=$W/$SEL/vdlinux
  printf 'TEST-ONLY: X24UL vdlinux @%s: LLVM kernel, MLGO inliner model "%s"\n\nTEST-ONLY s119 (12-28): content of shelve %s (X24UL LLVM kernel: KantSU2e recommended set, module unwind tables discarded, MLGO, MTK sysfs fixes) plus MLGO model selection for a combined (Multi-Select) inliner model: init/Kconfig accepts MLGO when clang requires a selector and sets CONFIG_MLGO_INLINER_MODEL="%s"; Makefile passes -mllvm -ml-inliner-model-selector=%s (kernel and external modules via kernel-devel). With a single-model clang the option stays empty (unchanged behaviour). Built locally on tizen-10.0-base-dev-llvm 20261225.1.\n' $XB $SEL $SH $SEL $SEL > $W/$SEL.desc
  c=$(python3 $ROOT/bin/p4cl.py new $C4 $W/$SEL.desc | tail -1); [ -n "${c//[0-9]/}" ] && die "CL creation: $c"; [ -n "$c" ] || die "CL creation"
  for dp in $SHF; do rel=${dp#"$VX/"}; lp=$($P -ztag where "$dp" | sed -n 's/^\.\.\. path //p' | head -1)
    if $P files "$dp@$XB" >/dev/null 2>&1; then $P sync -q "$dp@$XB" >/dev/null 2>&1; $P edit -c $c "$dp" >/dev/null || die "edit $rel"; chmod u+w "$lp"
    else mkdir -p "$(dirname "$lp")"; fi
    cp "$T/$rel" "$lp" || die "copy $rel"; $P files "$dp@$XB" >/dev/null 2>&1 || $P add -c $c "$dp" >/dev/null || die "add $rel"; done
  $P shelve -c $c >/dev/null || die "shelve $c"; $P revert -k -c $c //... >/dev/null 2>&1
  bad=0; for dp in $SHF; do rel=${dp#"$VX/"}; [ "$($P print -q "$dp@=$c" | md5sum | cut -c1-32)" = "$(md5sum < $T/$rel | cut -c1-32)" ] || { bad=1; echo "   MISMATCH $rel"; }; done
  [ $bad = 0 ] || die "shelve $c content"; echo "   $SEL: shelve $c, $(echo "$SHF" | wc -l) files, md5 OK"; echo $c > $W/$SEL.cl; done
CU=$(cat $W/custom.cl); OF=$(cat $W/official.cl)
echo "== 6 GCC server: create the two QB manifests (then submit both)"
cat <<GCC
[ "\$(hostname)" = riscv-Alienware-Aurora-R16 ] || { echo "STOP: not the GCC server"; false; } && python3 - <<'PY'
import os, re, sys, hashlib
D = '/home1/chengkai/vd_tree/qb_manifest'; S = os.path.join(D, 'X24UL_O2_LLVMK_bbs1223_QB.txt')
OLD = 'http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/'; NEW = '$OBSROOT'
s = open(S).read(); fm = hashlib.md5(s.encode()).hexdigest()
if fm != 'b74b4b4b995880b3d8d5d93c4d5b93f7': sys.exit('STOP: source md5 %s is not b74b4b4b... (file changed?)' % fm)
dep = lambda t: [l for l in t.split('\n') if re.search(r'/\.\.\.@', l)]
for sel, cl in (('Custom', $CU), ('Official', $OF)):
    N = os.path.join(D, 'X24UL_O2_LLVMK_%sMLGO_obs1225_QB.txt' % sel)
    if os.path.exists(N): sys.exit('STOP: %s exists' % N)
    L = s.split('\n'); u = [i for i, l in enumerate(L) if OLD.rstrip('/') in l]; k = [i for i, l in enumerate(L) if l.strip().endswith('vdlinux/...@$SH')]
    if len(u) != 1 or len(k) != 1: sys.exit('STOP: base URL lines %d, vdlinux shelve lines %d (expect 1 and 1)' % (len(u), len(k)))
    L[u[0]] = L[u[0]].replace(OLD.rstrip('/') + '/', NEW).replace(OLD.rstrip('/'), NEW.rstrip('/')); L[k[0]] = L[k[0]].replace('vdlinux/...@$SH', 'vdlinux/...@%d' % cl)
    n = '\n'.join(L); a, b = dep(s), dep(n)
    if len(a) != len(b) or sum(x != y for x, y in zip(a, b)) != 1: sys.exit('STOP: depot lines changed unexpectedly')
    open(N, 'w').write(n)
    print('%s: base URL line %d -> OBS 20261225.1, kernel shelve $SH -> %d; depot %d, md5(depot) %s, md5(file) %s' % (os.path.basename(N), u[0] + 1, cl, len(b),
          hashlib.md5(''.join(x + '\n' for x in b).encode()).hexdigest(), hashlib.md5(n.encode()).hexdigest()))
    print('   grep: ' + ' | '.join(l.strip() for l in L if 'tizen-10.0-base-dev-llvm' in l or 'vdlinux/...@' in l))
PY
GCC
echo "S119B_DONE  custom $CU  official $OF"
