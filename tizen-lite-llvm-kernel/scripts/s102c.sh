#!/bin/bash
# s102c (= s102b with p4 sync --parallel into the client workspace instead of one p4 print): local GBS of the X24UL LLVM kernel (vdlinux @14571061 + shelve 14599434) on HQ base bbs tizen-10.1-base 20261223.5 (clang 22.1.8)
#   repos: X24UL RELEASE_20261223.7 product + bbs tizen-10.1-base-standard_20261223.5 (llvm-22 @14540048, accel clang 22.1.8)
#   build.conf = TIZEN_X24UL_build.conf@14565651
# Checks: compiler of vmlinux (.comment / banner), CONFIG_MLGO in .config, MLGO flags in a real .o.cmd, no .ARM.exidx in
# modules, module vermagic. Nothing is shelved or submitted. Needs sudo (GBS).
set -u
die() { echo "STOP: $*"; exit 1; }
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || die "not the LLVM Native Server"
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; C4=DEV-Toolchain-Tizen_Lite; P="p4 -c $C4"; XB=14571061; SH=14599434
VX='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSARCH/Sysarch/bsp/vdlinux'
BCP='//SHARED/PLATFORM_LICENSE/REL_BUILD_CONFIG/TV/26_Tizen_Lite_Prj/DEV/Trunk_2027_MP/1GB_UHD/TIZEN_X24UL_build.conf@14565651'
PROD=http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/repos/product/armv7l/packages/
BASE=http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/repos/base/armv7l/packages/
W=$ROOT/gbs/s102c-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p $W; exec > >(tee "$W/report.txt") 2>&1; echo "W $W"
$P login -s >/dev/null 2>&1 || die "p4 ticket expired"
echo "== 2 sources: vdlinux @$XB + shelve $SH, build.conf"
printf 'vdlinux_x24ul\t%s\n' "$VX" > $W/view.tsv; python3 $ROOT/bin/p4cl.py view $C4 $W/view.tsv | sed 's/^/   /' || die view
LP=$($P -ztag where "$VX/..." | awk '/^\.\.\. path /{sub(/^\.\.\. path /,""); sub(/\/\.\.\.$/,""); print; exit}'); [ -n "$LP" ] || die "vdlinux not in client view"
[ -z "$($P opened "$VX/..." 2>/dev/null)" ] || die "files under X24UL vdlinux are opened in $C4"
echo "   p4 sync (parallel) -> $LP"; T1=$(date +%s)
$P sync -q --parallel=threads=8 "$VX/...@$XB" 2>&1 | grep -v -E 'up-to-date|file\(s\) up-to-date' | head -5
echo "   sync done in $(( $(date +%s)-T1 )) s; have-list files: $($P have "$VX/..." 2>/dev/null | wc -l)"
S=$W/src/vdlinux; mkdir -p $S; cp -a "$LP/." $S/ || die "copy workspace"; chmod -R u+w $S
echo "   staged $(find $S -type f | wc -l) files, $(du -sh $S | cut -f1)"
[ -d $S/packaging ] || die "staging"
n=0; for f in $($P describe -s -S $SH | sed -n 's/^\.\.\. \(\/\/[^#]*\)#.*/\1/p'); do r=${f#"$VX/"}; mkdir -p "$S/$(dirname "$r")"; $P print -q "$f@=$SH" > "$S/$r" || die "print $r"; n=$((n+1)); done
echo "   shelve files applied: $n"; [ $n = 26 ] || die "expected 26"
( cd $S && git -c core.hooksPath=/dev/null init -q . && git add -A . && git -c user.name=s102 -c user.email=s102@localhost commit -q -m "vdlinux @$XB + $SH" ) || die git
$P print -q "$BCP" > $W/build.conf; [ -s $W/build.conf ] || die "build.conf"; echo "   build.conf $(md5sum < $W/build.conf | cut -c1-12)"
echo "== 3 local GBS tztv-kernel (long: debug/perf/release)"
sudo -v || die sudo; ( while true; do sudo -n -v 2>/dev/null; sleep 60; done ) & KA=$!; trap 'kill $KA 2>/dev/null' EXIT
B=$W/T; mkdir -p $B/tmp
printf '[general]\nprofile = profile.x24\ntmpdir = %s\n[profile.x24]\nrepos = repo.product, repo.base\n[repo.product]\nurl = %s\n[repo.base]\nurl = %s\n' "$B/tmp" "$PROD" "$BASE" > $B/gbs.conf
T0=$(date +%s)
( cd $S && env -u CC -u CXX -u CFLAGS -u CXXFLAGS -u CPPFLAGS -u LDFLAGS -u MAKEFLAGS \
  no_proxy="${no_proxy:-}${no_proxy:+,}repos.vd.sec.samsung.net" NO_PROXY="${NO_PROXY:-}${NO_PROXY:+,}repos.vd.sec.samsung.net" \
  LC_ALL=C CCACHE_DISABLE=1 TMPDIR="$B/tmp" gbs -c "$B/gbs.conf" build -A armv7l -B "$B/GBS-ROOT" -D "$W/build.conf" --threads 1 --fallback-to-native > "$B/gbs.log" 2>&1 ); rc=$?
LG=$(ls -1d $B/GBS-ROOT/local/repos/*/armv7l/logs | head -1); echo "   GBS_EXIT $rc  minutes $(( ($(date +%s)-T0)/60 ))  success: $(ls $LG/success 2>/dev/null | tr '\n' ' ') fail: $(ls $LG/fail 2>/dev/null | tr '\n' ' ')"
for lf in $LG/*/*/log.txt; do [ -f "$lf" ] && sed -E 's/^\[ *[0-9]+s\] ?//' $lf | grep -E 'installing (clang|llvm|libllvm|clang-accel|llvm-mlgo)[^ ]*-[0-9]' | sed 's/^/      /'; done
for lf in $LG/fail/*/log.txt; do [ -f "$lf" ] && sed -E 's/^\[ *[0-9]+s\] ?//' $lf | grep -E 'error:|Error [0-9]+' | awk '!s[$0]++' | head -15 | cut -c1-200 | sed 's/^/      /'; done
R=$B/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.0
echo "   compile command sample: $(sudo find $R/home/abuild/rpmbuild/BUILD -name '.*.o.cmd' 2>/dev/null | head -400 | sudo xargs -r grep -h -m1 -E '^(saved)?cmd_.*\.o :=' 2>/dev/null | grep -m1 clang | tr ' ' '\n' | grep -E 'clang$|^-mllvm|enable-ml|regalloc|^-O[0-9s]' | tr '\n' ' ')"
echo "   which clang ran: $(sudo readlink -f $R/usr/bin/clang 2>/dev/null) ; $(sudo chroot $R /usr/bin/clang --version 2>/dev/null | head -1)"
[ $rc = 0 ] || die "build failed"
echo "== 4 checks on the built rpms"
RP=$(ls -1d $B/GBS-ROOT/local/repos/*/armv7l/RPMS | head -1); X=$W/x; mkdir -p $X
for r in $RP/tztv-kernel-perf-*.rpm $RP/tztv-kernel-devel-*.rpm; do [ -f "$r" ] && (cd $X && rpm2cpio $r | cpio -idmu --quiet 2>/dev/null); done
for c in $(find $X -path '*kernel_header/perf/.config'); do echo "   perf .config: $(grep -E 'CONFIG_(CC_VERSION_TEXT|MLGO|MLGO_INLINER|MLGO_REGALLOC|LD_IS_LLD)=' $c | tr '\n' ' ')"; done
python3 - $X <<'PY'
import os, re, sys, glob, struct
X = sys.argv[1]; n = e = 0; vm = set()
for p in glob.glob(X + '/**/*.ko', recursive=True):
    d = open(p, 'rb').read()
    if d[:4] != b'\x7fELF': continue
    so, = struct.unpack_from('<I', d, 0x20); es, k, si = struct.unpack_from('<HHH', d, 0x2e)
    S = [struct.unpack_from('<10I', d, so + i * es) for i in range(k)]
    sn = [d[S[si][4] + s[0]: d.index(b'\0', S[si][4] + s[0])].decode('latin1') for s in S]
    n += 1; e += any('exidx' in x for x in sn); m = re.search(rb'vermagic=([^\0]*)', d); vm.add(m.group(1).decode() if m else '-')
print('   modules in tztv-kernel-perf: %d, with .ARM.exidx: %d, vermagic: %s' % (n, e, sorted(vm)[:3]))
PY
echo "   rpms: $(ls $RP | grep -v debug | tr '\n' ' ' | cut -c1-300)"
sudo rm -rf "${B:?}/GBS-ROOT/local/BUILD-ROOTS"
echo "S102C_DONE  repo (keep: module builds use it): $RP"
