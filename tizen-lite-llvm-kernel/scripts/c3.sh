#!/bin/bash
# c3 (sudo): /home1 full. Shows usage, then frees space WITHOUT touching a running build:
#  a) GBS chroots (BUILD-ROOTS), package caches (GBS-ROOT/local/cache) and tmp/ of every run dir in gbs/ whose build is not running
#  b) whole run dirs that are superseded: s102-*, s102b-*, s102c-* (kernel attempts before s102d), leftovers x7-*/x29-*/x30-*/x32-*/x33-*
# KEEPS: src/ trees, RPMS, krepo/, logs, report.txt, build.conf of every other run (s102d, s104, s108*, s111*, s112, s114-s120 ...).
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
G=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/gbs; cd "${G:?}" || exit 1
sudo -v || exit 1
echo "== before: $(df -h --output=avail,pcent,size /home1 | tail -1)"
echo "-- largest dirs under /home1 (depth 3, top 15)"; sudo du -x -h --max-depth=3 /home1 2>/dev/null | sort -rh | head -15 | sed 's/^/   /'
echo "-- gbs run dirs"; sudo du -sh */ 2>/dev/null | sort -rh | sed 's/^/   /'
RUN=$(pgrep -af 'gbs .*build|depanneur|/usr/bin/build ' | grep -v pgrep | grep -oE "$G/[^/ ]+" | sort -u)
echo "-- running builds (left untouched): ${RUN:-none}"; pgrep -af 'gbs .*build' | grep -v pgrep | cut -c1-200 | sed 's/^/   /'
busy() { for r in $RUN; do [ "$1" = "$r" ] && return 0; done; return 1; }
echo "== a) chroots / caches / tmp of idle run dirs"
for d in "$G"/*/; do d=${d%/}; busy "$d" && { echo "   SKIP running: $(basename $d)"; continue; }
  for x in "$d/GBS-ROOT/local/BUILD-ROOTS" "$d/T/GBS-ROOT/local/BUILD-ROOTS" "$d"/*/GBS-ROOT/local/BUILD-ROOTS "$d/GBS-ROOT/local/cache" "$d/T/GBS-ROOT/local/cache" "$d"/*/GBS-ROOT/local/cache "$d/tmp" "$d/T/tmp" "$d"/*/tmp; do
    [ -d "$x" ] || continue
    mount | awk '{print $3}' | grep -F "$x/" | sort -r | xargs -r -n1 sudo umount -l
    [ -n "$(mount | awk '{print $3}' | grep -F "$x/")" ] && { echo "   SKIP still mounted: $x"; continue; }
    s=$(sudo du -sh "$x" 2>/dev/null | cut -f1); sudo rm -rf --one-file-system "${x:?}" && echo "   removed $s  ${x#$G/}"; done; done
echo "== b) superseded run dirs"
for d in "$G"/s102-* "$G"/s102b-* "$G"/s102c-* "$G"/x7-* "$G"/x29-* "$G"/x30-* "$G"/x32-* "$G"/x33-*; do [ -d "$d" ] || continue
  busy "$d" && continue; [ -n "$(mount | awk '{print $3}' | grep -F "$d/")" ] && { echo "   SKIP mounted: $d"; continue; }
  s=$(sudo du -sh "$d" 2>/dev/null | cut -f1); sudo rm -rf --one-file-system "${d:?}" && echo "   removed $s  $(basename $d)"; done
echo "== after: $(df -h --output=avail,pcent,size /home1 | tail -1)"
echo "-- status of the runs that may have hit the full disk"
for f in /tmp/s117.txt /tmp/s120.txt; do [ -f $f ] && { echo "   $f:"; grep -E 'S11[4-7]|S120|STOP|GBS_EXIT|KOS_OK|MODS_OK|No space' $f | tail -8 | cut -c1-200 | sed 's/^/      /'; }; done
grep -l -i 'No space left' $G/s11[4-9]-*/T/gbs.log $G/s11[5-9]-*/gbs.log $G/s120-*/*/gbs.log 2>/dev/null | sed 's/^/   No space in: /'
echo C3_DONE
