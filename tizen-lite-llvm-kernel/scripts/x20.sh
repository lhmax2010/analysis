#!/bin/bash
# x20 (read-only, no sudo): A drm/logo: differing functions = layout only or real?  B LIC OID table + dispatch (for the type fix)
# C core-tv: how the gcc toolchain reaches the utopia kdrv kbuild call
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; B4=$(ls -1d $ROOT/gbs/s104-* | tail -1); W=$(ls -1d $ROOT/gbs/s108-* | tail -1); S=$W/src
R4=$B4/GBS-ROOT/local/repos/lite/armv7l/RPMS; R8=$W/GBS-ROOT/local/repos/lite/armv7l/RPMS; T=$(mktemp -d)
echo "== A"
for p in tztv-media-mtk-drm-tv tztv-media-mtk-logo-tv; do for s in 4 8; do eval d=\$R$s; r=$(ls $d/$p-[0-9]*.armv7l.rpm | head -1); mkdir -p $T/$s/$p; (cd $T/$s/$p && rpm2cpio $r | cpio -idmu --quiet 2>/dev/null); done
  k=$(cd $T/8/$p && find . -name '*.ko' | head -1); echo "-- $p"; python3 $ROOT/bin/x20_fn.py "$T/4/$p/$k" "$T/8/$p/$k"; done; rm -rf "${T:?}"
echo "== B LIC gl_wext_priv.c 125-485 and dispatch"; F=$S/wifi-drivers-LIC/mt7663/os/linux/gl_wext_priv.c
sed -n '125,485p' $F | cat -A | sed 's/\$$//' | awk '{printf "   %4d|%s\n", 124+NR, $0}'
for a in 2240 2390; do sed -n "$((a+40)),$((a+62))p" $F | awk -v s=$((a+40)) '{printf "   %4d|%s\n", s+NR-1, $0}'; done
echo "== C core-tv"; C=$S/mdp_core_mtk/X24UL
grep -n -E 'gcc|CROSS_COMPILER|TOOLCHAIN|\bCC\b|MAKE\)|make ' $C/Makefile | cut -c1-200 | sed 's/^/   X24UL\/Makefile: /' | head -25
grep -n -E 'gcc|CROSS|TOOLCHAIN|\bCC\b|MAKE\)' $C/utopia3k/Makefile | cut -c1-200 | sed 's/^/   utopia3k\/Makefile: /' | head -25
sed -n '60,80p' $C/utopia3k/projects/build/Makefile | sed 's/^/   build 60| /'
grep -n -E '^\s*(export\s+)?(CC|CROSS_COMPILE|KERNEL_MAKE_OPTION|ARCH)\b' $C/utopia3k/projects/build/Makefile | cut -c1-200 | sed 's/^/   build: /' | head -12
grep -rln -E 'CONFIG_TOOLCHAIN="?armv7l' $S/mdp_core_mtk 2>/dev/null | head -5 | sed "s|$S/||;s/^/   toolchain set in: /"
echo X20_DONE
