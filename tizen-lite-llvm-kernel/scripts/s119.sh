#!/bin/bash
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
W2=$(ls -1d $ROOT/gbs/s102d-* | tail -1); W=$ROOT/gbs/s119-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p $W || die "work dir"
exec > >(tee "$W/report.txt") 2>&1; echo "W $W"
AV=$(df -Pk "$W" | awk 'NR==2{print $4}'); echo "free $((AV/1024/1024)) GB"; [ "$AV" -gt 41943040 ] || die "need > 40 GB free"
$P login -s >/dev/null 2>&1 || die "p4 ticket expired: p4 -c $C4 login"
curl -s -o /dev/null -w '%{http_code}' --noproxy repos.vd.sec.samsung.net ${BASE}repodata/repomd.xml | grep -q 200 || die "OBS 1225.1 repo not reachable"
S0=$W2/src/vdlinux; [ "$(git -C $S0 log -1 --format=%s)" = "vdlinux @$XB + $SH" ] || die "s102d tree HEAD is not 'vdlinux @$XB + $SH'"
[ -z "$(git -C $S0 status --porcelain | head -1)" ] || die "s102d tree has local changes"
G="git -c core.hooksPath=/dev/null -c commit.gpgsign=false -c user.name=s119 -c user.email=s119@localhost"
echo "== 1 trees (custom, official)"
for SEL in custom official; do $G clone -q $S0 $W/$SEL/vdlinux || die clone
  python3 - $W/$SEL/vdlinux/linux-6.12 $SEL <<'PY' || die "patch $SEL"
import sys, re
K, SEL = sys.argv[1], sys.argv[2]
p = K + '/init/Kconfig'; L = open(p).read().split('\n')
probe = '$(cc-option,-mllvm -enable-ml-inliner=release)'; sel = '$(cc-option,-mllvm -enable-ml-inliner=release -mllvm -ml-inliner-model-selector=%s)' % SEL
idx = [i for i, x in enumerate(L) if x.strip() == 'depends on ' + probe]
if len(idx) != 1: sys.exit('Kconfig: %d MLGO probe lines' % len(idx))
c = max(j for j in range(idx[0]) if L[j].startswith('config '))
if L[c].strip() != 'config MLGO': sys.exit('Kconfig: probe line is under %r' % L[c])
ind = L[idx[0]][:len(L[idx[0]]) - len(L[idx[0]].lstrip())]
L[idx[0]] = ind + 'depends on %s || %s' % (probe, sel)
m = [i for i, x in enumerate(L) if x.strip() == 'config MLGO_INLINER']
if len(m) != 1: sys.exit('Kconfig: %d MLGO_INLINER' % len(m))
e = next(j for j in range(m[0] + 1, len(L)) if L[j].startswith('config ') or L[j].startswith('endmenu') or L[j].startswith('menu') or L[j].startswith('if ') or L[j].startswith('endif'))
while L[e - 1].strip() == '': e -= 1
blk = ['', 'config MLGO_INLINER_MODEL', '\tstring', '\tdepends on MLGO_INLINER', '\tdefault "%s" if %s' % (SEL, sel), '\tdefault ""', '\thelp',
       '\t  Sub-model of a combined ("Multi-Select") MLGO inliner model, passed as', '\t  -mllvm -ml-inliner-model-selector=<name>: "official" (reference model) or',
       '\t  "custom" (SR model). Clang needs it when its embedded model exposes a', '\t  model_selector input; empty (no option) for a single-model clang.']
L[e:e] = blk; open(p, 'w').write('\n'.join(L))
p = K + '/Makefile'; L = open(p).read().split('\n')
idx = [i for i, x in enumerate(L) if re.match(r'^KBUILD_CFLAGS\s*\+=\s*-mllvm -enable-ml-inliner=release\s*$', x)]
if len(idx) != 1: sys.exit('Makefile: %d inliner flag lines' % len(idx))
if not any(L[j].strip() == 'ifdef CONFIG_MLGO_INLINER' for j in range(max(0, idx[0] - 3), idx[0])): sys.exit('Makefile: flag line not under ifdef CONFIG_MLGO_INLINER')
L[idx[0] + 1:idx[0] + 1] = ['ifneq ($(CONFIG_MLGO_INLINER_MODEL:"%"=%),)', 'KBUILD_CFLAGS\t+= -mllvm -ml-inliner-model-selector=$(CONFIG_MLGO_INLINER_MODEL:"%"=%)', 'endif']
open(p, 'w').write('\n'.join(L)); print('   %s: Kconfig + Makefile patched' % SEL)
PY
  ( cd $W/$SEL/vdlinux && $G add -A . && $G commit -q -m "s119 $SEL selector" ) || die "commit $SEL"; done
