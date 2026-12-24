#!/bin/bash
# c2 (sudo): free disk. Deletes only the build chroots (GBS-ROOT/local/BUILD-ROOTS) and tmp/ of every run dir in gbs/ 
# run dirs that are not needed any more (s102d kernel build tree, s109a*, s108c test flags run keeps its src). KEEPS everything the next
# steps read: src/ trees, report.txt, diag/, krepo/, build.conf, pk.tsv and the GBS output repos (RPMS + logs) of s104/s108/s108b/s108c.
set -u
die() { echo "STOP: $*"; exit 1; }
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || die "not the LLVM Native Server"
G=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/gbs; cd "${G:?}" || die "no $G"
pgrep -af 'gbs .*build|/usr/bin/build |depanneur' | grep -v pgrep && die "a gbs build is running; wait or stop it first"
sudo -v || die sudo
echo "free before: $(df -h --output=avail,pcent . | tail -1)"; sudo du -sh */ 2>/dev/null | sed 's/^/   /'
for d in */; do d=${d%/}
  for x in "$G/$d/GBS-ROOT/local/BUILD-ROOTS" "$G/$d/tmp" "$G/$d/T/GBS-ROOT/local/BUILD-ROOTS"; do [ -d "$x" ] || continue
    mount | awk '{print $3}' | grep -F "$x/" | sort -r | xargs -r -n1 sudo umount -l
    [ -n "$(mount | awk '{print $3}' | grep -F "$x/")" ] && { echo "   SKIP $x (still mounted)"; continue; }
    sudo rm -rf --one-file-system "${x:?}"; done; done
echo "free after: $(df -h --output=avail,pcent . | tail -1)"; sudo du -sh */ 2>/dev/null | sed 's/^/   /'
echo C2_DONE
