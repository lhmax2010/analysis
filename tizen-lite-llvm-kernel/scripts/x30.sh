#!/bin/bash
# x30 (read-only): MLGO model selection for an X24UL Official-vs-Custom pair. HQ BASE2027 llvm-22 in P4 (changes, spec MLGO macros,
# model archives per CL), the llvm in the bbs base 20261223.5, and our OBS llvm (reference). No OBS / P4 write.
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
P="p4 -c DEV-Toolchain-Tizen_Lite"; L='//TIZEN/[MAIN]/[BASE2027_Prj]/[INT]/platform/upstream/llvm-22'
$P login -s >/dev/null 2>&1 || { echo "STOP: p4 ticket expired: p4 -c DEV-Toolchain-Tizen_Lite login"; exit 1; }
echo "== P4 llvm-22: last 10 changes"; $P changes -l -m10 "$L/..." 2>&1 | grep -v '^$' | cut -c1-200 | head -60 | sed 's/^/   /'
CLS=$($P changes -m10 "$L/..." 2>/dev/null | awk '{print $2}'); HEAD=$(echo "$CLS" | head -1)
for c in $CLS; do echo "-- $c files: $($P describe -s $c 2>/dev/null | grep -c '^\.\.\. ')  $($P describe -s $c 2>/dev/null | grep '^\.\.\. ' | sed "s|.*llvm-22/||" | head -8 | tr '\n' ' ' | cut -c1-260)"; done
S=$($P files "$L/packaging/*.spec@$HEAD" 2>/dev/null | head -1 | sed 's/#.*//'); echo "== spec: $S"
for c in $HEAD 14598561 14540048; do echo "-- MLGO lines in the spec @$c"; $P print -q "$S@$c" 2>/dev/null | grep -n -i -E '^(Version|Release):|mlgo|model|select|official|custom|sr_runtime|inliner|regalloc|evict|multi' | head -60 | cut -c1-200 | sed 's/^/   /'; done
echo "== model / mlgo files with digests at head and at 14540048"
for c in $HEAD 14540048; do echo "-- @$c"; $P -ztag fstat -Ol "$L/...@$c" 2>/dev/null | awk '/^\.\.\. depotFile/{f=$3} /^\.\.\. digest/{d=$3} /^\.\.\. fileSize/{s=$3; if (tolower(f) ~ /mlgo|model|tflite|select/) print "   " substr(f, index(f,"llvm-22/")+8) "  " s "  " d}' | head -30; done
B=http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/repos/base/armv7l/packages/
echo "== bbs base 20261223.5: llvm / clang rpms"; for a in armv7l noarch x86_64; do curl -s --noproxy '*' $B$a/ | grep -oE '"(clang|llvm|libllvm|llvm-mlgo)[^"]*\.rpm"' | sort -u | head -6 | sed "s/^/   $a /"; done
O="env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY osc -A http://168.219.245.220:80"; PRJ=Tizen:10.0:Base:Dev:LLVM
echo "== our OBS $PRJ (reference)"; for p in $($O ls $PRJ 2>/dev/null | grep -i -E '^llvm' | head -3); do echo "-- $p: last revisions"; $O log $PRJ $p 2>&1 | grep -v '^-*$' | head -16 | cut -c1-180 | sed 's/^/   /'
  for s in $($O ls $PRJ $p 2>/dev/null | grep -E '\.spec$'); do echo "-- $p/$s MLGO lines"; $O cat $PRJ $p $s 2>/dev/null | grep -n -i -E '^(Version|Release):|mlgo|model|select|official|custom|sr_runtime|multi' | head -50 | cut -c1-200 | sed 's/^/   /'; done; done
OB=http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/
echo "== our OBS base snapshots (last 6)"; curl -s --noproxy '*' $OB | grep -oE 'tizen-10\.0-base-dev-llvm-standard_[0-9]+\.[0-9]+' | sort -u | tail -6 | sed 's/^/   /'
echo X30_DONE
