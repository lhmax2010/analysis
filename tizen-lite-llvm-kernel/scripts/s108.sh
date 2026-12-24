#!/bin/bash
# s108: the 48 X24UL module packages again, now with the fixes (s108_patch.py) and WITHOUT any test flag (no KCFLAGS, no make -k):
# this is the normal build. Sources = s104's staged trees (X24UL CL + our 19 shelves) + fixes. Same kernel RPMs / base / product / build.conf
# as s104. Then: per package result, clang diagnostics left, .ko machine code vs s104 (code-neutral fixes must give identical code),
# and the open points for core-tv / vd_memps / LIC -Wall (gcc -Q proof). No P4 writes (shelves come after this run). Output stays here.
set -u
die() { echo "STOP: $*"; exit 1; }
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || die "not the LLVM Native Server"
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; B4=$(ls -1d $ROOT/gbs/s104-* | tail -1); [ -d "$B4/src" ] || die "no s104"
PROD=http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/repos/product/armv7l/packages/
BASE=http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/repos/base/armv7l/packages/
W=$ROOT/gbs/s108-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p "$W/src" "$W/tmp" "$W/diag" || die "work dir"
exec > >(tee "$W/report.txt") 2>&1
echo "W $W   from $B4"; AV=$(df -Pk "$W" | awk 'NR==2{print $4}'); echo "free $((AV/1024/1024)) GB"; [ "$AV" -gt 62914560 ] || die "need > 60 GB free"
G="git -c core.hooksPath=/dev/null -c commit.gpgsign=false -c user.name=s108 -c user.email=s108@localhost"
echo "== 1 sources: s104 trees without the s104 test-flag commit"
for R in $B4/src/*/; do p=$(basename $R); [ -d "$R/.git" ] || continue
  [ "$(cd $R && git log -1 --format=%s)" = s104-test-flags ] || die "$p: s104 HEAD is not the test-flag commit"
  $G clone -q "$R" "$W/src/$p" && (cd "$W/src/$p" && $G checkout -q -b s108 HEAD~1) || die "clone $p"; done
echo "   trees: $(ls -d $W/src/*/.git | wc -l)   test-flag lines left: $(grep -l 's104 test only' $W/src/*/packaging/*.spec 2>/dev/null | wc -l)"
echo "== 2 fixes"; python3 $ROOT/bin/s108_patch.py "$W/src" "$B4/diag"; echo "   patch exit $?"
for R in $W/src/*/; do (cd $R && [ -n "$(git status --porcelain)" ] && { $G add -A . && $G commit -q -m "s108 clang fixes" && echo "   $(basename $R): $(git diff --shortstat HEAD~1 | sed 's/^ //')"; }); done
echo "== 3 GBS armv7l (no test flags)"
cp $B4/build.conf $W/build.conf; L=$W/GBS-ROOT/local/repos/lite/armv7l/RPMS; mkdir -p "$L" "$W/krepo"
cp $B4/krepo/tztv-kernel*.rpm "$L/" && cp $B4/krepo/tztv-kernel*.rpm "$W/krepo/" || die "kernel RPMs"
createrepo_c -q "$W/GBS-ROOT/local/repos/lite/armv7l" && createrepo_c -q "$W/krepo" || die createrepo
printf '[general]\nprofile = profile.lite\n[profile.lite]\nrepos = repo.kernel, repo.product, repo.base\n[repo.kernel]\nurl = %s\n[repo.product]\nurl = %s\n[repo.base]\nurl = %s\n' "$W/krepo" "$PROD" "$BASE" > "$W/gbs.conf"
sudo -v || die "sudo needed by gbs"; ( while true; do sudo -n -v 2>/dev/null; sleep 60; done ) & KA=$!; trap 'kill $KA 2>/dev/null' EXIT
T0=$(date +%s)
( cd "$W/src" && env -u CC -u CXX -u CFLAGS -u CXXFLAGS -u CPPFLAGS -u LDFLAGS -u MAKEFLAGS -u KCFLAGS \
  no_proxy="${no_proxy:-}${no_proxy:+,}repos.vd.sec.samsung.net" NO_PROXY="${NO_PROXY:-}${NO_PROXY:+,}repos.vd.sec.samsung.net" \
  LC_ALL=C CCACHE_DISABLE=1 TMPDIR="$W/tmp" \
  gbs -c "$W/gbs.conf" build -A armv7l -B "$W/GBS-ROOT" -D "$W/build.conf" --threads 6 --fallback-to-native > "$W/gbs.log" 2>&1 )
echo "GBS_EXIT $?  minutes $(( ($(date +%s)-T0)/60 ))"; LG=$W/GBS-ROOT/local/repos/lite/armv7l/logs
echo "   logs: success $(ls $LG/success 2>/dev/null | wc -l)  fail $(ls $LG/fail 2>/dev/null | wc -l)   fail: $(ls $LG/fail 2>/dev/null | sed -E 's/-[0-9][^-]*-[^-]*$//' | tr '\n' ' ')"
echo "== 4 clang diagnostics left (unique; #pragma message excluded)"
for lf in "$LG"/*/*/log.txt; do [ -f "$lf" ] || continue; n=$(basename "$(dirname "$lf")")
  sed -E 's/^\[ *[0-9.]+s\] *//' "$lf" | grep -E '^[^ ]+:[0-9]+:[0-9]+: (warning|error): ' | grep -v 'pragma-messages' \
   | sed -E 's|/home/abuild/rpmbuild/BUILD/[^/]+/||; s|^(\./)+||' | awk '!s[$0]++' > "$W/diag/$n.txt"
  [ -s "$W/diag/$n.txt" ] && { echo "-- $n ($(wc -l < $W/diag/$n.txt))"; head -12 "$W/diag/$n.txt" | cut -c1-200 | sed 's/^/   /'; }; done
echo "== 5 failed packages: first real error lines"
for lf in "$LG"/fail/*/log.txt; do [ -f "$lf" ] || continue; echo "-- $(basename $(dirname $lf))"
  sed -E 's/^\[ *[0-9.]+s\] *//' "$lf" | awk '/Executing\(%build\)/{on=1} on' | grep -E ' error: |error:|Error [0-9]+|\*\*\* \[' | grep -v '(ignored)' | awk '!s[$0]++' | head -8 | cut -c1-200 | sed 's/^/   /'; done
echo "== 6 .ko machine code vs s104 (executable sections + relocations)"
python3 $ROOT/bin/s108_cmp.py "$B4/GBS-ROOT/local/repos/lite/armv7l/RPMS" "$L" "$W/tmp/cmp"
echo "== 7 open points"
K=$(mktemp -d); (cd $K && rpm2cpio $(ls $W/krepo/tztv-kernel-devel-*.rpm | head -1) | cpio -idmu --quiet 2>/dev/null); KK=$K/usr/include/kernel_header/perf
echo "-- kernel -Werror context"; for l in 837 1057; do sed -n "$((l-6)),$((l+1))p" $KK/Makefile | sed "s/^/   $l| /"; done
NO=$( (grep -ohE 'cc-disable-warning, *[a-z0-9=-]+' $KK/Makefile $KK/scripts/Makefile.extrawarn | sed -E 's/.*, *//; s/^/-Wno-/'; grep -hE '^\s*KBUILD_CFLAGS\s*\+?=' $KK/Makefile $KK/scripts/Makefile.extrawarn | grep -oE '(^|\s)-Wno-[a-z0-9=-]+' ) | sort -u | tr '\n' ' ')
R=""; for r in $W/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.* $B4/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.*; do sudo test -x $r/usr/bin/gcc && { R=$r; break; }; done
if [ -n "$R" ]; then
  sudo chroot $R /usr/bin/gcc -Q --help=warnings -Wall $NO 2>/dev/null > $W/tmp/q1; sudo chroot $R /usr/bin/gcc -Q --help=warnings -Wall $NO -Werror -Wall 2>/dev/null > $W/tmp/q2
  echo "-- LIC -Wall, GCC: kernel -Wall + $(echo $NO | wc -w) kernel -Wno-* ; enabled-warning list without vs with LIC's trailing -Wall: $(cmp -s $W/tmp/q1 $W/tmp/q2 && echo IDENTICAL || echo "DIFFERENT: $(diff $W/tmp/q1 $W/tmp/q2 | grep -c '^[<>]') lines") ($(wc -l < $W/tmp/q1) lines; unused-but-set-variable: $(grep -E 'Wunused-but-set-variable ' $W/tmp/q2 | tr -s ' '))"
  diff $W/tmp/q1 $W/tmp/q2 | head -6 | sed 's/^/   /'; fi
echo "-- drm crtc_set_prop 917-955"; sed -n '917,955p' $W/src/mdp_drm_mtk/X24UL/mdp_drm_crtc.c | cut -c1-150 | awk '{printf "   %4d| %s\n", 916+NR, $0}'
echo "-- core-tv: where the utopia kdrv compiler comes from"; C=$W/src/mdp_core_mtk/X24UL
grep -rn -E 'KERNEL_MAKE_OPTION|armv7l-tizen-linux|TOOLCHAIN[A-Z_]*[[:space:]]*[:?]?=|(^|[[:space:]])CC[[:space:]]*[:?]?=|CROSS_COMPILE[[:space:]]*[:?]?=' $C/Makefile $C/utopia3k/Makefile $C/utopia3k/projects/build 2>/dev/null --include=Makefile* --include=*.mk --include=.config | grep -v '^\s*#' | head -20 | cut -c1-200 | sed "s|$C/||;s/^/   /"
echo "-- vd_memps tree"; V=$W/src/vd_memps; ls $V | tr '\n' ' ' | sed 's/^/   /'; echo; find $V -maxdepth 3 -type d -not -path '*/.git*' | sed "s|$V/||" | head -20 | tr '\n' ' ' | sed 's/^/   /'; echo
sed -n '115,140p' $V/packaging/memps.spec | sed 's/^/   spec| /'
for u in $BASE $PROD; do c=$(curl -s --noproxy '*' -o $W/tmp/rm.xml -w '%{http_code}' ${u}repodata/repomd.xml); pm=$(grep -oE 'href="[^"]*primary[^"]*"' $W/tmp/rm.xml 2>/dev/null | head -1 | sed 's/href="//;s/"$//')
  echo "   $(echo $u | grep -oE '(base|product)/') repomd http $c primary=$pm"; [ -n "$pm" ] || continue
  curl -s --noproxy '*' -o $W/tmp/pm ${u}$pm; case "$(file -b $W/tmp/pm)" in gzip*) gunzip -c $W/tmp/pm;; Zstandard*) zstd -dc $W/tmp/pm;; XZ*) xz -dc $W/tmp/pm;; bzip2*) bzip2 -dc $W/tmp/pm;; *) cat $W/tmp/pm;; esac > $W/tmp/pm.xml
  echo "      $(file -b $W/tmp/pm | cut -c1-40); packages $(grep -c '<package ' $W/tmp/pm.xml); bpf names: $(grep -oE '<name>[^<]*bpf[^<]*</name>' $W/tmp/pm.xml | sed 's/<[^>]*>//g' | sort -u | tr '\n' ' '); libLLVM provides: $(grep -oE 'name="libLLVM[^"]*"' $W/tmp/pm.xml | sort -u | head -4 | tr '\n' ' ')"
  h=$(awk '/<name>vd_memps<\/name>/{f=1} f&&/<location href=/{print; exit}' $W/tmp/pm.xml | grep -oE 'href="[^"]+"' | sed 's/href="//;s/"$//'); [ -n "$h" ] && { echo "      vd_memps: $h"; rpm -qlp "${u}$h" 2>/dev/null | grep -E 'irq_storm|bpftool|bpftrace|libLLVM' | head -6 | sed 's/^/         /'; }; done
rm -rf "${K:?}"
echo "S108_DONE  report: $W/report.txt"
