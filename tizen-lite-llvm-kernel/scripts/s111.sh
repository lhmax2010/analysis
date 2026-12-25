#!/bin/bash
# s111: GCC compatibility of our module fixes. Product GCC kernel (no LLVM kernel repo), same base / product / build.conf as s104.
# A = pristine sources (root commit of each tree), B = our shelved sources (latest s108b tree, else s108 tree). Every package with a change
# is built in A and B; then: build result per package, GCC warnings new in B, .ko machine code A vs B (s108_cmp + x20_fn layout masking).
# core-tv (mdp_core_mtk) from the newest s108d tree that passed its clang gate. Excluded: vd_memps (14600291 is in the O2/Os fix set,
# built by the -Os track with GCC, both confs). Writes GCC_OK when every B package builds (s109d requires it).
set -u
die() { echo "STOP: $*"; exit 1; }
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || die "not the LLVM Native Server"
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; B4=$(ls -1d $ROOT/gbs/s104-* | tail -1); W8=$(ls -1d $ROOT/gbs/s108-* | tail -1); W8B=$(ls -1d $ROOT/gbs/s108b-* | tail -1); W8D=$(ls -1d $ROOT/gbs/s108d-* | tail -1)
PROD=http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/repos/product/armv7l/packages/
BASE=http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/repos/base/armv7l/packages/
W=$ROOT/gbs/s111-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p "$W/a/src" "$W/b/src" "$W/tmp" || die "work dir"
exec > >(tee "$W/report.txt") 2>&1
echo "W $W   trees: $W8 + $W8B"; AV=$(df -Pk "$W" | awk 'NR==2{print $4}'); echo "free $((AV/1024/1024)) GB"; [ "$AV" -gt 104857600 ] || die "need > 100 GB free (run c2)"
G="git -c core.hooksPath=/dev/null -c commit.gpgsign=false -c user.name=s111 -c user.email=s111@localhost"
echo "== 1 sources"; N=0
for R in $W8/src/*/; do p=$(basename $R); case $p in vd_memps) continue;; esac
  S=$R; [ -d "$W8B/src/$p/.git" ] && S=$W8B/src/$p
  if [ $p = mdp_core_mtk ]; then [ -f $W8D/GATE_OK ] || { echo "   mdp_core_mtk: $W8D has no GATE_OK -> not in this run"; continue; }; S=$W8D/src/mdp_core_mtk
    [ "$(git -C $S log -1 --format=%s)" = "s108d fixes" ] || die "core-tv tree HEAD is not 's108d fixes'"; fi
  [ -d "$S/.git" ] || continue
  rt=$(git -C $S rev-list --max-parents=0 HEAD | head -1); git -C $S diff --quiet $rt HEAD && continue
  grep -q 'test only' $S/packaging/*.spec 2>/dev/null && die "$p: test-only lines in $S"
  $G clone -q $S $W/b/src/$p && $G clone -q $S $W/a/src/$p && (cd $W/a/src/$p && $G checkout -q -b pristine $rt) || die "clone $p"
  N=$((N+1)); echo "   $p  ($(basename $(dirname $(dirname $S))))  $(git -C $S diff --shortstat $rt HEAD | sed 's/^ //')"; done
echo "   packages: $N"; [ $N -gt 0 ] || die "no packages"
sudo -v || die sudo; ( while true; do sudo -n -v 2>/dev/null; sleep 60; done ) & KA=$!; trap 'kill $KA 2>/dev/null' EXIT
for X in a b; do echo "== 2$X GBS, product GCC kernel, $([ $X = a ] && echo pristine || echo ours)"
  cp $B4/build.conf $W/$X/build.conf; mkdir -p $W/$X/GBS-ROOT/local/repos/lite/armv7l/RPMS
  printf '[general]\nprofile = profile.lite\n[profile.lite]\nrepos = repo.product, repo.base\n[repo.product]\nurl = %s\n[repo.base]\nurl = %s\n' "$PROD" "$BASE" > $W/$X/gbs.conf
  T0=$(date +%s)
  ( cd $W/$X/src && env -u CC -u CXX -u CFLAGS -u CXXFLAGS -u CPPFLAGS -u LDFLAGS -u MAKEFLAGS -u KCFLAGS \
    no_proxy="${no_proxy:-}${no_proxy:+,}repos.vd.sec.samsung.net" NO_PROXY="${NO_PROXY:-}${NO_PROXY:+,}repos.vd.sec.samsung.net" \
    LC_ALL=C CCACHE_DISABLE=1 TMPDIR="$W/tmp" gbs -c $W/$X/gbs.conf build -A armv7l -B $W/$X/GBS-ROOT -D $W/$X/build.conf --threads 6 --fallback-to-native > $W/$X/gbs.log 2>&1 )
  LG=$W/$X/GBS-ROOT/local/repos/lite/armv7l/logs
  echo "   GBS_EXIT $?  minutes $(( ($(date +%s)-T0)/60 ))  success $(ls $LG/success 2>/dev/null | wc -l)  fail $(ls $LG/fail 2>/dev/null | wc -l): $(ls $LG/fail 2>/dev/null | sed -E 's/-[0-9][^-]*-[^-]*$//' | tr '\n' ' ')"
  for lf in $LG/*/*/log.txt; do [ -f "$lf" ] || continue; n=$(basename $(dirname $lf) | sed -E 's/-[0-9][^-]*-[^-]*$//')
    sed -E 's/^\[ *[0-9.]+s\] *//' $lf | grep -E '^[^ ]+:[0-9]+:[0-9]+: (warning|error): ' | sed -E 's|/home/abuild/rpmbuild/BUILD/[^/]+/||; s|^(\./)+||' | sort -u > $W/$X/w_$n.txt; done; done
