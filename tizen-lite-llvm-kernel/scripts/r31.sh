#!/bin/bash
# r31: s117 (-Os LLVM kernel images for the Os line, ~1.5-2 h, sudo) in the background -> /tmp/s117.txt; x31 (read-only) in the foreground.
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
B=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/bin
if [ -f $B/s117.sh ] && [ -f $B/s114.sh ] && [ -f $B/s115.sh ] && [ -f $B/s116.py ] && [ -f $B/c2.sh ]; then
  echo "s117 shas: $(sha256sum $B/s114.sh $B/s115.sh $B/s116.py $B/s117.sh | cut -c1-12 | tr '\n' ' ')"
  sudo -n -v 2>/dev/null || { echo "STOP: sudo not cached, run: sudo -v && bash $B/r31.sh"; exit 1; }
  nohup bash $B/s117.sh > /tmp/s117.txt 2>&1 < /dev/null & echo "s117 started in the background, pid $!, log /tmp/s117.txt"
else echo "s117 NOT started: s114/s115/s116/s117/c2 missing in $B"; fi
sleep 5; bash $B/x31.sh
echo "== s117 so far:"; tail -n 5 /tmp/s117.txt 2>/dev/null
echo "R31: x31 done. s117 still running in the background; check later with: grep -E 'S11[4-7]|STOP|GBS_EXIT|KOS_OK|MODS_OK' /tmp/s117.txt; tail -n 40 /tmp/s117.txt"