echo "-- diff (custom tree)"; git -C $W/custom/vdlinux diff HEAD~1 | sed 's/^/   /' | head -50
echo "-- custom vs official trees: $(diff -r -q -x .git $W/custom/vdlinux $W/official/vdlinux | wc -l) files differ (expect 2)"
SHF=$($P describe -s -S $SH | sed -n 's/^\.\.\. \(\/\/[^#]*\)#.*/\1/p'); for f in linux-6.12/init/Kconfig linux-6.12/Makefile; do echo "$SHF" | grep -qxF "$VX/$f" || die "$f is not in shelve $SH"; done
echo "   both files are in shelve $SH ($(echo "$SHF" | wc -l) files) -> new shelves = the same files"
$P print -q "$BCP" > $W/build.conf; [ -s $W/build.conf ] || die build.conf
echo "== 2 local GBS tztv-kernel, both in parallel (OBS 1225.1)"
sudo -v || die sudo; ( while true; do sudo -n -v 2>/dev/null; sleep 60; done ) & KA=$!; trap 'kill $KA 2>/dev/null' EXIT
T0=$(date +%s); PIDS=
for SEL in custom official; do B=$W/$SEL/T; mkdir -p $B/tmp
  printf '[general]\nprofile = profile.x24\ntmpdir = %s\n[profile.x24]\nrepos = repo.product, repo.base\n[repo.product]\nurl = %s\n[repo.base]\nurl = %s\n' "$B/tmp" "$PROD" "$BASE" > $B/gbs.conf
  ( cd $W/$SEL/vdlinux && env -u CC -u CXX -u CFLAGS -u CXXFLAGS -u CPPFLAGS -u LDFLAGS -u MAKEFLAGS \
    no_proxy="${no_proxy:-}${no_proxy:+,}repos.vd.sec.samsung.net" NO_PROXY="${NO_PROXY:-}${NO_PROXY:+,}repos.vd.sec.samsung.net" \
    LC_ALL=C CCACHE_DISABLE=1 TMPDIR="$B/tmp" gbs -c "$B/gbs.conf" build -A armv7l -B "$B/GBS-ROOT" -D "$W/build.conf" --threads 1 --fallback-to-native > "$B/gbs.log" 2>&1; echo $? > $B/rc ) &
  PIDS="$PIDS $!"; sleep 20; done; wait $PIDS
