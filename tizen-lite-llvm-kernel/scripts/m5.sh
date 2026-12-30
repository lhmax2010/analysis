[ "$(hostname)" = riscv-Alienware-Aurora-R16 ] || { echo "STOP: not the GCC server"; false; } && ( set -u
# m5 (no sudo, seconds): in the 7 LLVM-kernel manifests replace mdp_core_mtk shelve 14601030 (utpa2k boot crash) by 14613380
# (= 14601030 + utopia_driver_id_private.h fix). MODS / GCC-kernel manifests are NOT changed (the header is clang-only). Backups *.bak_m5.
D=/home1/chengkai/vd_tree/qb_manifest; OLD=14601030; NEW=14613380; cd "$D" || exit 1
for f in X24UL_O2_LLVMK_CustomMLGO_obs1225_QB.txt X24UL_O2_LLVMK_OfficialMLGO_obs1225_QB.txt X24UL_O2_LLVMK_CustomMLGO_BFD_obs1225_QB.txt \
         X24UL_O2_LLVMK_CustomMLGO_LLDO2_obs1225_QB.txt X24UL_O2_LLVMK_CustomMLGO_LLDO2_DCE_obs1225_QB.txt \
         X24UL_O2_LLVMK_VDKERNELDEV_LLDO2_DCE_obs1225_QB.txt X24UL_O2_LLVMK_CustomMLGO_LLDO2_DCE_p12295_neon12294_QB.txt; do
  [ -f "$f" ] || { echo "MISSING $f"; continue; }
  n=$(grep -c "\b$OLD\b" "$f"); [ "$n" -gt 0 ] || { echo "NO $OLD in $f (unchanged)"; continue; }
  cp -p "$f" "$f.bak_m5" && sed -i "s/\b$OLD\b/$NEW/g" "$f"
  m=$(grep -c "\b$NEW\b" "$f"); r=$(grep -c "\b$OLD\b" "$f")
  echo "== $f: $n line(s) $OLD -> $NEW (now $m with $NEW, $r with $OLD), $(wc -l < "$f") lines, md5 $(md5sum < "$f" | cut -c1-32)"
  diff "$f.bak_m5" "$f" | grep '^>' | cut -c1-220 | sed 's/^/   /'
done
echo "-- other manifests still containing $OLD (not changed, expected: GCC-kernel / MODS ones): $(grep -lw $OLD *_QB.txt 2>/dev/null | tr '\n' ' ')"
echo M5_DONE )
