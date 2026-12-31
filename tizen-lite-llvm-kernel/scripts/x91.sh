[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && sudo -v && { ( while true; do sudo -n -v; sleep 60; done ) & KA=$!; } && bash <<'SH'
# x91: free disk on the LLVM server. Deletes ONLY scratch created by LLVM-PM scripts (x6x-x90 temp dirs, old local GBS analysis trees),
# keeps: x85 ko.csv/rpm.csv (needed by x88), the newest s134b tree (utpa2k evidence), the x89 image archive. Then resumes x89 / x89_d2.
shopt -s nullglob
TMP=/home1/chengkai/vd-tree/workspace/temp; GBS=$TMP/lite-llvmkernel/gbs; X89=$TMP/x24ul_images
echo "== df before"; df -h /home1 /tmp | sed 1d
echo "== candidates (size)"
C=(/tmp/x6[0-9].* /tmp/x7[0-9].* /tmp/x8[0-9].* /tmp/x8[0-9][a-z].* /tmp/x90.* "$TMP"/x83.* "$TMP"/x88.*)
KEEP_S=$(ls -1dt "$GBS"/s134b-* 2>/dev/null | head -1)
G=(); for d in "$GBS"/s1[0-9][0-9]*-* "$GBS"/x7-* "$GBS"/x8-*; do [ -d "$d" ] && [ "$d" != "$KEEP_S" ] && G+=("$d"); done
for d in "${C[@]}" "${G[@]}"; do [ -e "$d" ] && sudo du -sh "$d" 2>/dev/null; done
echo "   keep: ${KEEP_S:-none} ($(sudo du -sh "${KEEP_S:-/nonexistent}" 2>/dev/null | cut -f1))"
for d in "${C[@]}"; do [ -e "$d" ] && sudo rm -rf --one-file-system "${d:?}" && echo "   removed $d"; done
X85L=$(ls -1dt "$TMP"/x85.* 2>/dev/null | head -1)
for d in "$TMP"/x85.*; do
  if [ "$d" = "$X85L" ]; then for s in "$d"/*; do [ -d "$s" ] && sudo rm -rf --one-file-system "${s:?}"; done; echo "   x85 kept CSVs only: $(ls "$d")"
  else sudo rm -rf --one-file-system "${d:?}" && echo "   removed $d"; fi
done
for d in "${G[@]}"; do
  if findmnt -rn -o TARGET | grep -qF "$d/"; then echo "   SKIP (mounted inside): $d"; continue; fi
  sudo rm -rf --one-file-system "${d:?}" && echo "   removed $d"
done
echo "== df after"; df -h /home1 /tmp | sed 1d
echo "== biggest under $TMP (for the next decision)"; sudo du -xsh "$TMP"/* 2>/dev/null | sort -rh | head -12
echo "== x89 archive so far: $(du -sh "$X89" 2>/dev/null | cut -f1)"; grep -E '^(PLAN|DONE_IMAGE|STOP|FAIL|X89_DONE)' "$X89"/x89.log 2>/dev/null
for s in x89 x89_d2; do
  [ -f "$X89/$s.py" ] || continue
  if pgrep -f "$X89/$s.py" >/dev/null; then echo "   $s still running"
  elif grep -q X89_DONE "$X89/$s.log" 2>/dev/null; then echo "   $s already finished"
  else nohup setsid env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 "$X89/$s.py" "$X89" >> "$X89/$s.log" 2>&1 < /dev/null & echo "   $s restarted (resumes, skips finished files)"; fi
done
echo X91_DONE
SH
kill $KA 2>/dev/null
