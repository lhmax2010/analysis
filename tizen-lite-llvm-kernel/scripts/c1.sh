#!/bin/bash
# c1 (sudo): free disk under the LLVM-kernel work dir. KEEPS: the newest s102d-* (X24UL kernel RPMs needed by the module builds),
# the newest s104-* (logs/sources for the next fixes), the P4 client workspace (../client). DELETES every other run dir in gbs/
# (old local GBS roots of finished KantSU2e/X24UL steps; all their results are in P4 shelves, QB images and the GitHub notes).
# Refuses to run while a gbs/build process is active; unmounts leftover build-root mounts first. Prints sizes and free space.
set -u
die() { echo "STOP: $*"; exit 1; }
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || die "not the LLVM Native Server"
G=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/gbs; cd "${G:?}" || die "no $G"
pgrep -af 'gbs .*build|/usr/bin/build |depanneur' | grep -v pgrep && die "a gbs build is running; wait or stop it first"
K1=$(ls -1d s102d-* 2>/dev/null | tail -1); K2=$(ls -1d s104-* 2>/dev/null | tail -1)
echo "free before: $(df -h --output=avail,pcent . | tail -1)   keep: ${K1:-none} ${K2:-none} (+ ../client)"
sudo -v || die sudo
DEL=(); for d in */ ; do d=${d%/}; [ "$d" = "$K1" ] || [ "$d" = "$K2" ] && continue; DEL+=("$d"); done
echo "== to delete (${#DEL[@]} dirs):"; for d in "${DEL[@]}"; do printf '   %8s  %s\n' "$(sudo du -sh "$d" 2>/dev/null | cut -f1)" "$d"; done
for d in "${DEL[@]}"; do
  mount | awk '{print $3}' | grep -F "$G/$d/" | sort -r | xargs -r -n1 sudo umount -l
  [ -n "$(mount | awk '{print $3}' | grep -F "$G/$d/")" ] && { echo "   SKIP $d (still mounted)"; continue; }
  sudo rm -rf --one-file-system "${G:?}/${d:?}"; done
echo "free after: $(df -h --output=avail,pcent . | tail -1)"
echo "== kept:"; for d in "$K1" "$K2"; do [ -n "$d" ] && printf '   %8s  %s\n' "$(sudo du -sh "$d" 2>/dev/null | cut -f1)" "$d"; done
echo C1_DONE
