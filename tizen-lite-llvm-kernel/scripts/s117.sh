#!/bin/bash
# s117 (one paste, ~1.5-2 h): c2 cleanup -> s114 -Os LLVM kernel -> s115 all 48 module packages against it -> s116 TEST-ONLY kernel
# shelve + GCC-server command for X24UL_Os_LLVMKOs_bbs1223_QB.txt. Each step stops the chain on failure.
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
B=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/bin; G=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/gbs
p4 -c DEV-Toolchain-Tizen_Lite login -s >/dev/null 2>&1 || { echo "STOP: p4 ticket expired: p4 -c DEV-Toolchain-Tizen_Lite login"; exit 1; }
sudo -v || exit 1; ( while true; do sudo -n -v 2>/dev/null; sleep 60; done ) & KA=$!; trap 'kill $KA 2>/dev/null' EXIT
echo "== c2  $(date)"; bash $B/c2.sh > /tmp/c2.out 2>&1; grep -E 'free (before|after)' /tmp/c2.out
echo "== s114 -Os kernel  $(date)"; bash $B/s114.sh > /tmp/s114.out 2>&1; grep -E '^(== |   GBS_EXIT|   (debug|perf|release|kernel_header)|      |   kernel image|   tztv-kernel-perf|   modules in|   KOS_OK|   compile|   which|   [a-z0-9/_.-]+: CONFIG|STOP|S114)' /tmp/s114.out | cut -c1-220
K=$(ls -1d $G/s114-* | tail -1); [ -f $K/KOS_OK ] || { tail -n 40 /tmp/s114.out; echo "S117_STOP at s114"; exit 1; }
echo "== s115 modules  $(date)"; bash $B/s115.sh > /tmp/s115.out 2>&1; sed -n '/^== 2 GBS/,$p' /tmp/s115.out | head -120
M=$(ls -1d $G/s115-* | tail -1); [ -f $M/MODS_OK ] || { echo "S117_STOP at s115"; exit 1; }
echo "== s116 shelve  $(date)"; python3 $B/s116.py 2>&1 | tee /tmp/s116.out
echo "S117_DONE  $(date)"
