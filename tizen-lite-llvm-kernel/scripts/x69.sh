[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && cat > /tmp/x69.sh <<'EOS'
#!/bin/bash
# x69 (read-only, local files, < 1 min): our successful local clang build of mdp_core_mtk (latest s108d with logs/success) - which prebuilt
# objects reached utpa2k, full "Add prebuilt obj" lines (both words of LKM2K_PREBUILT), and whether its utpa2k.ko has the dummies too.
G=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/gbs
L=$(ls -1t $G/s108d-*/GBS-ROOT/local/repos/lite/armv7l/logs/success/tztv-media-mtk-core-tv-*/log.txt 2>/dev/null | head -1)
[ -n "$L" ] || L=$(ls -1t $G/s1*/GBS-ROOT/local/repos/lite/armv7l/logs/success/tztv-media-mtk-core-tv-*/log.txt 2>/dev/null | head -1)
echo "== log: ${L#$G/}"; [ -n "$L" ] || { echo "no success log"; exit 0; }
echo "-- distinct 'Add prebuilt obj' lines (full):"; grep -a -o '"Add prebuilt obj : .*' "$L" | sort | uniq -c | cut -c1-400 | sed 's/^/   /'
echo "-- utpa2k-system-objs lines: words and prebuilt_obj entries"
grep -a -o 'utpa2k-system-objs=.*' "$L" | awk '!s[$0]++' | while read -r l; do echo "   $(echo "$l" | wc -w) words, prebuilt_obj: $(echo "$l" | tr ' ' '\n' | grep -c prebuilt_obj), e.g. $(echo "$l" | tr ' ' '\n' | grep prebuilt_obj | head -1 | sed 's|.*prebuilt_obj|prebuilt_obj|')"; done
echo "-- SHIPPED / o_shipped / utpa2k link / modpost warnings:"; grep -a -E 'SHIPPED|o_shipped|LD \[M\].*utpa2k|WARNING:.*utpa2k|undefined!' "$L" | awk '!s[$0]++' | head -15 | cut -c1-200 | sed 's/^/   /'
echo "-- kernel used by this build: $(grep -a -E 'tztv-kernel-devel-[0-9]' "$L" | head -1 | cut -c1-150)"
R=$(dirname $(dirname $(dirname $L)))/RPMS; T=$(mktemp -d /tmp/x69.XXXX)
for r in $(ls $R/tztv-media-mtk-core-tv-perf-*.rpm 2>/dev/null | head -1); do (cd $T && rpm2cpio $r | cpio -idmu --quiet 2>/dev/null); done
K=$(find $T -name utpa2k.ko | head -1); echo "== local clang utpa2k.ko: ${K#$T/}"
[ -n "$K" ] && echo "   size $(stat -c %s $K); *_Open_DUMMY symbols $(nm $K | grep -c '_Open_DUMMY'); AUDIOOpen: $(nm $K | grep -E ' AUDIOOpen$') ; MDrv_AUDIO_* funcs $(nm $K | grep -c -E ' [Tt] MDrv_AUDIO_'); utpa2k_drv_probe: $(nm $K | grep -c utpa2k_drv_probe)"
echo X69_DONE
EOS
chmod +x /tmp/x69.sh && bash /tmp/x69.sh
