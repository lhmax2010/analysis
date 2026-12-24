#!/bin/bash
# s108c: (1) gate for the 4 packages s108b verified (core-tv excluded) -> s109a shelves them; (2) TEST build of mdp_core_mtk only, with the
# s104 test flags (-ferror-limit=0, -Wno-error=<groups>, make -k) so that every clang diagnostic of utopia is listed in one run. No P4 writes here.
set -u
die() { echo "STOP: $*"; exit 1; }
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || die "not the LLVM Native Server"
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; B4=$(ls -1d $ROOT/gbs/s104-* | tail -1); W8B=$(ls -1d $ROOT/gbs/s108b-* | tail -1)
PROD=http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/repos/product/armv7l/packages/
BASE=http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/repos/base/armv7l/packages/
W=$ROOT/gbs/s108c-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p "$W/src" "$W/tmp" || die "work dir"
exec > >(tee "$W/report.txt") 2>&1
echo "W $W"
G="git -c core.hooksPath=/dev/null -c commit.gpgsign=false -c user.name=s108c -c user.email=s108c@localhost"
$G clone -q $W8B/src/mdp_core_mtk $W/src/mdp_core_mtk || die clone
NOERR="strict-prototypes deprecated-non-prototype unused-but-set-variable unused-but-set-parameter unused-variable unused-function unused-const-variable unused-value unused-result unused-label unused-local-typedef format format-security format-extra-args format-zero-length format-truncation format-overflow header-guard sometimes-uninitialized uninitialized typedef-redefinition c23-extensions gnu-folding-constant self-assign implicit-fallthrough cast-function-type-strict cast-function-type parentheses-equality parentheses memsize-comparison bitwise-instead-of-logical frame-larger-than misleading-indentation logical-not-parentheses unknown-directives array-bounds array-bounds-pointer-arithmetic empty-body tautological-overlap-compare tautological-compare tautological-constant-out-of-range-compare tautological-pointer-compare single-bit-bitfield-constant-conversion constant-conversion invalid-source-encoding unknown-warning-option unknown-pragmas missing-prototypes enum-conversion pointer-sign pointer-bool-conversion int-to-pointer-cast pointer-to-int-cast void-pointer-to-int-cast void-pointer-to-enum-cast pointer-to-enum-cast address-of-packed-member compare-distinct-pointer-types incompatible-pointer-types-discards-qualifiers incompatible-pointer-types incompatible-function-pointer-types int-conversion implicit-function-declaration implicit-int return-type sizeof-array-argument sizeof-pointer-memaccess array-parameter shift-count-overflow shift-negative-value absolute-value string-plus-int non-literal-null-conversion null-pointer-arithmetic gnu-variable-sized-type-not-at-end flexible-array-extensions varargs dangling-else comment unsequenced excess-initializers initializer-overrides missing-braces int-in-bool-context fortify-source builtin-requires-header macro-redefined gnu-designator unused-command-line-argument deprecated-declarations knr-promoted-parameter"
KCF="-ferror-limit=0 $(for x in $NOERR; do printf ' -Wno-error=%s' $x; done)"
INJ='# s108c test only (diagnostics listing)\nexport KCFLAGS="${KCFLAGS:-} '"$KCF"'"\nexport MAKEFLAGS="${MAKEFLAGS:-} -k"'
for sp in $W/src/mdp_core_mtk/packaging/*.spec; do for sec in prep build install; do sed -i "0,/^%$sec\b.*/s//&\n$INJ/" "$sp"; done; done
(cd $W/src/mdp_core_mtk && $G add -A . && $G commit -q -m s108c-test-flags)
echo "   test-flag specs: $(grep -l 's108c test only' $W/src/mdp_core_mtk/packaging/*.spec | wc -l), -Wno-error groups: $(echo $NOERR | wc -w)"
cp $B4/build.conf $W/build.conf; L=$W/GBS-ROOT/local/repos/lite/armv7l/RPMS; mkdir -p "$L" "$W/krepo"
cp $B4/krepo/tztv-kernel*.rpm "$L/" && cp $B4/krepo/tztv-kernel*.rpm "$W/krepo/" && createrepo_c -q "$W/GBS-ROOT/local/repos/lite/armv7l" && createrepo_c -q "$W/krepo" || die "kernel repo"
printf '[general]\nprofile = profile.lite\n[profile.lite]\nrepos = repo.kernel, repo.product, repo.base\n[repo.kernel]\nurl = %s\n[repo.product]\nurl = %s\n[repo.base]\nurl = %s\n' "$W/krepo" "$PROD" "$BASE" > "$W/gbs.conf"
sudo -v || die sudo; ( while true; do sudo -n -v 2>/dev/null; sleep 60; done ) & KA=$!; trap 'kill $KA 2>/dev/null' EXIT
T0=$(date +%s)
( cd "$W/src" && env -u CC -u CXX -u CFLAGS -u CXXFLAGS -u CPPFLAGS -u LDFLAGS -u MAKEFLAGS -u KCFLAGS \
  no_proxy="${no_proxy:-}${no_proxy:+,}repos.vd.sec.samsung.net" NO_PROXY="${NO_PROXY:-}${NO_PROXY:+,}repos.vd.sec.samsung.net" \
  LC_ALL=C CCACHE_DISABLE=1 TMPDIR="$W/tmp" gbs -c "$W/gbs.conf" build -A armv7l -B "$W/GBS-ROOT" -D "$W/build.conf" --threads 1 --fallback-to-native > "$W/gbs.log" 2>&1 )
echo "GBS_EXIT $?  minutes $(( ($(date +%s)-T0)/60 ))"; lf=$(ls $W/GBS-ROOT/local/repos/lite/armv7l/logs/*/*/log.txt | head -1); echo "   log $(dirname $(dirname $lf) | xargs basename)"
echo "   compiler lines: clang $(grep -c -E '(^|/| )clang( |$)' $lf)  gcc-called-with-clang-flags $(grep -c 'gnueabi-gcc: error: unrecognized command-line option' $lf)"
python3 $ROOT/bin/s108c_diag.py $lf $W/src/mdp_core_mtk
echo "-- non-diagnostic errors"; sed -E 's/^\[ *[0-9.]+s\] ?//' $lf | grep -E 'Error [0-9]+|No such file|undefined reference|cannot find' | grep -v -E '\(ignored\)|mxlib/drv/[a-z_0-9]+: No such file' | awk '!s[$0]++' | head -15 | cut -c1-200 | sed 's/^/   /'
echo "S108C_DONE"
