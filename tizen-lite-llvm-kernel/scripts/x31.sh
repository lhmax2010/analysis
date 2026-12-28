#!/bin/bash
# x31 (read-only, no sudo): LLVM vs GCC ELF sections and module run-time size for X24UL O2 + LLVM kernel + MLGO. Output /tmp/x31.txt
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
B=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/bin; T0=$(date +%s)
no_proxy="${no_proxy:-}${no_proxy:+,}repos.vd.sec.samsung.net" NO_PROXY="${NO_PROXY:-}${NO_PROXY:+,}repos.vd.sec.samsung.net" python3 -u $B/x31.py 2>&1 | tee /tmp/x31.txt
echo "x31 minutes $(( ($(date +%s)-T0)/60 ))  lines $(wc -l < /tmp/x31.txt)" | tee -a /tmp/x31.txt
