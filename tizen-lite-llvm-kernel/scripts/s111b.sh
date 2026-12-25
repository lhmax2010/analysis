#!/bin/bash
# s111b: GCC check of the 18 earlier module shelves (14600226 ... 14600293, not vd_memps / kernel): A = pristine depot base, B = shelve
# content exactly (s111b_prep.py). Product GCC kernel, same base / product / build.conf as s104. Build result, new GCC warnings,
# .ko machine code A vs B (s108_cmp + x20_fn, full REAL list). Writes GCC_OK when every B package builds.
set -u
die() { echo "STOP: $*"; exit 1; }
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || die "not the LLVM Native Server"
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; B4=$(ls -1d $ROOT/gbs/s104-* | tail -1)
PROD=http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/repos/product/armv7l/packages/
BASE=http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/repos/base/armv7l/packages/
W=$ROOT/gbs/s111b-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p "$W/a/src" "$W/b/src" "$W/tmp" || die "work dir"
exec > >(tee "$W/report.txt") 2>&1
echo "W $W"; AV=$(df -Pk "$W" | awk 'NR==2{print $4}'); echo "free $((AV/1024/1024)) GB"; [ "$AV" -gt 83886080 ] || die "need > 80 GB free (run c2)"
p4 -c DEV-Toolchain-Tizen_Lite login -s >/dev/null 2>&1 || die "p4 ticket expired: p4 -c DEV-Toolchain-Tizen_Lite login"
echo "== 1 sources (A pristine base, B = shelve content)"; python3 $ROOT/bin/s111b_prep.py $W || die "prep"
sudo -v || die sudo; ( while true; do sudo -n -v 2>/dev/null; sleep 60; done ) & KA=$!; trap 'kill $KA 2>/dev/null' EXIT
for X in a b; do echo "== 2$X GBS, product GCC kernel, $([ $X = a ] && echo pristine || echo shelves)"
  cp $B4/build.conf $W/$X/build.conf; mkdir -p $W/$X/GBS-ROOT/local/repos/lite/armv7l/RPMS
  printf '[general]\nprofile = profile.lite\n[profile.lite]\nrepos = repo.product, repo.base\n[repo.product]\nurl = %s\n[repo.base]\nurl = %s\n' "$PROD" "$BASE" > $W/$X/gbs.conf
  T0=$(date +%s)
  ( cd $W/$X/src && env -u CC -u CXX -u CFLAGS -u CXXFLAGS -u CPPFLAGS -u LDFLAGS -u MAKEFLAGS -u KCFLAGS \
    no_proxy="${no_proxy:-}${no_proxy:+,}repos.vd.sec.samsung.net" NO_PROXY="${NO_PROXY:-}${NO_PROXY:+,}repos.vd.sec.samsung.net" \
    LC_ALL=C CCACHE_DISABLE=1 TMPDIR="$W/tmp" gbs -c $W/$X/gbs.conf build -A armv7l -B $W/$X/GBS-ROOT -D $W/$X/build.conf --threads 6 --fallback-to-native > $W/$X/gbs.log 2>&1 )
  LG=$W/$X/GBS-ROOT/local/repos/lite/armv7l/logs
  echo "   GBS_EXIT $?  minutes $(( ($(date +%s)-T0)/60 ))  success $(ls $LG/success 2>/dev/null | wc -l)  fail $(ls $LG/fail 2>/dev/null | wc -l): $(ls $LG/fail 2>/dev/null | tr '\n' ' ')"
  for lf in $LG/*/*/log.txt; do [ -f "$lf" ] || continue; n=$(basename $(dirname $lf))
    sed -E 's/^\[ *[0-9.]+s\] *//' $lf | grep -E '^[^ ]+:[0-9]+:[0-9]+: (warning|error): ' | sed -E 's|/home/abuild/rpmbuild/BUILD/[^/]+/||; s|^(\./)+||' | sort -u > $W/$X/w_$n.txt; done; done
