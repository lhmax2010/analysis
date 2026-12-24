#!/bin/bash
# x15 (read-only; sudo only to read build logs): inputs for the fixes after s104. Output stays on the server (product source).
#  A failed packages: the first real error lines + 25 lines of context (core-tv, demod, misc, vd_memps)
#  B demod: source around the 3 "expected ')'" errors and the macro behind -Wcompound-token-split-by-macro (demod_common.c:162)
#  C ethernet-switch: lines around the 3 remaining -Wmisleading-indentation warnings (137, 382, 478) in the shelved source
#  D vd_memps: how irq_storm calls bpftool now (CMakeLists), and the libLLVM that the bundled bpftool needs vs what the tree ships
#  E compiler evidence for module builds: CC/LLVM settings in the kernel-devel Makefile, one module log's make command line
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; W=$(ls -1d $ROOT/gbs/s104-* | tail -1); LG=$W/GBS-ROOT/local/repos/lite/armv7l/logs; S=$W/src
echo "W $W"; strip() { sed -E 's/^\[ *[0-9.]+s\] ?//'; }
echo "== A failed packages"
for p in tztv-media-mtk-core-tv tztv-media-mtk-demod-tv tztv-media-mtk-misc-tv vd_memps; do lf=$(ls $LG/fail/$p-*/log.txt 2>/dev/null | head -1); [ -f "$lf" ] || continue
  echo "-- $p"; n=$(strip < "$lf" | grep -n -m1 -E 'error:|Error [0-9]|undefined reference|cannot find|No such file|not found' | cut -d: -f1)
  [ -n "$n" ] && strip < "$lf" | sed -n "$((n>8?n-8:1)),$((n+25))p" | cut -c1-220 | sed 's/^/   | /'; done
echo "== B demod sources"; D=$S/mdp_demod_mtk
for f in X24UL/drvDMD_ATSC.c:134 X24UL/X22/demod_common.c:162; do p=${f%%:*}; l=${f##*:}; echo "-- $p around $l"; sed -n "$((l-4)),$((l+3))p" $D/$p 2>/dev/null | cut -c1-200 | sed 's/^/   | /'; done
m=$(sed -n '162p' $D/X24UL/X22/demod_common.c | grep -oE '[A-Z_][A-Z0-9_]{3,}' | head -3 | tr '\n' ' '); echo "-- macros used on demod_common.c:162: $m"
for x in $m; do grep -rn -E "#[[:space:]]*define[[:space:]]+$x\b" $D 2>/dev/null | head -3 | cut -c1-220 | sed 's/^/   /'; done
sed -n '134p' $D/X24UL/drvDMD_ATSC.c | cut -c100-160 | sed 's/^/   col100-160: /'
echo "== C ethernet-switch misleading indentation"; E=$S/tztv-ethernet-switch/drivers/rtl8304mb/SDK/rtl8309n_asicdrv.c
for l in 137 382 478; do echo "-- line $l"; sed -n "$((l-5)),$((l+1))p" $E | cat -A | cut -c1-150 | sed 's/^/   | /'; done
echo "== D vd_memps"; V=$S/vd_memps
grep -n -i -E 'bpftool|LD_LIBRARY_PATH|skel' $V/bpftools/irq_storm/CMakeLists.txt | head -12 | cut -c1-220 | sed 's/^/   /'
b=$(find $V -path '*packaging*' -name bpftool | head -1); echo "   bpftool: ${b#$S/} NEEDED: $(readelf -d $b 2>/dev/null | grep -oE 'NEEDED.*\[[^]]+\]' | sed 's/.*\[//;s/\]//' | tr '\n' ' ')"
echo "   libLLVM shipped in tree: $(find $V -name 'libLLVM*' | sed "s|$S/||" | tr '\n' ' ')"
lf=$(ls $LG/fail/vd_memps-*/log.txt | head -1); strip < $lf | grep -n -E 'bpftool|error while loading|cannot open shared|irq_storm' | head -8 | cut -c1-220 | sed 's/^/   /'
echo "== E module compiler evidence"
K=$(ls -1d $W/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.* 2>/dev/null | head -1); echo "   build roots kept: $(ls -1d $W/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.* 2>/dev/null | wc -l)"
x=$(mktemp -d); (cd $x && rpm2cpio $(ls $W/krepo/tztv-kernel-devel-*.rpm | head -1) | cpio -idmu --quiet 2>/dev/null)
grep -n -E '^(export +)?(LLVM|LLVM_IAS|CC|LD)[[:space:]]*[:?]?=' $(find $x -path '*kernel_header/perf/Makefile' | head -1) 2>/dev/null | head -6 | sed 's/^/   kernel-devel perf Makefile: /'
grep -rn -E 'LLVM *[:?]?= *1|CONFIG_CC_IS_CLANG=y' $(find $x -path '*kernel_header/perf/*' \( -name Makefile -o -name '.config' -o -name 'auto.conf' \) | head -3) 2>/dev/null | head -4 | cut -c1-160 | sed 's/^/   /'
rm -rf "${x:?}"
lf=$(ls $LG/success/tztv-micom-*/log.txt | head -1); strip < $lf | grep -m3 -E 'make .*-C /usr/include/kernel_header|CC \[M\]' | cut -c1-220 | sed 's/^/   micom: /'
echo X15_DONE
