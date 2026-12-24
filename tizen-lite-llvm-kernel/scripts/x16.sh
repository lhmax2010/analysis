#!/bin/bash
# x16 (read-only; sudo only to read logs): everything needed to write the X24UL module fixes after s104. Output stays on the server.
#  A -Werror origin in our kernel-devel (debug/perf/release), unused-but-set-variable handling, LLVM=1 in all three flavours
#  B real error lines of core-tv and vd_memps (only from %build on)
#  C demod: the clang branch around drvDMD_ATSC.c:134, _DEFAULT_IOCTL_CMD, RIU_* macros, X24UL vs X26UD, all demod diagnostics
#  D misc (and any other package): -mvectorize-with-neon-quad and the flags next to it
#  E every remaining diagnostic with its source line (all packages except wifi-drivers-LIC, which gets a summary + its build flags)
#  F ethernet-switch tab layout, dlog-tv/lwipc KCFLAGS lines, vd_memps shelve + bundled bpftrace/libLLVM layout
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; W=$(ls -1d $ROOT/gbs/s104-* | tail -1); LG=$W/GBS-ROOT/local/repos/lite/armv7l/logs; S=$W/src
echo "W $W"; strip() { sed -E 's/^\[ *[0-9.]+s\] ?//'; }; sudo -v || exit 1
find $S -type f -not -path '*/.git/*' > /tmp/x16.files
for d in $S/*/; do for sp in $d/packaging/*.spec; do [ -f "$sp" ] && printf '%s\t%s\n' "$(awk '/^Name:/{print $2; exit}' $sp)" "${d%/}"; done; done | awk -F'\t' '{print length($1)"\t"$0}' | sort -rn | cut -f2- > /tmp/x16.names
pdir() { awk -F'\t' -v n="$1" 'index(n, $1"-")==1 {print $2; exit}' /tmp/x16.names; }
src() { local f; f=$(grep -F "$PD/" /tmp/x16.files | grep -m1 -E "/$1\$"); [ -n "$f" ] && sed -n "${2}p" "$f" | cut -c1-200 | sed 's/^[[:space:]]*//'; }
echo "== A kernel-devel"
x=$(mktemp -d); (cd $x && rpm2cpio $(ls $W/krepo/tztv-kernel-devel-*.rpm | head -1) | cpio -idmu --quiet 2>/dev/null)
for fl in debug perf release; do K=$x/usr/include/kernel_header/$fl; [ -d $K ] || { echo "   $fl: absent"; continue; }
  echo "-- $fl: $(grep -m1 -nE '^LLVM[[:space:]]*\?=' $K/Makefile) | CONFIG_WERROR=$(grep -c '^CONFIG_WERROR=y' $K/include/config/auto.conf) CC_IS_CLANG=$(grep -c '^CONFIG_CC_IS_CLANG=y' $K/include/config/auto.conf)"
  grep -rn -E 'Werror|unused-but-set-variable' $K/Makefile $K/scripts/Makefile.extrawarn $K/scripts/Makefile.build $K/arch/arm/Makefile 2>/dev/null | grep -v '^\s*#' | head -8 | cut -c1-200 | sed "s|$K/||;s/^/   /"; done
rm -rf "${x:?}"
echo "== B real errors (from %build on)"
for p in tztv-media-mtk-core-tv vd_memps; do lf=$(ls $LG/fail/$p-*/log.txt 2>/dev/null | head -1); [ -f "$lf" ] || continue; echo "-- $p"
  strip < "$lf" | awk '/Executing\(%build\)/{on=1} on' | grep -nE 'error|Error [0-9]|\*\*\*|not found|No such file|undefined|cannot' | grep -vE 'warning:' | awk '!s[$0]++' | head -25 | cut -c1-230 | sed 's/^/   /'
  n=$(strip < "$lf" | grep -n -m1 -E '(error:|\*\*\*)' | cut -d: -f1); [ -n "$n" ] && { echo "   first error context:"; strip < "$lf" | sed -n "$((n-12)),$((n+4))p" | cut -c1-230 | sed 's/^/   | /'; }; done
