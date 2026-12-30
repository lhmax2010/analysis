[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && cat > /tmp/x68b.sh <<'EOS'
#!/bin/bash
# x68b (read-only, local files only, ~1 min): x68 searched too shallow. The s108b/s108c/s108d trees live at <run>/src/mdp_core_mtk.
G=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/gbs
echo "== mdp_core_mtk trees"; ls -1d $G/*/src/mdp_core_mtk 2>/dev/null | sed 's/^/   /'
S=$(ls -1d $G/s108d-*/src/mdp_core_mtk $G/s108c-*/src/mdp_core_mtk $G/s108b-*/src/mdp_core_mtk 2>/dev/null | tail -1)
[ -n "$S" ] || { echo "X68B: no tree"; exit 0; }; echo "   using $S ($(cd $S && git log -1 --format='%h %s' 2>/dev/null))"
echo "== where LKM2K_PREBUILT / KNL_VERSION are defined"
grep -rn -E '(LKM2K_PREBUILT|KNL_VERSION)[[:space:]]*[:?+]?=' "$S" --exclude-dir=prebuilt_obj --exclude-dir=.git 2>/dev/null | head -20 | cut -c1-220 | sed "s|$S/||; s/^/   /"
echo "-- files mentioning LKM2K_PREBUILT:"; grep -rln 'LKM2K_PREBUILT' "$S" --exclude-dir=prebuilt_obj --exclude-dir=.git 2>/dev/null | head -10 | sed "s|$S/||; s/^/   /"
echo "-- close_src: $(cd "$S/X24UL/utopia3k/projects/build" 2>/dev/null && ls -d ../../../../../../close_src 2>/dev/null || echo 'not present')"
echo "== Makefile info lines in our earlier reports / logs"
for f in $(ls -1 $G/s108*/report.txt $G/s111*/report.txt 2>/dev/null); do h=$(grep -a -E 'Add prebuilt obj|utpa2k-system-objs=|Kernel build mode' $f | head -3 | cut -c1-220); [ -n "$h" ] && { echo "---- ${f#$G/}"; echo "$h" | sed 's/^/   /'; }; done
find $G -name log.txt -path '*media-mtk-core*' 2>/dev/null | head -3 | while read -r L; do echo "---- ${L#$G/}"; grep -a -E 'Kernel build mode|Add prebuilt obj' "$L" | awk '!s[$0]++' | head -6 | cut -c1-220 | sed 's/^/   /'; done
echo X68B_DONE
EOS
chmod +x /tmp/x68b.sh && bash /tmp/x68b.sh
