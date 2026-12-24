#!/bin/bash
# s108b: second round for the 5 packages that failed in s108 (audio-amp, ethernet-switch, wifi-drivers-LIC, mdp_core_mtk, vd_memps),
# normal build (no test flags). Trees = the s108 trees + s108b_patch.py; vd_memps CMakeLists = shelve 14600291 as updated by s110.
# Gate (GATE_OK file, required by s109a): all 5 build; .ko machine code of audio-amp / ethernet-switch / LIC identical to s104
# (layout-only allowed); gcc -Q: LIC's trailing -Wall changes no GCC warning with the kernel's real sequence (-Wno-format ... -Wnonnull).
set -u
die() { echo "STOP: $*"; exit 1; }
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || die "not the LLVM Native Server"
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; B4=$(ls -1d $ROOT/gbs/s104-* | tail -1); W8=$(ls -1d $ROOT/gbs/s108-* | tail -1); C4=DEV-Toolchain-Tizen_Lite
PROD=http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/repos/product/armv7l/packages/
BASE=http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/repos/base/armv7l/packages/
W=$ROOT/gbs/s108b-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p "$W/src" "$W/tmp" "$W/diag" || die "work dir"
exec > >(tee "$W/report.txt") 2>&1
echo "W $W   trees from $W8"; p4 -c $C4 login -s >/dev/null 2>&1 || die "p4 ticket expired: p4 -c $C4 login"
G="git -c core.hooksPath=/dev/null -c commit.gpgsign=false -c user.name=s108b -c user.email=s108b@localhost"
PK="tztv-audio-amp tztv-ethernet-switch wifi-drivers-LIC mdp_core_mtk vd_memps"
for p in $PK; do $G clone -q "$W8/src/$p" "$W/src/$p" || die "clone $p"; done
echo "== 1 fixes"; python3 $ROOT/bin/s108b_patch.py "$W/src"; PX=$?
p4 -c $C4 print -q '//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/VDLINUX/CSP/vd_memps/bpftools/irq_storm/CMakeLists.txt@=14600291' > $W/src/vd_memps/bpftools/irq_storm/CMakeLists.txt || die "p4 print 14600291"
echo "   vd_memps CMakeLists from 14600291: md5 $(md5sum < $W/src/vd_memps/bpftools/irq_storm/CMakeLists.txt | cut -c1-32) (expect f93544db68aa2acbdb1ebb826f425a77)"
for p in $PK; do (cd $W/src/$p && $G add -A . && $G commit -q -m "s108b fixes" && echo "   $p: $(git diff --shortstat HEAD~1 | sed 's/^ //')"); done
[ $PX = 0 ] || die "patch failed (see STOP lines)"
echo "== 2 GBS armv7l, 5 packages (no test flags)"
cp $B4/build.conf $W/build.conf; L=$W/GBS-ROOT/local/repos/lite/armv7l/RPMS; mkdir -p "$L" "$W/krepo"
cp $B4/krepo/tztv-kernel*.rpm "$L/" && cp $B4/krepo/tztv-kernel*.rpm "$W/krepo/" && createrepo_c -q "$W/GBS-ROOT/local/repos/lite/armv7l" && createrepo_c -q "$W/krepo" || die "kernel repo"
printf '[general]\nprofile = profile.lite\n[profile.lite]\nrepos = repo.kernel, repo.product, repo.base\n[repo.kernel]\nurl = %s\n[repo.product]\nurl = %s\n[repo.base]\nurl = %s\n' "$W/krepo" "$PROD" "$BASE" > "$W/gbs.conf"
sudo -v || die sudo; ( while true; do sudo -n -v 2>/dev/null; sleep 60; done ) & KA=$!; trap 'kill $KA 2>/dev/null' EXIT
T0=$(date +%s)
( cd "$W/src" && env -u CC -u CXX -u CFLAGS -u CXXFLAGS -u CPPFLAGS -u LDFLAGS -u MAKEFLAGS -u KCFLAGS \
  no_proxy="${no_proxy:-}${no_proxy:+,}repos.vd.sec.samsung.net" NO_PROXY="${NO_PROXY:-}${NO_PROXY:+,}repos.vd.sec.samsung.net" \
  LC_ALL=C CCACHE_DISABLE=1 TMPDIR="$W/tmp" gbs -c "$W/gbs.conf" build -A armv7l -B "$W/GBS-ROOT" -D "$W/build.conf" --threads 5 --fallback-to-native > "$W/gbs.log" 2>&1 )
