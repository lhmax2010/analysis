#!/bin/bash
# x29 (read-only): how MLGO models are selected in our OBS llvm (Official vs Custom vs Multi-Select), which base snapshots exist,
# and HQ's BASE2027 llvm-22 CLs. No OBS write, no P4 write.
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
O="env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY osc -A http://168.219.245.220:80"; PRJ=Tizen:10.0:Base:Dev:LLVM
echo "== OBS packages matching llvm/clang/mlgo in $PRJ"; P=$($O ls $PRJ 2>&1 | grep -i -E 'llvm|clang|mlgo' | head -10); echo "$P" | sed 's/^/   /'
for p in $P; do echo "== $p: files"; $O ls -l $PRJ $p 2>&1 | head -40 | sed 's/^/   /'
  echo "-- $p: last revisions"; $O log $PRJ $p 2>&1 | grep -v '^-*$' | head -30 | cut -c1-180 | sed 's/^/   /'
  for s in $($O ls $PRJ $p 2>/dev/null | grep -E '\.spec$'); do echo "-- $p/$s: MLGO / model lines"
    $O cat $PRJ $p $s 2>/dev/null | grep -n -i -E 'mlgo|model|select|official|custom|sr_runtime|tflite|aot|inliner|regalloc|evict|multi' | head -80 | cut -c1-200 | sed 's/^/   /'; done
  for f in $($O ls $PRJ $p 2>/dev/null | grep -i -E 'mlgo|model|select|multi|\.patch$' | head -30); do echo "   file: $f"; done; done
B=http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/
echo "== base snapshots (last 10)"; S=$(curl -s --noproxy '*' $B | grep -oE 'tizen-10\.0-base-dev-llvm-standard_[0-9]+\.[0-9]+' | sort -u | tail -10); echo "$S" | sed 's/^/   /'
for s in $(echo "$S" | tail -4); do echo "-- $s: llvm/clang rpms"; curl -s --noproxy '*' $B$s/repos/base/armv7l/packages/armv7l/ | grep -oE '"(clang|llvm|libllvm|llvm-mlgo)[^"]*\.rpm"' | sort -u | head -8 | sed 's/^/   /'; done
echo "== HQ BASE2027 llvm-22 (P4, last 6 changes)"; p4 -c DEV-Toolchain-Tizen_Lite changes -l -m6 '//TIZEN/[MAIN]/[BASE2027_Prj]/[INT]/platform/upstream/llvm-22/...' 2>&1 | grep -v '^$' | head -40 | cut -c1-180 | sed 's/^/   /'
echo X29_DONE