echo "== C demod"; D=$S/mdp_demod_mtk
echo "-- drvDMD_ATSC.c 100-136"; sed -n '100,136p' $D/X24UL/drvDMD_ATSC.c | cut -c1-200 | sed 's/^/   | /'
echo "-- _DEFAULT_IOCTL_CMD / CC_IS_CLANG in demod"; grep -rn -E '_DEFAULT_IOCTL_CMD|CONFIG_CC_IS_CLANG' $D --include=*.[ch] | grep -v '/X26UD/' | sed "s|$D/||" | cut -c1-200 | head -20 | sed 's/^/   /'
echo "-- X24UL vs X26UD (same files)"; for f in drvDMD_ATSC.c drvDMD_DTMB.c drvDMD_ISDBT.c X22/demod_common.c X22/demod_common.h; do printf '   %-20s %s\n' $f "$(cmp -s $D/X24UL/$f $D/X26UD/$f && echo identical || echo "differ: $(diff $D/X24UL/$f $D/X26UD/$f 2>/dev/null | grep -c '^[<>]') lines")"; done
diff $D/X24UL/drvDMD_ATSC.c $D/X26UD/drvDMD_ATSC.c 2>/dev/null | head -30 | cut -c1-200 | sed 's/^/   d| /'
echo "-- demod_common.c 1-45"; sed -n '1,45p' $D/X24UL/X22/demod_common.c | cut -c1-160 | sed 's/^/   | /'
echo "-- which X24UL demod files are built"; grep -rn -E 'demod_common|drvDMD_|obj-' $D/X24UL/Makefile $D/X24UL/Kbuild 2>/dev/null | head -12 | cut -c1-200 | sed 's/^/   /'
echo "== D -mvectorize-with-neon-quad in all sources"; grep -rn -e 'vectorize-with-neon' $S --include=Makefile* --include=Kbuild* --include=*.mk --include=*.spec | sed "s|$S/||" | cut -c1-200 | head -10 | sed 's/^/   /'
f=$(grep -rl -e 'vectorize-with-neon' $S/mdp_misc_mtk --include=Makefile* --include=Kbuild* | head -1); [ -n "$f" ] && { n=$(grep -n -m1 'vectorize-with-neon' $f | cut -d: -f1); sed -n "$((n-6)),$((n+4))p" $f | sed 's/^/   | /'; }
echo "== E diagnostics with source line (unique; -W#pragma-messages omitted: clang never makes it an error)"
for f in $W/diag/*.txt; do [ -s "$f" ] || continue; n=$(basename $f .txt); PD=$(pdir "$n"); [ -n "$PD" ] || PD=$S; m=$(grep -vc 'pragma-messages' $f); [ "$m" -gt 0 ] || continue
  case $n in wifi-drivers-LIC*) echo "-- $n ($m): by file/group"; grep -v pragma-messages $f | sed -E 's/^([^:]+):[0-9]+:[0-9]+: (warning|error): .*\[(-W[^]]+)\]$/\1 \3/' | sort | uniq -c | sort -rn | head -20 | sed 's/^/   /'
      grep -E 'cast-function-type-strict|logical-not' $f | head -6 | while IFS= read -r l; do p=${l%%:*}; ln=$(echo "$l" | cut -d: -f2); echo "   $l" | cut -c1-230; echo "      > $(src "$p" "$ln")"; done; continue;; esac
  echo "-- $n ($m)"; grep -v pragma-messages $f | head -40 | while IFS= read -r l; do p=${l%%:*}; ln=$(echo "$l" | cut -d: -f2); echo "   $l" | cut -c1-230; echo "      > $(src "$p" "$ln")"; done; done
echo "-- wifi-drivers-LIC build flags"; grep -rn -E 'Wall|Werror|Wno-|Wextra|EXTRA_CFLAGS|ccflags|KCFLAGS' $S/wifi-drivers-LIC --include=Makefile* --include=Kbuild* --include=*.mk --include=*.spec | grep -v '^\s*#' | sed "s|$S/||" | cut -c1-200 | head -20 | sed 's/^/   /'
echo "== F misc"
E=$S/tztv-ethernet-switch/drivers/rtl8304mb/SDK/rtl8309n_asicdrv.c
echo "-- ethernet-switch: lines $(wc -l < $E), leading tab $(grep -c $'^\t' $E), leading 4sp $(grep -c '^    [^ ]' $E), tab lines after a backslash line $(awk 'p && /^\t/{c++} {p=/\\$/} END{print c+0}' $E), files in pkg with leading tabs: $(grep -rlc $'^\t' $S/tztv-ethernet-switch --include=*.[ch] | wc -l)"
for p in dlog-tv lwipc-modules; do echo "-- $p KCFLAGS"; grep -rn 'KCFLAGS' $S/$p --include=Makefile* --include=*.spec --include=Kbuild* | sed "s|$S/||" | cut -c1-200 | head -5 | sed 's/^/   /'; done
V=$S/vd_memps; echo "-- vd_memps shelve 14600291 files"; p4 -c DEV-Toolchain-Tizen_Lite describe -s -S 14600291 2>&1 | grep -E '^\.\.\. ' | sed 's|.*/vd_memps/|   |'
echo "-- vd_memps packaging"; ls -la $V/packaging | awk 'NR>1{print "   "$5"\t"$9}' | head -30
grep -n -iE 'bpftrace|libLLVM|LD_LIBRARY_PATH|irq_storm|bpftool' $V/packaging/*.spec | head -20 | cut -c1-200 | sed 's/^/   spec: /'
for a in $(ls $V/packaging/*.tar* $V/packaging/*.tgz $V/packaging/*.zip 2>/dev/null); do echo "   $(basename $a): $(tar tf $a 2>/dev/null | grep -E 'libLLVM|bpftool$' | head -3 | tr '\n' ' ')"; done
sed -n '30,60p' $V/bpftools/irq_storm/CMakeLists.txt | sed 's/^/   cm| /'
echo X16_DONE
