#!/bin/bash
# s108d: mdp_core_mtk (core-tv) with the utopia clang fixes, normal build (no -Wno-error; only make -k so every remaining error is listed),
# then: gate (package built) -> s109d.py makes the TEST-ONLY shelve and prints the y7 command for the GCC server.
set -u
die() { echo "STOP: $*"; exit 1; }
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || die "not the LLVM Native Server"
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; B4=$(ls -1d $ROOT/gbs/s104-* | tail -1); W8B=$(ls -1d $ROOT/gbs/s108b-* | tail -1)
PROD=http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/repos/product/armv7l/packages/
BASE=http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/repos/base/armv7l/packages/
W=$ROOT/gbs/s108d-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p "$W/src" "$W/tmp" || die "work dir"
exec > >(tee "$W/report.txt") 2>&1
echo "W $W   tree from $W8B"; AV=$(df -Pk "$W" | awk 'NR==2{print $4}'); echo "free $((AV/1024/1024)) GB"; [ "$AV" -gt 20971520 ] || die "need > 20 GB free"
p4 -c DEV-Toolchain-Tizen_Lite login -s >/dev/null 2>&1 || die "p4 ticket expired: p4 -c DEV-Toolchain-Tizen_Lite login"
G="git -c core.hooksPath=/dev/null -c commit.gpgsign=false -c user.name=s108d -c user.email=s108d@localhost"
$G clone -q $W8B/src/mdp_core_mtk $W/src/mdp_core_mtk || die clone
[ "$(cd $W/src/mdp_core_mtk && git log -1 --format=%s)" = "s108b fixes" ] || die "s108b tree of mdp_core_mtk is not at 's108b fixes'"
echo "== 1 fixes"; python3 $ROOT/bin/s108d_patch.py $W/src/mdp_core_mtk || die "patch"
(cd $W/src/mdp_core_mtk && $G add -A . && $G commit -q -m "s108d fixes" && echo "   $(git diff --shortstat HEAD~1 | sed 's/^ //')")
for sp in $W/src/mdp_core_mtk/packaging/*.spec; do for sec in build install; do sed -i "0,/^%$sec\b.*/s//&\n# s108d test only: list every error in one run\nexport MAKEFLAGS=\"\${MAKEFLAGS:-} -k\"/" "$sp"; done; done
(cd $W/src/mdp_core_mtk && $G add -A . && $G commit -q -m s108d-make-k)
echo "== 2 GBS (no -Wno-error)"
cp $B4/build.conf $W/build.conf; L=$W/GBS-ROOT/local/repos/lite/armv7l/RPMS; mkdir -p "$L" "$W/krepo"
cp $B4/krepo/tztv-kernel*.rpm "$L/" && cp $B4/krepo/tztv-kernel*.rpm "$W/krepo/" && createrepo_c -q "$W/GBS-ROOT/local/repos/lite/armv7l" && createrepo_c -q "$W/krepo" || die "kernel repo"
printf '[general]\nprofile = profile.lite\n[profile.lite]\nrepos = repo.kernel, repo.product, repo.base\n[repo.kernel]\nurl = %s\n[repo.product]\nurl = %s\n[repo.base]\nurl = %s\n' "$W/krepo" "$PROD" "$BASE" > "$W/gbs.conf"
sudo -v || die sudo; ( while true; do sudo -n -v 2>/dev/null; sleep 60; done ) & KA=$!; trap 'kill $KA 2>/dev/null' EXIT
T0=$(date +%s)
( cd "$W/src" && env -u CC -u CXX -u CFLAGS -u CXXFLAGS -u CPPFLAGS -u LDFLAGS -u MAKEFLAGS -u KCFLAGS \
  no_proxy="${no_proxy:-}${no_proxy:+,}repos.vd.sec.samsung.net" NO_PROXY="${NO_PROXY:-}${NO_PROXY:+,}repos.vd.sec.samsung.net" \
  LC_ALL=C CCACHE_DISABLE=1 TMPDIR="$W/tmp" gbs -c "$W/gbs.conf" build -A armv7l -B "$W/GBS-ROOT" -D "$W/build.conf" --threads 1 --fallback-to-native > "$W/gbs.log" 2>&1 )
