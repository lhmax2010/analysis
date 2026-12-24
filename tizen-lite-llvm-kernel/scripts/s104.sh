#!/bin/bash
# s104: local GBS of the 46 X24UL kernel-module packages + vd_kernel-interfaces + vd_memps, at the X24UL_O2_QB.txt CLs + our X24UL shelves
# (19 shelves: s103/s105b/s107), against our LLVM tztv-kernel(-devel) from the latest successful s102d (kernel shelve from s106b),
# on HQ base bbs tizen-10.1-base 20261223.5 + X24UL 1223.7 product + TIZEN_X24UL_build.conf@14565651.
# TEST ONLY (like D3 on KantSU2e): each spec gets -ferror-limit=0, -Wno-error=<group> and make -k so that EVERY remaining clang diagnostic
# is listed in one run. These flags are never part of a deliverable. No P4 writes. Output stays on the server (product source paths).
set -u
die() { echo "STOP: $*"; exit 1; }
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || die "not the LLVM Native Server"
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; C=DEV-Toolchain-Tizen_Lite; P="p4 -c $C"
T2='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027'; PA='//TIZEN/[MP_T101_2027_PARTIAL]/[X24UL_1G_UHD_2027_MP_Prj]/[INT]/PRODUCT_2027'
BCP='//SHARED/PLATFORM_LICENSE/REL_BUILD_CONFIG/TV/26_Tizen_Lite_Prj/DEV/Trunk_2027_MP/1GB_UHD/TIZEN_X24UL_build.conf@14565651'
PROD=http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/repos/product/armv7l/packages/
BASE=http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/repos/base/armv7l/packages/
KR=$(for d in $(ls -1d $ROOT/gbs/s102d-*/T/GBS-ROOT/local/repos/*/armv7l/RPMS 2>/dev/null | sort -r); do ls $d/tztv-kernel-devel-*.rpm >/dev/null 2>&1 && { echo $d; break; }; done)
[ -n "$KR" ] || die "no successful s102d kernel RPMs"
rpm -qpR $KR/tztv-kernel-devel-*.rpm 2>/dev/null | grep -qx clang || die "kernel devel RPM in $KR is not the LLVM one"
$P login -s >/dev/null 2>&1 || die "p4 ticket expired"
W=$ROOT/gbs/s104-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p "$W/src" "$W/tmp" "$W/diag" || die "work dir"
exec > >(tee "$W/report.txt") 2>&1
echo "W $W   kernel RPMs from $KR"
AV=$(df -Pk "$W" | awk 'NR==2{print $4}'); echo "free $((AV/1024/1024)) GB"; [ "$AV" -gt 62914560 ] || die "need > 60 GB free"
G="git -c core.hooksPath=/dev/null -c commit.gpgsign=false -c user.name=s104 -c user.email=s104@localhost"
PK=$W/pk.tsv; cat > $PK <<'PKEOF'
EngineeringMode-driver	T2/SECURITY/Security/EngineeringMode-driver	14488042	-
SZDrv	T2/VDLINUX/VDLinux_Module/SZDrv	14488042	-
SZDrv_core	T2/VDLINUX/VDLinux_Module/SZDrv_core	14488042	14600226
modules-bt	PA/SYSARCH/Sysarch/bt/modules-bt	14587772	14600228
dlog-tv	T2/SYSTEM/System-fw/dlog-tv	14488042	14600227
exfat	T2/VDLINUX/VDLinux_Module/exfat	14488042	-
feature-config-driver	T2/FEATURECONFIG/Feature-config/feature-config-driver	14488042	-
lwipc-modules	T2/SYSTEM/System-fw/lwipc-modules	14488042	-
performeter	T2/SYSTEM/Bootservice/performeter	14488042	-
pms_prd	T2/SYSTEM/AT-HUB/pms_prd	14488042	-
sim-module	T2/SECURITY/Security/sim-module	14577135	14600278
smart-deadlock-module	T2/VDLINUX/CSP/smart-deadlock-module	14488042	14600229
tee-test	T2/SECURITY/secureos/tee-test	14524101	-
trustzone-drivers	T2/SECURITY/secureos/trustzone-drivers	14488042	14600230
tztv-adnc	T2/SYSPLATFORM/Sysplatform/peri-drivers/tztv-adnc	14488042	14600231
tztv-audio-amp	PA/SYSPLATFORM/Sysplatform/peri-drivers/tztv-audio-amp	14582110	14600232
tztv-bootmode	T2/SYSPLATFORM/Sysplatform/peri-drivers/bm/common/drivers/tztv-bootmode	14488042	-
tztv-eeprom	T2/SYSPLATFORM/Sysplatform/peri-drivers/tztv-eeprom	14488042	-
tztv-ethernet-switch	T2/SYSPLATFORM/Sysplatform/peri-drivers/tztv-ethernet-switch	14488042	14600279
tztv-frc-tcon	PA/SYSPLATFORM/Sysplatform/peri-drivers/tztv-frc-tcon	14571799	14600233
tztv-hdmi-sw	PA/SYSPLATFORM/Sysplatform/peri-drivers/tztv-hdmi-sw	14567395	14600234
tztv-jackident	T2/SYSPLATFORM/Sysplatform/peri-drivers/tztv-jackident	14517737	14600235
tztv-kfactory	PA/SYSPLATFORM/Sysplatform/peri-drivers/tztv-kfactory	14579699	-
mdp_alsa_mtk	T2/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_alsa_mtk	14573863	-
mdp_cec_mtk	T2/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_cec_mtk	14488042	-
mdp_codec_mtk	T2/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_codec_mtk	14573863	-
mdp_core_mtk	T2/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_core_mtk	14573863	-
mdp_demod_mtk	T2/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_demod_mtk	14547329	-
mdp_drm_mtk	T2/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_drm_mtk	14568321	-
mdp_extin_mtk	T2/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_extin_mtk	14547329	-
mdp_gpu_mtk	T2/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_gpu_mtk	14532526	-
mdp_hdcp_mtk	T2/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_hdcp_mtk	14488042	-
ms_klog_mtk	T2/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/ms_klog_mtk	14573863	-
mdp_logo_mtk	T2/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_logo_mtk	14573863	-
mdp_mem_mtk	T2/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_mem_mtk	14488042	-
mdp_misc_mtk	T2/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_misc_mtk	14488042	-
mdp_pq_mtk	T2/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_pq_mtk	14552393	-
mdp_tsd_mtk	T2/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_tsd_mtk	14552393	-
tztv-micom	T2/SYSPLATFORM/Sysplatform/peri-drivers/tztv-micom	14573362	14600237
tztv-proidiom	T2/SYSPLATFORM/Sysplatform/peri-drivers/tztv-proidiom	14488042	-
tztv-system	PA/SYSPLATFORM/Sysplatform/peri-drivers/tztv-system	14566496	-
tztv-tuner	PA/SYSPLATFORM/Sysplatform/peri-drivers/tztv-tuner	14575229	14600239
wifi-driver-rtl8852du	T2/SYSARCH/Sysarch/wifi/wifi-driver-rtl8852du	14572148	14600240
wifi-drivers-LIC	T2/SYSARCH/Sysarch/wifi/wifi-drivers-LIC	14548549	-
wifi-drivers-MTK	T2/SYSARCH/Sysarch/wifi/wifi-drivers-MTK	14557059	14600293
wifi-drivers-RTK	T2/SYSARCH/Sysarch/wifi/wifi-drivers-RTK	14488042	14600243
vd_kernel-interfaces	T2/SYSPLATFORM/Sysplatform/peri-drivers/vd_kernel-interfaces	14516213	14600290
vd_memps	T2/VDLINUX/CSP/vd_memps	14488042	14600291
PKEOF
[ "$(wc -l < $PK)" = 48 ] || die "package list"
echo "== 1 sources at the X24UL CLs (p4 print) + our shelves"
printf '   %-24s %-9s %-9s %-34s %s\n' package CL shelve staged "shelve files"
exec 3< $PK
while IFS=$'\t' read -r -u 3 p d cl sh; do
  d=${d/#T2/$T2}; d=${d/#PA/$PA}; R=$W/src/$p
  s=$(P4CLIENT_D3=$C python3 "$ROOT/bin/st3.py" "$d" "@$cl" "$R") || { printf '   %-24s %-9s STAGE FAILED %s\n' "$p" "$cl" "$s"; continue; }
  n=0; if [ "$sh" != - ]; then
    for f in $($P describe -s -S $sh | sed -n 's/^\.\.\. \(\/\/[^#]*\)#.*/\1/p'); do r=${f#"$d/"}; [ "$r" != "$f" ] || die "$p: shelve $sh file outside $d"
      mkdir -p "$R/$(dirname "$r")"; $P print -q "$f@=$sh" > "$R/$r" || die "print $f@=$sh"; n=$((n+1)); done; fi
  printf '   %-24s %-9s %-9s %-34s %s\n' "$p" "$cl" "$sh" "$(echo $s | cut -c1-34)" "$n"
  ( cd "$R" && $G init -q && $G add -f -A . && $G commit -q -m "$p@$cl+$sh" ) || { echo "   git failed $p"; continue; }
done; exec 3<&-
echo "   staged: $(ls -d $W/src/*/.git 2>/dev/null | wc -l) / 48"
NOERR="strict-prototypes deprecated-non-prototype unused-but-set-variable unused-but-set-parameter unused-variable unused-function unused-const-variable unused-value unused-result unused-label unused-local-typedef format format-security format-extra-args format-zero-length format-truncation format-overflow header-guard sometimes-uninitialized uninitialized typedef-redefinition c23-extensions gnu-folding-constant self-assign implicit-fallthrough cast-function-type-strict cast-function-type parentheses-equality parentheses memsize-comparison bitwise-instead-of-logical frame-larger-than misleading-indentation logical-not-parentheses unknown-directives array-bounds array-bounds-pointer-arithmetic empty-body tautological-overlap-compare tautological-compare tautological-constant-out-of-range-compare tautological-pointer-compare single-bit-bitfield-constant-conversion constant-conversion invalid-source-encoding unknown-warning-option unknown-pragmas missing-prototypes enum-conversion pointer-sign pointer-bool-conversion int-to-pointer-cast pointer-to-int-cast void-pointer-to-int-cast void-pointer-to-enum-cast pointer-to-enum-cast address-of-packed-member compare-distinct-pointer-types incompatible-pointer-types-discards-qualifiers incompatible-pointer-types incompatible-function-pointer-types int-conversion implicit-function-declaration implicit-int return-type sizeof-array-argument sizeof-pointer-memaccess array-parameter shift-count-overflow shift-negative-value absolute-value string-plus-int non-literal-null-conversion null-pointer-arithmetic gnu-variable-sized-type-not-at-end flexible-array-extensions varargs dangling-else comment unsequenced excess-initializers initializer-overrides missing-braces int-in-bool-context fortify-source builtin-requires-header macro-redefined gnu-designator unused-command-line-argument deprecated-declarations knr-promoted-parameter"
KCF="-ferror-limit=0 $(for x in $NOERR; do printf ' -Wno-error=%s' $x; done)"
INJ='# s104 test only: every clang diagnostic is listed as a warning (the VD kernel forces -Werror; -Wno-error=<group> wins over it) and make keeps going\nexport KCFLAGS="${KCFLAGS:-} '"$KCF"'"\nexport MAKEFLAGS="${MAKEFLAGS:-} -k"'
for R in "$W"/src/*; do [ -d "$R/.git" ] || continue
  for sp in "$R"/packaging/*.spec; do [ -f "$sp" ] || continue; for sec in prep build install; do sed -i "0,/^%$sec\b.*/s//&\n$INJ/" "$sp"; done; done
  ( cd "$R" && $G add -f -A . && $G commit -q -m s104-test-flags )
done
echo "   test flags injected: $(grep -l 's104 test only' "$W"/src/*/packaging/*.spec | wc -l) specs"
echo "== 2 GBS armv7l (X24UL build.conf unchanged; module build roots get clang from tztv-kernel-devel Requires)"
$P print -q "$BCP" > $W/build.conf; [ -s $W/build.conf ] || die build.conf
L=$W/GBS-ROOT/local/repos/lite/armv7l/RPMS; mkdir -p "$L" "$W/krepo"
cp $KR/tztv-kernel*.rpm "$L/" && cp $KR/tztv-kernel*.rpm "$W/krepo/" || die "copy kernel RPMs"
createrepo_c -q "$W/GBS-ROOT/local/repos/lite/armv7l" && createrepo_c -q "$W/krepo" || die createrepo
printf '[general]\nprofile = profile.lite\n[profile.lite]\nrepos = repo.kernel, repo.product, repo.base\n[repo.kernel]\nurl = %s\n[repo.product]\nurl = %s\n[repo.base]\nurl = %s\n' "$W/krepo" "$PROD" "$BASE" > "$W/gbs.conf"
sudo -v || die "sudo needed by gbs"
( while true; do sudo -n -v 2>/dev/null; sleep 60; done ) & KA=$!; trap 'kill $KA 2>/dev/null' EXIT
T0=$(date +%s)
( cd "$W/src" && env -u CC -u CXX -u CFLAGS -u CXXFLAGS -u CPPFLAGS -u LDFLAGS -u MAKEFLAGS \
  no_proxy="${no_proxy:-}${no_proxy:+,}repos.vd.sec.samsung.net" NO_PROXY="${NO_PROXY:-}${NO_PROXY:+,}repos.vd.sec.samsung.net" \
  LC_ALL=C CCACHE_DISABLE=1 TMPDIR="$W/tmp" \
  gbs -c "$W/gbs.conf" build -A armv7l -B "$W/GBS-ROOT" -D "$W/build.conf" --threads 6 --fallback-to-native > "$W/gbs.log" 2>&1 )
echo "GBS_EXIT $?  minutes $(( ($(date +%s)-T0)/60 ))"
LG=$W/GBS-ROOT/local/repos/lite/armv7l/logs
echo "== 3 per package: result, clang-accel in build root, time"
for lf in "$LG"/*/*/log.txt; do [ -f "$lf" ] || continue
  printf '   %-46s %-7s accel:%-3s %6ss\n' "$(basename $(dirname $lf))" "$(basename $(dirname $(dirname $lf)))" "$(grep -qE 'clang-accel-x86_64-armv7l' $lf && echo yes || echo NO)" "$(tail -1 $lf | grep -oE '^\[ *[0-9]+' | tr -dc 0-9)"; done
echo "   logs: success $(ls $LG/success 2>/dev/null | wc -l)  fail $(ls $LG/fail 2>/dev/null | wc -l)   (48 sources)"
echo "== 4 .ko: compiler (.comment), unwind tables, vermagic vs our kernel"
KV=$W/tmp/kv; mkdir -p $KV; for r in $KR/tztv-kernel-perf-*.rpm $KR/tztv-kernel-debug-*.rpm $KR/tztv-kernel-release-*.rpm $KR/tztv-kernel-[0-9]*.rpm; do [ -f "$r" ] && (cd $KV && rpm2cpio $r | cpio -idmu --quiet 2>/dev/null); done
find $KV -name '*.ko' | xargs -r -n1 modinfo -F vermagic 2>/dev/null | sort -u > $W/tmp/kvm.txt; sed 's/^/   kernel vermagic: [/;s/$/]/' $W/tmp/kvm.txt
for r in "$L"/*.armv7l.rpm; do b=$(basename $r); case $b in tztv-kernel*|*-debuginfo-*|*-debugsource-*) continue;; esac
  X=$W/tmp/x/$b; mkdir -p $X; (cd $X && rpm2cpio $r | cpio -idmu --quiet 2>/dev/null); n=0; ok=0; cl=0; ex=0; bad=""
  while read k; do n=$((n+1)); v=$(modinfo -F vermagic "$k" 2>/dev/null); grep -qxF -- "$v" $W/tmp/kvm.txt && ok=$((ok+1)) || bad="$bad [$(basename $k): $v]"
    readelf -p .comment "$k" 2>/dev/null | grep -q 'clang version' && cl=$((cl+1)); readelf -S "$k" 2>/dev/null | grep -q 'ARM.exidx' && ex=$((ex+1)); done < <(find $X -name '*.ko')
  [ $n -gt 0 ] && printf '   %-50s ko %3d  clang %3d  exidx %3d  vermagic-ok %3d %s\n' "$b" $n $cl $ex $ok "$(echo "$bad" | cut -c1-100)"; done
echo "== 5 clang diagnostics per package (unique by file:line:col)"
for lf in "$LG"/*/*/log.txt; do [ -f "$lf" ] || continue; n=$(basename "$(dirname "$lf")")
  sed -E 's/^\[ *[0-9.]+s\] *//' "$lf" | grep -E '^[^ ]+:[0-9]+:[0-9]+: (warning|error): ' \
   | sed -E 's|/home/abuild/rpmbuild/BUILD/[^/]+/||; s|^(\./)+||; s|/\./|/|g' | awk '!s[$0]++' > "$W/diag/$n.txt"
  printf '   %-46s %-7s %4d  %s\n' "$n" "$(basename "$(dirname "$(dirname "$lf")")")" "$(wc -l < "$W/diag/$n.txt")" \
   "$(grep -oE '\[-W[a-z0-9=,-]+' "$W/diag/$n.txt" | sed 's/\[//' | sort | uniq -c | sort -rn | awk '{printf "%s %s; ",$1,$2}' | cut -c1-170)"
done
echo "== 6 failed packages: non-diagnostic error lines"
for lf in "$LG"/fail/*/log.txt; do [ -f "$lf" ] || continue; n=$(basename "$(dirname "$lf")")
  echo "-- $n"; sed -E 's/^\[ *[0-9.]+s\] *//' "$lf" | grep -E 'error|Error [0-9]|No such file|command not found|nothing provides|unresolvable' | grep -vE ': (warning|error): ' | awk '!s[$0]++' | tail -8 | cut -c1-200 | sed 's/^/   /'; done
echo "== 7 diagnostics that are errors without the test flags (-Werror groups), first 40 per package"
for f in "$W"/diag/*.txt; do [ -s "$f" ] || continue; echo "-- $(basename "$f" .txt)  ($(wc -l < $f))"; head -40 "$f" | cut -c1-220 | sed 's/^/   /'; done
echo "S104_DONE  report: $W/report.txt"
