[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && cat > /tmp/x71.sh <<'EOS'
#!/bin/bash
# x71 (read-only, ~2 min): why does the vendor use dummies + weak aliases only for clang? (1) how real <X>Open are defined (weak per compiler?);
# (2) P4 history of the CC_IS_CLANG include and of the dummy header (change descriptions); (3) CFI / LTO / related options in our kernels.
P="p4 -c DEV-Toolchain-Tizen_Lite"; $P login -s >/dev/null 2>&1 || { echo "X71_STOP: p4 ticket expired: p4 -c DEV-Toolchain-Tizen_Lite login"; exit 1; }
G=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/gbs; S=$G/s108d-20261225T054042Z/src/mdp_core_mtk/X24UL/utopia3k
MC='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_core_mtk'
echo "== 1 definitions of real Open functions (MVOPOpen, XCOpen, GOPOpen) and weak macros"
grep -rn -E '^[^/]*\b(MVOPOpen|XCOpen|GOPOpen)\s*\(' $S/mxlib --include='*.c' 2>/dev/null | head -8 | cut -c1-200 | sed "s|$S/||; s/^/   /"
grep -rn -E 'define\s+\w*(WEAK|weak)\w*|__attribute__\(\(weak\)\)' $S/mxlib --include='*.h' 2>/dev/null | grep -v -E 'Open_DUMMY|alias' | head -12 | cut -c1-200 | sed "s|$S/||; s/^/   /"
for f in drv/mvop/drvMVOP.c; do n=$(grep -n -E '^\s*(MS_U32|__attribute__).*\bMVOPOpen\s*\(' $S/mxlib/$f | head -1 | cut -d: -f1); [ -n "$n" ] && { echo "-- $f around MVOPOpen (line $n):"; sed -n "$((n-6)),$((n+2))p" $S/mxlib/$f | cut -c1-160 | sed 's/^/   /'; }; done
echo "== 2 P4 history"
for f in X24UL/utopia3k/mxlib/utopia_core/linux_kernel/utopia.c X24UL/utopia3k/mxlib/utopia_core/utopia_driver_id_private.h X24UL/utopia3k/mxlib/utopia_core/utopia_driver_id.h; do
  echo "-- $f: $($P filelog -m 6 "$MC/$f@14573863" 2>/dev/null | grep -E '^\.\.\. #' | cut -c1-120 | tr '\n' ';' | cut -c1-500)"; done
echo "-- who added the CC_IS_CLANG include in utopia.c (annotate):"; $P annotate -c -q "$MC/X24UL/utopia3k/mxlib/utopia_core/linux_kernel/utopia.c@14573863" 2>/dev/null | grep -n -E 'CONFIG_CC_IS_CLANG|utopia_driver_id_private' | head -4 | cut -c1-160 | sed 's/^/   /'
for c in $($P annotate -c -q "$MC/X24UL/utopia3k/mxlib/utopia_core/linux_kernel/utopia.c@14573863" 2>/dev/null | grep -E 'CONFIG_CC_IS_CLANG|utopia_driver_id_private' | awk -F: '{print $1}' | sort -u | head -3) $($P annotate -c -q "$MC/X24UL/utopia3k/mxlib/utopia_core/utopia_driver_id_private.h@14573863" 2>/dev/null | grep -E 'MVOP_Open_DUMMY|AUDIO_Open_DUMMY' | awk -F: '{print $1}' | sort -u | head -2); do
  echo "-- change $c:"; $P describe -s "$c" 2>/dev/null | sed -n '1,12p' | grep -v '^$' | cut -c1-180 | sed 's/^/   /'; done
echo "== 3 kernel options (A image kernel-devel, perf .config) related to clang-only module constraints"
K=$(ls -1d /tmp/x67.*/A_LLVM/usr/include/kernel_header/perf/.config 2>/dev/null | head -1)
[ -n "$K" ] && grep -E '^(# )?CONFIG_(CFI_CLANG|CFI_PERMISSIVE|LTO_CLANG|LTO_NONE|LTO_CLANG_THIN|LTO_CLANG_FULL|SHADOW_CALL_STACK|KCFI|MODVERSIONS|TRIM_UNUSED_KSYMS)[= ]' $K | sed 's/^/   /' || echo "   (kernel-devel from x67 not in /tmp any more)"
echo X71_DONE
EOS
chmod +x /tmp/x71.sh && bash /tmp/x71.sh