echo "== 3 kernel used (must be the product GCC kernel)"
for X in a b; do k=$(ls $W/$X/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.*/usr/include/kernel_header/*/include/config/auto.conf 2>/dev/null | head -1)
  echo "   $X: $(sudo grep -h -E '^CONFIG_CC_IS_(GCC|CLANG)=' $k 2>/dev/null | tr '\n' ' ') $(sudo grep -h '^CONFIG_CC_VERSION_TEXT' $k 2>/dev/null)"; done
F=$(ls $W/b/GBS-ROOT/local/repos/lite/armv7l/RPMS/*.armv7l.rpm 2>/dev/null | head -1); T=$(mktemp -d)
for r in $(ls $W/b/GBS-ROOT/local/repos/lite/armv7l/RPMS/*.armv7l.rpm | head -40); do (cd $T && rpm2cpio $r | cpio -idmu --quiet 2>/dev/null); done
echo "   .ko .comment in B: $(find $T -name '*.ko' | head -50 | xargs -r -n1 readelf -p .comment 2>/dev/null | grep -oE '(GCC|clang)[^]]*' | sort | uniq -c | head -3 | tr '\n' ';')"; rm -rf "${T:?}"
echo "== 4 per package: A / B build, GCC warnings new in B"
OK=1; for d in $W/b/src/*/; do p=$(basename $d); sp=$(ls $d/packaging/*.spec | head -1); n=$(awk '/^Name:/{print $2; exit}' $sp)
  ra=$(ls $W/a/GBS-ROOT/local/repos/lite/armv7l/RPMS/$n-[0-9]*.armv7l.rpm 2>/dev/null | head -1); rb=$(ls $W/b/GBS-ROOT/local/repos/lite/armv7l/RPMS/$n-[0-9]*.armv7l.rpm 2>/dev/null | head -1)
  nw=$(comm -13 <(sed -E 's/:[0-9]+:[0-9]+:/:/' $W/a/w_$n.txt 2>/dev/null | sort -u) <(sed -E 's/:[0-9]+:[0-9]+:/:/' $W/b/w_$n.txt 2>/dev/null | sort -u) | wc -l)
  printf '   %-34s A %-4s B %-4s  GCC warnings A %3s B %3s  new in B %s\n' $n $([ -n "$ra" ] && echo ok || echo FAIL) $([ -n "$rb" ] && echo ok || echo FAIL) $(cat $W/a/w_$n.txt 2>/dev/null | wc -l) $(cat $W/b/w_$n.txt 2>/dev/null | wc -l) $nw
  [ -n "$rb" ] || { OK=0; lf=$(ls $W/b/GBS-ROOT/local/repos/lite/armv7l/logs/fail/$n-*/log.txt 2>/dev/null | head -1); [ -n "$lf" ] && sed -E 's/^\[ *[0-9.]+s\] *//' $lf | grep -E ' error: |error:|Error [0-9]+' | grep -v '(ignored)' | awk '!s[$0]++' | head -8 | cut -c1-200 | sed 's/^/      /'; }
  [ "$nw" -gt 0 ] && comm -13 <(sed -E 's/:[0-9]+:[0-9]+:/:/' $W/a/w_$n.txt | sort -u) <(sed -E 's/:[0-9]+:[0-9]+:/:/' $W/b/w_$n.txt | sort -u) | head -6 | cut -c1-200 | sed 's/^/      + /'; done
echo "== 5 .ko machine code A vs B (GCC)"
python3 $ROOT/bin/s108_cmp.py $W/a/GBS-ROOT/local/repos/lite/armv7l/RPMS $W/b/GBS-ROOT/local/repos/lite/armv7l/RPMS $W/tmp/cmp | tee $W/tmp/cmp.txt
T=$(mktemp -d); for n in $(grep -E ' DIFF ' $W/tmp/cmp.txt | awk '{print $1}'); do
  ra=$(ls $W/a/GBS-ROOT/local/repos/lite/armv7l/RPMS/$n-[0-9]*.armv7l.rpm | head -1); rb=$(ls $W/b/GBS-ROOT/local/repos/lite/armv7l/RPMS/$n-[0-9]*.armv7l.rpm | head -1); mkdir -p $T/a $T/b
  (cd $T/a && rpm2cpio $ra | cpio -idmu --quiet 2>/dev/null); (cd $T/b && rpm2cpio $rb | cpio -idmu --quiet 2>/dev/null)
  for k in $(cd $T/b && find . -name '*.ko'); do [ -f $T/a/$k ] || continue; o=$(python3 $ROOT/bin/x20_fn.py $T/a/$k $T/b/$k); echo "$o" | grep -q REAL && { echo "-- $n $k"; echo "$o" | head -12; }; done; rm -rf "${T:?}"/a "${T:?}"/b; done; rm -rf "${T:?}"
echo "== 6 result"; [ $OK = 1 ] && { touch $W/GCC_OK; echo "   GCC_OK: all B packages built with the product GCC kernel"; } || echo "   GCC: B FAILURES above (no GCC_OK)"
echo "   expected REAL code changes (from the clang round): drm crtc_set_prop / mdp_drm_flush_kern_all_ipi / mdp_drm_post_hwcapt, logo demura_core_ver10"
echo "S111_DONE  report: $W/report.txt"