echo "   minutes $(( ($(date +%s)-T0)/60 ))"
OK=1
for SEL in custom official; do B=$W/$SEL/T; rc=$(cat $B/rc 2>/dev/null); LG=$(ls -1d $B/GBS-ROOT/local/repos/*/armv7l/logs | head -1)
  echo "== 3 $SEL: GBS_EXIT $rc  success: $(ls $LG/success 2>/dev/null | tr '\n' ' ') fail: $(ls $LG/fail 2>/dev/null | tr '\n' ' ')"
  for lf in $LG/*/*/log.txt; do [ -f "$lf" ] && sed -E 's/^\[ *[0-9.]+s\] ?//' $lf | grep -oE 'installing (clang|llvm|libllvm|clang-accel-x86_64-armv7l|qemu-accel-x86_64-armv7l)-[0-9][^ ]*' | sort -u | tr '\n' ' ' | sed 's/^/   /'; echo; done
  [ "$rc" = 0 ] || { OK=0; for lf in $LG/fail/*/log.txt; do sed -E 's/^\[ *[0-9.]+s\] ?//' $lf | grep -E 'error:|Error [0-9]+' | awk '!s[$0]++' | head -15 | cut -c1-200 | sed 's/^/      /'; done; continue; }
  R=$B/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.0
  echo "   compile command sample: $(sudo find $R/home/abuild/rpmbuild/BUILD -name '.*.o.cmd' 2>/dev/null | head -300 | sudo xargs -r grep -h -m1 -E '^(saved)?cmd_.*\.o :=' 2>/dev/null | grep -m1 clang | tr ' ' '\n' | grep -E '^-O[0-9s]$|enable-ml|regalloc|model-selector' | tr '\n' ' ')"
  NS=$(sudo find $R/home/abuild/rpmbuild/BUILD -name '.*.o.cmd' 2>/dev/null | head -2000 | sudo xargs -r grep -l -- "-ml-inliner-model-selector=$SEL" 2>/dev/null | wc -l); echo "   .o.cmd (first 2000) with -ml-inliner-model-selector=$SEL: $NS"; [ "$NS" -gt 0 ] || OK=0
  RP=$(ls -1d $B/GBS-ROOT/local/repos/*/armv7l/RPMS | head -1); X=$W/$SEL/x; mkdir -p $X
  for r in $RP/tztv-kernel-perf-[0-9]*.rpm $RP/tztv-kernel-devel-[0-9]*.rpm; do (cd $X && rpm2cpio $r | cpio -idmu --quiet 2>/dev/null); done
  for v in debug perf release; do c=$X/usr/include/kernel_header/$v/.config; [ -f $c ] || continue
    echo "   $v .config: $(grep -E '^CONFIG_(MLGO|MLGO_INLINER|MLGO_REGALLOC|MLGO_INLINER_MODEL|CC_OPTIMIZE_FOR_PERFORMANCE|LD_IS_LLD)=' $c | tr '\n' ' ')"
    grep -q "^CONFIG_MLGO_INLINER_MODEL=\"$SEL\"" $c && grep -q '^CONFIG_MLGO_REGALLOC=y' $c || OK=0; done
  echo "   kernel-devel perf Makefile selector line: $(grep -c 'ml-inliner-model-selector' $X/usr/include/kernel_header/perf/Makefile 2>/dev/null)"
  echo "   perf images: $(cd $X && find . -path '*perf*' \( -name uImage -o -name zImage \) -printf '%p %s  ' 2>/dev/null)"
  sudo rm -rf "${B:?}/GBS-ROOT/local/BUILD-ROOTS" "${B:?}/GBS-ROOT/local/cache"; done
echo "== 4 sizes: bbs-built LLVM kernel (s102d, old custom model) / custom / official"
python3 - $W $(ls -1d $ROOT/gbs/s104-* | tail -1) <<'PY'
import sys, glob, os, struct, subprocess
W, B4 = sys.argv[1:3]
def ext(rp, d):
    if not os.path.isdir(d): os.makedirs(d); subprocess.run('cd %s && rpm2cpio %s | cpio -idmu --quiet 2>/dev/null' % (d, rp), shell=True)
    return d
sides = {'s102d(bbs)': ext(glob.glob(B4 + '/krepo/tztv-kernel-perf-[0-9]*.rpm')[0], W + '/x102'), 'custom': W + '/custom/x', 'official': W + '/official/x'}
def ko(d):
    t = n = 0
    for p in glob.glob(d + '/**/*.ko', recursive=True):
        b = open(p, 'rb').read()
        if b[:4] != b'\x7fELF': continue
        so, = struct.unpack_from('<I', b, 0x20); es, k, si = struct.unpack_from('<HHH', b, 0x2e); S = [struct.unpack_from('<10I', b, so + i * es) for i in range(k)]
        t += sum(s[5] for s in S if s[2] & 4); n += 1
    return n, t
for k, d in sides.items():
    im = {os.path.basename(p): os.path.getsize(p) for p in glob.glob(d + '/perf/*Image')}
    n, t = ko(d); print('   %-11s uImage %10s  zImage %10s  in-tree .ko %d, exec bytes %d' % (k, im.get('uImage', '-'), im.get('zImage', '-'), n, t))
PY
[ $OK = 1 ] || die "a check failed (above): nothing shelved"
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
echo "S119_DONE  custom $CU  official $OF"
