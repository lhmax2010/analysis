#!/bin/bash
# y5 (read-only, GCC server): (a) shelve lines of KantSU2e recommended (4) not in like-for-like (3) and vice versa;
# (b) X24UL_O2_QB.txt lines of the packages whose KantSU2e LLVM fixes are not module (.ko) packages: vd_kernel-interfaces, vd_memps,
#     coreclr diagnostics, acm-modules, wifi-drivers-MTK, tztv-tuner
set -u
[ "$(hostname)" = riscv-Alienware-Aurora-R16 ] || { echo "STOP: not the GCC Native Server"; exit 1; }
D=/home1/chengkai/vd_tree/qb_manifest
echo "== (4) Rec vs (3) like-for-like: lines only in (4) [>] / only in (3) [<]"
diff <(grep -v '^ *$' $D/KantSU2e_Os_LLVMKernel_A_Full_QB.txt | sort -u) <(grep -v '^ *$' $D/KantSU2e_Os_LLVMKernelRec_A_Full_QB.txt | sort -u) | grep '^[<>]' | cut -c1-230
echo "== X24UL_O2_QB.txt lines"
grep -n -E 'vd_kernel-interfaces|vd_memps|dotnet/diagnostics|acm-modules|wifi-drivers-MTK|tztv-tuner' $D/X24UL_O2_QB.txt | cut -c1-230
echo "== X24UL_O2_bbs1223_QB.txt SHELVE LIST"; awk '/^SHELVE LIST:/{s=1;next} /^rpm Add/{s=0} s&&NF' $D/X24UL_O2_bbs1223_QB.txt | cut -c1-230
echo Y5_DONE
