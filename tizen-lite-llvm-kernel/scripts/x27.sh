#!/bin/bash
# x27 (read-only): source diffs (pristine base -> shelve) of the s111b packages whose GCC code changed without an obvious reason,
# plus every #elseif/#elif change in all 18 (GCC ignores "#elseif" inside a skipped group, so "#elseif" -> "#elif" can change what GCC compiles).
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
W=$(ls -1d /home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/gbs/s111b-* | tail -1); echo "W $W"
d() { diff -ru -U1 -x .git "$W/a/src/$1" "$W/b/src/$1" | sed "s|$W/[ab]/src/||" | cut -c1-170; }
echo "== #elseif / #elif changes (all packages)"; for p in $(ls $W/b/src); do d $p | grep -E '^[-+]\s*#\s*(elseif|elif|else if)' | sed "s|^|   $p: |"; done
for p in wifi-driver-rtl8852du dlog-tv; do echo "== $p (full diff)"; d $p | head -220; done
for p in wifi-drivers-MTK tztv-tuner tztv-hdmi-sw SZDrv_core; do q=$(ls $W/b/src | grep -x "$p" || ls $W/b/src | grep "$p" | head -1); echo "== $q (diff stat + first 120 lines)"; d $q | grep -E '^(\+\+\+|---) ' | grep '^+++' | sed 's/^/   /'; d $q | head -120; done
echo "== sim-module (only the SIM_LOG / trace macro hunks)"; d sim-module | grep -n -E 'SIM_LOG|trace_printk|trace_bputs|define' | head -30
echo X27_DONE