echo "GBS_EXIT $?  minutes $(( ($(date +%s)-T0)/60 ))"; LG=$W/GBS-ROOT/local/repos/lite/armv7l/logs
NS=$(ls $LG/success 2>/dev/null | wc -l); echo "   success $NS  fail $(ls $LG/fail 2>/dev/null | wc -l): $(ls $LG/fail 2>/dev/null | tr '\n' ' ')"
for lf in "$LG"/*/*/log.txt; do [ -f "$lf" ] || continue; n=$(basename "$(dirname "$lf")")
  sed -E 's/^\[ *[0-9.]+s\] *//' "$lf" | grep -E '^[^ ]+:[0-9]+:[0-9]+: (warning|error): |error:|Error [0-9]+' | grep -v -E 'pragma-messages|\(ignored\)' | awk '!s[$0]++' > "$W/diag/$n.txt"
  [ -s "$W/diag/$n.txt" ] && { echo "-- $n"; head -15 "$W/diag/$n.txt" | cut -c1-220 | sed 's/^/   /'; }; done
grep -h -E 'skipping irq_storm|cannot run here' $LG/*/vd_memps-*/log.txt 2>/dev/null | head -2 | sed 's/^/   vd_memps: /'
echo "== 3 .ko machine code vs s104"; python3 $ROOT/bin/s108_cmp.py "$B4/GBS-ROOT/local/repos/lite/armv7l/RPMS" "$L" "$W/tmp/cmp" | tee $W/tmp/cmp.txt
T=$(mktemp -d); for p in tztv-audio-amp tztv-ethernet-switch wifi-drivers-LIC; do grep -q "^   $p .*DIFF" $W/tmp/cmp.txt || continue
  r4=$(ls $B4/GBS-ROOT/local/repos/lite/armv7l/RPMS/$p-[0-9]*.armv7l.rpm | head -1); r8=$(ls $L/$p-[0-9]*.armv7l.rpm | head -1); mkdir -p $T/4 $T/8
  (cd $T/4 && rpm2cpio $r4 | cpio -idmu --quiet 2>/dev/null); (cd $T/8 && rpm2cpio $r8 | cpio -idmu --quiet 2>/dev/null)
  for k in $(cd $T/8 && find . -name '*.ko'); do echo "-- $p $k"; python3 $ROOT/bin/x20_fn.py $T/4/$k $T/8/$k | tee -a $W/tmp/fn.txt; done; rm -rf $T/4 $T/8; done; rm -rf "${T:?}"
echo "== 4 gcc -Q: LIC trailing -Wall with the kernel's real sequence"
K=$(mktemp -d); (cd $K && rpm2cpio $(ls $W/krepo/tztv-kernel-devel-*.rpm | head -1) | cpio -idmu --quiet 2>/dev/null); KK=$K/usr/include/kernel_header/perf
NO=$( (grep -ohE 'cc-disable-warning, *[a-z0-9=-]+' $KK/Makefile $KK/scripts/Makefile.extrawarn | sed -E 's/.*, *//; s/^/-Wno-/'; grep -hE '^\s*KBUILD_CFLAGS\s*\+?=' $KK/Makefile $KK/scripts/Makefile.extrawarn | grep -oE '(^|\s)-Wno-[a-z0-9=-]+' ) | sort -u | tr '\n' ' '); rm -rf "${K:?}"
R=""; for r in $W/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.* $B4/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.*; do sudo test -x $r/usr/bin/gcc && { R=$r; break; }; done
RE="-Wformat-extra-args -Wformat-invalid-specifier -Wformat-zero-length -Wnonnull"; QOK=0
if [ -n "$R" ]; then sudo chroot $R /usr/bin/gcc -Q --help=warnings -Wall $NO $RE 2>/dev/null > $W/tmp/q1; sudo chroot $R /usr/bin/gcc -Q --help=warnings -Wall $NO $RE -Werror -Wall 2>/dev/null > $W/tmp/q2
  cmp -s $W/tmp/q1 $W/tmp/q2 && QOK=1; echo "   kernel -Wall + $(echo $NO | wc -w) -Wno-* + re-enabled ($RE) vs + LIC -Werror -Wall: $([ $QOK = 1 ] && echo IDENTICAL || echo DIFFERENT) ($(wc -l < $W/tmp/q1) lines)"; diff $W/tmp/q1 $W/tmp/q2 | head -6 | sed 's/^/   /'; fi
echo "== 5 gate"
OK=1; [ "$NS" = 5 ] || { OK=0; echo "   not all 5 built"; }
grep -E '^\s+REAL' $W/tmp/fn.txt 2>/dev/null | sed 's/^/   code change: /' && OK=0
[ $QOK = 1 ] || { OK=0; echo "   gcc -Q not identical"; }
[ $OK = 1 ] && { touch $W/GATE_OK; echo "   GATE_OK: s109a may create the shelves"; } || echo "   GATE FAILED: no shelves"
echo "S108B_DONE"
