[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && bash <<'EOS'
# x57 (read-only, ~1 min): vdlinux @14571061 (1223.7, base of our shelves) -> @14599905 (1229.5): CLs, changed files, overlap with D2 shelve 14609956
P="p4 -c DEV-Toolchain-Tizen_Lite"; VX='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSARCH/Sysarch/bsp/vdlinux'
$P login -s >/dev/null 2>&1 || { echo "STOP: p4 ticket expired: p4 -c DEV-Toolchain-Tizen_Lite login"; exit 1; }
echo "== CLs in vdlinux 14571062..14599905"; $P changes -s submitted -l "$VX/...@14571062,@14599905" | grep -v '^$' | sed 's/^\t/      /' | cut -c1-170 | head -60
echo "== files changed @14571061 -> @14599905"
$P diff2 -q "$VX/...@14571061" "$VX/...@14599905" 2>&1 | sed -E "s#$(printf '%s' "$VX" | sed 's/[][\.*^$/]/\\&/g')/##g" | sed -E 's/^==== //; s/ ====.*$//' | cut -c1-200 > /tmp/x57_files.txt
wc -l < /tmp/x57_files.txt | sed 's/^/   count: /'; head -80 /tmp/x57_files.txt | sed 's/^/   /'
echo "== files of D2 shelve 14609956 that also changed upstream"
$P describe -s -S 14609956 | sed -n 's/^\.\.\. \(\/\/[^#]*\)#.*/\1/p' | sed "s#^$VX/##" | sort > /tmp/x57_shelf.txt; echo "   shelve files: $(wc -l < /tmp/x57_shelf.txt)"
n=0; while read -r f; do if grep -qF "$f#" /tmp/x57_files.txt || grep -qF "$f " /tmp/x57_files.txt; then n=$((n+1))
  a=$($P print -q "$VX/$f@14599905" 2>/dev/null | md5sum | cut -c1-8); s=$($P print -q "$VX/$f@=14609956" | md5sum | cut -c1-8); o=$($P print -q "$VX/$f@14571061" 2>/dev/null | md5sum | cut -c1-8)
  echo "   OVERLAP $f  (base1223 $o, upstream1229 $a, ours $s$([ "$a" = "$s" ] && echo ', upstream == ours'))"; fi; done < /tmp/x57_shelf.txt; echo "   overlapping files: $n"
echo X57_DONE
EOS
