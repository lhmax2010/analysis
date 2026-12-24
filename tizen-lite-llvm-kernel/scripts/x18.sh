#!/bin/bash
# x18 (read-only): the last open points before s108 (fix shelves + normal build + .ko code comparison). Output stays on the server.
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; W=$(ls -1d $ROOT/gbs/s104-* | tail -1); S=$W/src; P="p4 -c DEV-Toolchain-Tizen_Lite"
n() { sed -n "$2,$3p" "$1" | cat -A | sed 's/\$$//' | cut -c1-170 | awk -v s=$2 '{printf "   %6d| %s\n", s+NR-1, $0}'; }
echo "== 1 drm crtc: function around 956, IGNORE_REGISTERED_FUNC_CHECK, registration"; M=$S/mdp_drm_mtk/X24UL
a=$(awk 'NR<956 && /^[a-zA-Z].*\(/ {l=NR} END{print l}' $M/mdp_drm_crtc.c); echo "   function starts at $a"; n $M/mdp_drm_crtc.c $a 955 | sed 's/\^I/  /g' | head -70
grep -rn 'IGNORE_REGISTERED_FUNC_CHECK' $S/mdp_drm_mtk/X24UL | grep -v 'mdp_drm_crtc.c:955' | cut -c1-200 | sed "s|$S/||;s/^/   /"
grep -n -A12 -E '^[a-z].*mdp_drm_crtc_reg_func_to_set_prop *\(' $M/mdp_drm_crtc.c | head -16 | cut -c1-160 | sed 's/^/   r| /'
grep -n -B3 -A3 'mdp_drm_crtc_reg_func_to_set_prop(MDP_CRTC_PROP_DP_ORDER' $M/mdp_drm_plane.c | cut -c1-160 | sed 's/^/   p| /'
MP='//TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PRODUCT/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_drm_mtk/X24UL/mdp_drm_crtc.c'
c=$($P annotate -c -q "$MP" 2>/dev/null | grep -m1 'type != MDP_CRTC_PROP_DP_ORDER' | cut -d: -f1); echo "   MAIN annotate: line added in CL ${c:-?}"
[ -n "$c" ] && $P describe -s $c 2>/dev/null | sed -n '1,8p' | cut -c1-200 | sed 's/^/   | /'
echo "== 2 demod: preprocessor structure of drvDMD_ATSC.c (lines 115-170 and 1085-1165) + 135-145"; A=$S/mdp_demod_mtk/X24UL/drvDMD_ATSC.c
awk '(NR>=115&&NR<=170)||(NR>=1085&&NR<=1165) { if ($0 ~ /^[ \t]*#[ \t]*(if|ifdef|ifndef|elif|else|endif)/) printf "   %6d| %s\n", NR, substr($0,1,150) }' $A
n $A 135 145; n $A 1130 1160
for f in drvDMD_DTMB.c drvDMD_ISDBT.c; do echo "   -- $f #-lines with CLANG/MSTAR"; grep -n -E '^[[:space:]]*#.*(CC_IS_CLANG|MSTAR_CHIP)' $S/mdp_demod_mtk/X24UL/$f | cut -c1-150 | sed 's/^/   /'; done
grep -n -E '^[[:space:]]*#.*(CC_IS_CLANG|MSTAR_CHIP)' $A | cut -c1-150 | sed 's/^/   ATSC: /'
echo "== 3 logo"; L=$S/mdp_logo_mtk/X24UL; n $L/mdp_logo_panel.c 14086 14100
grep -rn -E 'm_dwPanel(Max|Min)?DCLK|m_ucPanelHSyncBackPorch' $L --include=*.c | grep -v -E '^\S+:[0-9]+:\s*\(?[0-9]+\)?,\s*//' | cut -c1-170 | sed "s|$S/||;s/^/   use: /" | head -12
grep -rn -E 'Wno|-w\b|Werror|ccflags|EXTRA_CFLAGS' $L/Kbuild $L/Makefile 2>/dev/null | head -10 | cut -c1-200 | sed "s|$S/||;s/^/   flags: /"
echo "== 4 drm small ones"; n $M/mdp_drm_gem.c 3786 3794; grep -rn '_MDP_DRM_FB_H' $S/mdp_drm_mtk/X24UL | cut -c1-150 | sed "s|$S/||;s/^/   /"
awk 'NR<1149 && /^[a-zA-Z].*\(/ {l=NR} END{print "   gem flush function starts at " l}' $M/mdp_drm_gem.c
echo "== 5 core-tv: who sets CC for utopia kdrv"; C=$S/mdp_core_mtk/X24UL
grep -n -E '(^|[^A-Z_])(CC|CROSS_COMPILE|LLVM|HOSTCC)[[:space:]]*[:?]?=|CC=|LLVM=|gcc' $C/Makefile | head -12 | cut -c1-200 | sed 's/^/   X24UL\/Makefile: /'
B=$C/utopia3k/projects/build/Makefile; grep -n -E '(^|[^A-Z_])(CC|CROSS_COMPILE|LLVM)[[:space:]]*[:?]?=|CC=|LLVM=|-gcc' $B | head -12 | cut -c1-200 | sed 's/^/   build\/Makefile: /'
sed -n '2296,2308p' $B | cut -c1-200 | sed 's/^/   build\/Makefile| /'
grep -n -E 'make|CC=|LLVM|CROSS' $S/mdp_core_mtk/packaging/*.spec | head -10 | cut -c1-200 | sed 's/^/   spec: /'
echo "== 6 vd_memps"; V=$S/vd_memps; find $V \( -name '*.tar*' -o -name '*.tgz' -o -name '*.zip' -o -name 'bpftrace*' -o -name '*32_bit*' \) | sed "s|$S/||" | head -10 | sed 's/^/   /'
grep -n -iE 'bpftrace|tar |%files' $V/packaging/memps.spec | head -14 | cut -c1-180 | sed 's/^/   spec: /'
NP="--noproxy *"
for u in http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/repos/base/armv7l/packages http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/repos/product/armv7l/packages; do
  pm=$(curl -s $NP $u/repodata/repomd.xml | grep -oE 'href="[^"]*primary.xml[^"]*"' | head -1 | sed 's/href="//;s/"$//'); [ -n "$pm" ] || { echo "   no repodata at $u/repodata"; continue; }
  curl -s $NP $u/$pm | { case $pm in *.gz) gunzip;; *.zst) zstd -dc;; *) cat;; esac; } > /tmp/x18p.xml
  echo "   $(echo $u | grep -oE '(base|product)/'): bpftool names: $(grep -oE '<name>[^<]*bpf[^<]*</name>' /tmp/x18p.xml | sort -u | sed 's/<[^>]*>//g' | tr '\n' ' ') | libLLVM.so.19 provides: $(grep -c 'name="libLLVM.so.19' /tmp/x18p.xml) | libLLVM provides: $(grep -oE 'name="libLLVM[^"]*"' /tmp/x18p.xml | sort -u | head -3 | tr '\n' ' ')"
  h=$(awk '/<name>vd_memps<\/name>/{f=1} f&&/<location href=/{print; exit}' /tmp/x18p.xml | grep -oE 'href="[^"]+"' | sed 's/href="//;s/"$//')
  [ -n "$h" ] && { echo "   vd_memps rpm: $h"; rpm -qlp "$u/$h" 2>/dev/null | grep -E 'irq_storm|bpftool|bpftrace|libLLVM' | head -6 | sed 's/^/      /'; }; done; rm -f /tmp/x18p.xml
echo "== 7 LIC"; LI=$S/wifi-drivers-LIC/mt7663
grep -rn -E 'PFN_OID_HANDLER_FUNC_REQ' $LI --include=*.[ch] | grep -v -E '\(PFN_OID_HANDLER_FUNC_REQ\) *[a-zA-Z_]+,?$' | cut -c1-190 | sed "s|$LI/||;s/^/   /" | head -12
grep -rn -E -A3 'typedef .*PFN_OID_HANDLER_FUNC_REQ|PFN_OID_HANDLER_FUNC_REQ\)\s*\(' $LI --include=*.h | head -8 | cut -c1-190 | sed "s|$LI/||;s/^/   t| /"
grep -n -E 'pfOidQueryHandler|pfOidSetHandler|PFN_OID_HANDLER_FUNC\)' $LI/os/linux/gl_wext_priv.c | head -12 | cut -c1-190 | sed 's/^/   use: /'
K=$(mktemp -d); (cd $K && rpm2cpio $(ls $W/krepo/tztv-kernel-devel-*.rpm | head -1) | cpio -idmu --quiet 2>/dev/null); KK=$K/usr/include/kernel_header/perf
echo "   kernel -Wall: $(grep -n -E 'KBUILD_CFLAGS.*-Wall\b|^KBUILD_CFLAGS *:?= .*-Wall' $KK/Makefile $KK/scripts/Makefile.extrawarn | sed "s|$KK/||" | head -3 | tr '\n' ' ')"
grep -n -B2 -A2 'cc-disable-warning, unused-but-set-variable' $KK/scripts/Makefile.extrawarn | sed 's/^/   ew| /'
grep -n -E 'cast-function-type' $KK/scripts/Makefile.extrawarn $KK/Makefile | sed "s|$KK/||;s/^/   cft: /"; rm -rf "${K:?}"
echo X18_DONE
