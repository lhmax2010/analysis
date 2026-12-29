[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && cat > /tmp/c1.sh <<'EOS'
#!/bin/bash
# c1 (sudo, a few min): free disk in our own GBS scratch area only. Keeps every s133-* dir (may be running) and the s129 N tree (input of s133).
#  1 delete whole dirs: failed/empty runs + s132 (superseded by s133: wrong depot branch)
#  2 in every other run dir: delete GBS-ROOT and tmp (build roots, RPM repos, logs); extracted vmlinux (vm/) and headers/modules (x/) stay
set -u
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; G=$ROOT/gbs
[ -d "$G" ] || { echo "C1_STOP: no $G"; exit 1; }
echo "== before"; df -h "$ROOT" | sed 's/^/   /'; pgrep -af 'gbs build|s133.sh' | grep -v pgrep | cut -c1-150 | sed 's/^/   running: /'
echo "== 1 whole dirs"
for d in s129-20261229T131811Z s129-20261229T132202Z s129-20261229T132602Z s130-20261229T131259Z s132-20261229T161516Z s132-20261229T161813Z; do
  [ -d "$G/$d" ] || continue; echo "   rm $d ($(sudo du -sh "$G/$d" 2>/dev/null | cut -f1))"; sudo rm -rf --one-file-system "${G:?}/${d:?}"; done
echo "== 2 GBS-ROOT / tmp inside the other run dirs"
for r in "$G"/*/; do r=${r%/}; b=$(basename "$r"); case "$b" in s133-*) echo "   skip $b"; continue;; esac
  for t in $(sudo find "$r" -maxdepth 3 -type d \( -name GBS-ROOT -o -name tmp \) -path '*/T/*' 2>/dev/null); do
    echo "   rm ${t#$G/} ($(sudo du -sh "$t" 2>/dev/null | cut -f1))"; sudo rm -rf --one-file-system "${t:?}"; done; done
echo "== after"; df -h "$ROOT" | sed 's/^/   /'
echo "== largest remaining run dirs"; sudo du -sh "$G"/* 2>/dev/null | sort -h | tail -8 | sed 's/^/   /'
echo C1_DONE
EOS
chmod +x /tmp/c1.sh && sha256sum /tmp/c1.sh | cut -c1-12 && sudo -v && bash /tmp/c1.sh