echo "== 3 kernel used"; for X in a b; do k=$(ls $W/$X/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.*/usr/include/kernel_header/*/include/config/auto.conf 2>/dev/null | head -1)
  echo "   $X: $(sudo grep -h -E '^CONFIG_CC_IS_(GCC|CLANG)=' $k 2>/dev/null | tr '\n' ' ') $(sudo grep -h '^CONFIG_CC_VERSION_TEXT' $k 2>/dev/null)"; done
echo "== 4 per package (GBS logs): A / B, GCC warnings, new in B"; OK=1
LA=$W/a/GBS-ROOT/local/repos/lite/armv7l/logs; LB=$W/b/GBS-ROOT/local/repos/lite/armv7l/logs
for n in $( (ls $LA/success $LA/fail $LB/success $LB/fail 2>/dev/null) | grep -v ':$' | sort -u); do
  sa=$([ -d $LA/success/$n ] && echo ok || echo FAIL); sb=$([ -d $LB/success/$n ] && echo ok || echo FAIL); [ $sb = ok ] || OK=0
  nw=$(comm -13 <(sed -E 's/:[0-9]+:[0-9]+:/:/' $W/a/w_$n.txt 2>/dev/null | sort -u) <(sed -E 's/:[0-9]+:[0-9]+:/:/' $W/b/w_$n.txt 2>/dev/null | sort -u) | wc -l)
  printf '   %-44s A %-4s B %-4s  GCC warnings A %3s B %3s  new in B %s\n' $n $sa $sb $(cat $W/a/w_$n.txt 2>/dev/null | wc -l) $(cat $W/b/w_$n.txt 2>/dev/null | wc -l) $nw
  [ $sb = ok ] || sed -E 's/^\[ *[0-9.]+s\] *//' $LB/fail/$n/log.txt 2>/dev/null | grep -E ' error: |error:|Error [0-9]+' | grep -v '(ignored)' | awk '!s[$0]++' | head -8 | cut -c1-200 | sed 's/^/      /'
  [ "$nw" -gt 0 ] && comm -13 <(sed -E 's/:[0-9]+:[0-9]+:/:/' $W/a/w_$n.txt | sort -u) <(sed -E 's/:[0-9]+:[0-9]+:/:/' $W/b/w_$n.txt | sort -u) | head -6 | cut -c1-200 | sed 's/^/      + /'; done
echo "== 5 .ko machine code A vs B (GCC)"
python3 $ROOT/bin/s108_cmp.py $W/a/GBS-ROOT/local/repos/lite/armv7l/RPMS $W/b/GBS-ROOT/local/repos/lite/armv7l/RPMS $W/tmp/cmp | tee $W/tmp/cmp.txt
T=$(mktemp -d); for n in $(grep -E ' DIFF ' $W/tmp/cmp.txt | awk '{print $1}' | grep -vE -- '-(perf|release|rel)$'); do
  ra=$(ls $W/a/GBS-ROOT/local/repos/lite/armv7l/RPMS/$n-[0-9]*.armv7l.rpm | head -1); rb=$(ls $W/b/GBS-ROOT/local/repos/lite/armv7l/RPMS/$n-[0-9]*.armv7l.rpm | head -1); mkdir -p $T/a $T/b
  (cd $T/a && rpm2cpio $ra | cpio -idmu --quiet 2>/dev/null); (cd $T/b && rpm2cpio $rb | cpio -idmu --quiet 2>/dev/null)
  for k in $(cd $T/b && find . -name '*.ko'); do [ -f $T/a/$k ] || continue; o=$(python3 $ROOT/bin/x20_fn.py $T/a/$k $T/b/$k); echo "$o" | grep -q REAL && { echo "-- $n $k"; echo "$o" | head -40; }; done; rm -rf "${T:?}"/a "${T:?}"/b; done; rm -rf "${T:?}"
echo "== 6 result"; [ $OK = 1 ] && { touch $W/GCC_OK; echo "   GCC_OK: all shelve packages built with the product GCC kernel"; } || echo "   GCC: B FAILURES above"
echo "S111B_DONE  report: $W/report.txt"
