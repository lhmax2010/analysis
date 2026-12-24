#!/bin/bash
# y1 (read-only, GCC server): structure of X24UL_O2_QB.txt and of our KantSU2e LLVM manifest (4), to generate the X24UL LLVM-kernel manifests;
# plus the lines (3) has beyond (1) = our KantSU2e kernel/module shelves to port to X24UL paths
set -u
[ "$(hostname)" = riscv-Alienware-Aurora-R16 ] || { echo "STOP: not the GCC Native Server"; exit 1; }
D=/home1/chengkai/vd_tree/qb_manifest
for f in X24UL_O2_QB.txt KantSU2e_Os_LLVMKernelRec_A_Full_QB.txt; do F=$D/$f; echo "==== $f  lines $(wc -l < $F)  md5 $(md5sum < $F | cut -c1-12)"
  echo "-- non-depot lines (section headers, URLs, ks, conf, shelves):"; grep -n -v -E '^//' $F | cut -c1-200 | head -70
  echo "-- depot lines with vdlinux / llvm / qemu-accel / '@=' / shelve-like:"; grep -n -E 'vdlinux|/llvm|qemu-accel|@=' $F | cut -c1-220 | head -20
  echo "-- depot line count: $(grep -c '^//' $F)"; done
echo "==== lines of (3) KantSU2e_Os_LLVMKernel_A_Full_QB.txt that are not in (1) KantSU2e_Os_GCCKernel_B_Full_QB.txt (vdlinux + module shelves + extras)"
diff <(grep -v '^ *$' $D/KantSU2e_Os_GCCKernel_B_Full_QB.txt | sort -u) <(grep -v '^ *$' $D/KantSU2e_Os_LLVMKernel_A_Full_QB.txt | sort -u) | grep '^>' | cut -c1-230
echo Y1_DONE