echo "GBS_EXIT $?  minutes $(( ($(date +%s)-T0)/60 ))"; LG=$W/GBS-ROOT/local/repos/lite/armv7l/logs
(cd $W/src/mdp_core_mtk && $G reset -q --hard HEAD~1 && echo "   tree back at: $(git log -1 --format=%s)")
NS=$(ls $LG/success 2>/dev/null | wc -l); echo "   success $NS  fail $(ls $LG/fail 2>/dev/null | wc -l)"
lf=$(ls $LG/*/*/log.txt | head -1); python3 $ROOT/bin/s108c_diag.py $lf $W/src/mdp_core_mtk | head -150
echo "-- non-diagnostic errors"; sed -E 's/^\[ *[0-9.]+s\] ?//' $lf | grep -E 'Error [0-9]+|undefined reference|ERROR:.*undefined|cannot find' | grep -v -E '\(ignored\)|mxlib/drv/[a-z_0-9]+: No such file|api_rule.mk:[0-9]+: clean|Makefile:[0-9]+: clean' | awk '!s[$0]++' | head -15 | cut -c1-200 | sed 's/^/   /'
for r in $L/tztv-media-mtk-core-tv-[0-9]*.armv7l.rpm; do [ -f "$r" ] && echo "   rpm $(basename $r): $(rpm -qlp $r | grep -c '\.ko$') .ko"; done
echo "== 3 gcc -Q: pre_init without its trailing -Wall, kernel's real sequence"
echo "   other -Wall in kdriver Kbuild/Makefiles (info, unchanged):"; grep -rn --include=Kbuild --include=Makefile -E '(^|\s)-Wall(\s|$)' $W/src/mdp_core_mtk/X24UL/kdriver | grep -v '/pre_init/' | cut -c$((${#W}+19))- | head -20 | sed 's/^/     /'
K=$(mktemp -d); (cd $K && rpm2cpio $(ls $W/krepo/tztv-kernel-devel-*.rpm | head -1) | cpio -idmu --quiet 2>/dev/null); KK=$K/usr/include/kernel_header/perf
NO=$( (grep -ohE 'cc-disable-warning, *[a-z0-9=-]+' $KK/Makefile $KK/scripts/Makefile.extrawarn | sed -E 's/.*, *//; s/^/-Wno-/'; grep -hE '^\s*KBUILD_CFLAGS\s*\+?=' $KK/Makefile $KK/scripts/Makefile.extrawarn | grep -oE '(^|\s)-Wno-[a-z0-9=-]+' ) | sort -u | tr '\n' ' '); rm -rf "${K:?}"
R=""; for r in $W/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.*; do sudo test -x $r/usr/bin/gcc && { R=$r; break; }; done
RE="-Wformat-extra-args -Wformat-zero-length -Wnonnull"   # GCC set: the kernel cc-option drops the clang-only -Wformat-invalid-specifier; MOD="-Wformat=2 -Wstrict-aliasing=2 -Wno-format-nonliteral"; QOK=0
if [ -n "$R" ]; then sudo chroot $R /usr/bin/gcc -Q --help=warnings -Wall $NO $RE $MOD 2>$W/tmp/q1.err > $W/tmp/q1; echo "   rc $? stderr: $(head -c 300 $W/tmp/q1.err)"; sudo chroot $R /usr/bin/gcc -Q --help=warnings -Wall $NO $RE -Wall $MOD 2>/dev/null > $W/tmp/q2
  [ -s $W/tmp/q1 ] && cmp -s $W/tmp/q1 $W/tmp/q2 && QOK=1; echo "   kernel seq ($(echo $NO | wc -w) -Wno-*) + pre_init flags, without vs with -Wall: $([ $QOK = 1 ] && echo IDENTICAL || echo DIFFERENT) ($(wc -l < $W/tmp/q1) lines)"; diff $W/tmp/q1 $W/tmp/q2 | head -6 | sed 's/^/   /'; else echo "   no build root with gcc"; fi
echo "== 4 gate"
[ $QOK = 1 ] || echo "   gcc -Q not identical (info; the GCC proof is s111: pristine vs ours built with the product GCC kernel)"
if [ "$NS" = 1 ]; then touch $W/GATE_OK; echo "   GATE_OK (clang build): next s111 (GCC), then s109d"; else echo "   GATE FAILED: no shelve"; fi
echo "S108D_DONE"
