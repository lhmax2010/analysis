[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && ( R=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/gbs
# x84 (read-only, seconds): why D's kernel has no mmc_attach_sd (present in A). Who calls it in our vdlinux source (PARTIAL tree of s133)?
C=$(find $R/s133-* -maxdepth 8 -path '*drivers/mmc/core/core.c' 2>/dev/null | head -1); [ -n "$C" ] || C=$(find $R -maxdepth 8 -path '*drivers/mmc/core/core.c' 2>/dev/null | head -1)
K=${C%/drivers/mmc/core/core.c}
echo "tree: $K"; [ -d "$K/drivers/mmc/core" ] || { echo "STOP: vdlinux tree not found"; exit 1; }
echo "== callers of mmc_attach_sd"; grep -rn --include=*.c --include=*.h -w mmc_attach_sd "$K/drivers" "$K/include" | cut -c1-200
echo "== core.c around the call"; n=$(grep -n -w "mmc_attach_sd(" "$K/drivers/mmc/core/core.c" | head -1 | cut -d: -f1)
[ -n "$n" ] && sed -n "$((n-25)),$((n+5))p" "$K/drivers/mmc/core/core.c" | cut -c1-160
echo X84_DONE )
