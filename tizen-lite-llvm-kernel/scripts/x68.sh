[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && cat > /tmp/x68.sh <<'EOS'
#!/bin/bash
# x68 (read-only, local files only, < 1 min): our own earlier GBS builds of mdp_core_mtk (s10x/s11x) have the source tree and the build log.
# (1) where LKM2K_PREBUILT / KNL_VERSION are defined; (2) the Makefile's own $(info) lines "Add prebuilt obj" / "utpa2k-system-objs=" /
# "Kernel build mode" in those logs (clang builds), plus what ended up in utpa2k.ko.
G=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/gbs
echo "== source trees of mdp_core_mtk (projects/build/Makefile) in our run dirs"
M=$(find $G -maxdepth 7 -path '*utopia3k/projects/build/Makefile' -not -path '*/GBS-ROOT/*' 2>/dev/null | head -5); echo "$M" | sed 's/^/   /'
S=$(echo "$M" | head -1 | sed 's|/utopia3k/projects/build/Makefile||')
if [ -n "$S" ]; then
  echo "== definitions in $S (Makefile*, *.mk, Kbuild*, *.sh, Kconfig*)"
  grep -rn -E '(LKM2K_PREBUILT|KNL_VERSION)[[:space:]]*[:?+]?=' "$S" --include='Makefile*' --include='*.mk' --include='Kbuild*' --include='*.sh' --include='Kconfig*' --include='*.mak' 2>/dev/null | grep -v prebuilt_obj | head -20 | cut -c1-220 | sed "s|$S/||; s/^/   /"
  echo "-- any file mentioning LKM2K_PREBUILT:"; grep -rln 'LKM2K_PREBUILT' "$S" 2>/dev/null | grep -v prebuilt_obj | head -10 | sed "s|$S/||; s/^/   /"
  echo "-- close_src dir relative to projects/build: $(cd "$S/utopia3k/projects/build" 2>/dev/null && ls -d ../../../../../../close_src 2>/dev/null || echo 'not present')"
fi
echo "== build logs of tztv-media-mtk-core in our run dirs: Makefile info lines"
for L in $(find $G -maxdepth 9 -path '*logs*' -name 'log.txt' 2>/dev/null | xargs grep -l -E 'utpa2k-system-objs|Add prebuilt obj' 2>/dev/null | head -4); do
  echo "---- ${L#$G/}"; grep -a -E 'Kernel build mode|Add prebuilt obj|LLVM=1|CC=clang' "$L" | awk '!s[$0]++' | head -8 | cut -c1-220 | sed 's/^/   /'
  grep -a -o 'utpa2k-system-objs=.*' "$L" | head -2 | while read -r l; do n=$(echo "$l" | tr ' ' '\n' | grep -c 'prebuilt_obj'); echo "   utpa2k-system-objs: $(echo "$l" | wc -w) words, prebuilt_obj entries: $n; first prebuilt: $(echo "$l" | tr ' ' '\n' | grep prebuilt_obj | head -2 | tr '\n' ' ' | cut -c1-200)"; done
done
echo "== utpa2k.ko built locally: dummies and AUDIOOpen"
for K in $(find $G -maxdepth 10 -name utpa2k.ko -not -path '*/GBS-ROOT/*' 2>/dev/null | head -4); do echo "   ${K#$G/}: $(nm $K 2>/dev/null | grep -c '_Open_DUMMY') dummy syms, AUDIOOpen: $(nm $K 2>/dev/null | grep -E ' AUDIOOpen$' | head -1)"; done
echo X68_DONE
EOS
chmod +x /tmp/x68.sh && bash /tmp/x68.sh
