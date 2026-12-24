#!/bin/bash
# x19 (read-only): inputs for s108b. A drm/logo: which functions changed vs s104  B LIC OID table + handler uses
# C core-tv: where the utopia kdrv toolchain/CC is set  D -Wno-nonnull origin in the kernel flags  E logo/demura rgb_tmp
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; B4=$(ls -1d $ROOT/gbs/s104-* | tail -1); W=$(ls -1d $ROOT/gbs/s108-* | tail -1); S=$W/src
R4=$B4/GBS-ROOT/local/repos/lite/armv7l/RPMS; R8=$W/GBS-ROOT/local/repos/lite/armv7l/RPMS; T=$(mktemp -d)
echo "== A function-level diff (debug flavour)"
for p in tztv-media-mtk-drm-tv tztv-media-mtk-logo-tv; do for s in 4 8; do eval d=\$R$s; r=$(ls $d/$p-[0-9]*.armv7l.rpm | head -1); mkdir -p $T/$s/$p; (cd $T/$s/$p && rpm2cpio $r | cpio -idmu --quiet 2>/dev/null); done
  k=$(cd $T/8/$p && find . -name '*.ko' | head -1); echo "-- $p $k"; python3 $ROOT/bin/x19_fn.py "$T/4/$p/$k" "$T/8/$p/$k"; done; rm -rf "${T:?}"
echo "== B LIC"; L=$S/wifi-drivers-LIC/mt7663
sed -n '455,495p' $L/os/linux/include/gl_wext_priv.h | sed 's/^/   h| /'
grep -rn -E 'pfOidQueryHandler|pfOidSetHandler|PFN_OID_HANDLER_FUNC_REQ|struct WLAN_REQ_ENTRY' $L --include=*.[ch] | grep -v -E 'gl_wext_priv\.c:[0-9]+:\s*\(PFN_OID_HANDLER_FUNC_REQ\)' | sed "s|$L/||" | cut -c1-170 | sed 's/^/   u| /'
awk 'NR>=100 && NR<=480 && /ENUM_OID_|PFN_OID_HANDLER_FUNC_REQ|struct WLAN_REQ_ENTRY|^};|NULL *}|NULL *$/ {printf "   t|%5d %s\n", NR, substr($0,1,120)}' $L/os/linux/gl_wext_priv.c | head -120
for a in 2240 2390; do sed -n "$a,$((a+62))p" $L/os/linux/gl_wext_priv.c | grep -n -E 'pfOid|ENUM_OID|eOidMethod|wlanSet|wlanQuery|if \(|else' | cut -c1-150 | sed "s/^/   d$a| /"; done
echo "== C core-tv"; C=$S/mdp_core_mtk/X24UL/utopia3k
grep -rn -E '^\s*(export\s+)?KERNEL_MAKE_OPTION\s*[:+?]?=' $C --include=Makefile* --include=*.mk | cut -c1-220 | sed "s|$C/||;s/^/   /" | head -10
sed -n '1385,1405p' $C/projects/build/Makefile | sed 's/^/   b1391| /'
grep -rn -E 'CONFIG_TOOLCHAIN(_VER)?=' $C --include=.config --include=*defconfig* 2>/dev/null | cut -c1-160 | sed "s|$C/||;s/^/   /" | head -6
grep -n -E 'ARCH|CROSS|CC|LLVM' $S/mdp_core_mtk/X24UL/Makefile | head -12 | cut -c1-200 | sed 's/^/   X24UL\/Makefile: /'
echo "== D -Wno-nonnull in the kernel flags"; K=$(mktemp -d); (cd $K && rpm2cpio $(ls $W/krepo/tztv-kernel-devel-*.rpm | head -1) | cpio -idmu --quiet 2>/dev/null)
grep -n -B6 -E 'nonnull' $K/usr/include/kernel_header/perf/scripts/Makefile.extrawarn $K/usr/include/kernel_header/perf/Makefile | sed "s|$K/usr/include/kernel_header/perf/||" | cut -c1-160 | sed 's/^/   /'; rm -rf "${K:?}"
echo "== E logo"; grep -n -E '\brgb_tmp\b' $S/mdp_logo_mtk/X24UL/modules/xc/utopia3k/hal/MT5873/demura/mhal_demura.c | head -4 | sed 's/^/   /'
echo X19_DONE
