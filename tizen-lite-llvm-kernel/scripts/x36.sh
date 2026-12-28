#!/bin/bash
# x36 (read-only): native-home - QB b146 (O2-LLVMK, FAILED) vs QB b344 (-Os rebuild, SUCCESS) build logs, side by side. Output /tmp/x36.txt
set -u
F1=/tmp/nh_b146.log; F2=/tmp/nh_b344.log
U1='https://vdcosmos-bm.sec.samsung.net/publish/cosmos/Build_Report/bm/RBS/b146/19756146/html/Build_Report_armv7l/logs/fail/native-home-1.0.53-1/log.txt'
U2='https://vdcosmos-bm.sec.samsung.net/publish/cosmos/Build_Report/bm/RBS/b344/19755344/html/Build_Report_armv7l/logs/success/native-home-1.0.53-1/log.txt'
exec > >(tee /tmp/x36.txt) 2>&1
for p in "$F1 $U1" "$F2 $U2"; do set -- $p; [ -s $1 ] || { curl -sk --noproxy '*' -o $1 "$2" || true; [ -s $1 ] || curl -sk -o $1 "$2"; }; done
st() { sed -E 's/^\[ *[0-9.]+s\] ?//' "$1"; }
for F in $F1 $F2; do echo "################ $(basename $F)  size $(stat -c %s $F) B  lines $(wc -l < $F)  first/last ts $(grep -oE '^\[ *[0-9]+s\]' $F | sed -n '1p;$p' | tr -d ' ' | tr '\n' ' ')"
  echo "-- build host / env"; grep -m6 -n -E 'Building native-home|on host|^.*started "build|qemu|cpu|Memory|processors|-j[0-9]|jobs' $F | cut -c1-200
  echo "-- installed toolchain / SDK pieces"; st $F | grep -oE 'installing (gcc|gcc-c\+\+|libstdc\+\+|sdk-core|sdk-rootstraps|app-signer|cmake|binutils|tizen-studio[^ ]*|ninja)[^ ]*-[0-9][^ ]*' | sort -u | tr '\n' ' ' | cut -c1-600; echo
  echo "-- rpm phases"; grep -n -E 'Executing\(%(prep|build|install|check|clean)\)|Bad exit status|RPM build errors|Wrote: |error: ' $F | cut -c1-200 | head -20
  echo "-- SDK tool markers"; grep -n -i -E 'Output path|binary:|Total time|tizen (build|package)|build-native|package -t|tpk|wgt|sign|certificate|profile|BUILD SUCCESS|BUILD FAIL|\[ERROR\]|FAILURE|exception|Killed|Segmentation|internal compiler error|No space|cannot allocate|Permission denied|lock' $F | grep -v -E 'Building CXX object|inlined from|note: ' | cut -c1-220 | head -40
  echo "-- non-compile lines from the 'Total time' marker to the end (max 60)"; n=$(grep -n 'Total time' $F | tail -1 | cut -d: -f1); [ -n "$n" ] && sed -n "$((n-5)),\$p" $F | grep -v -E 'inlined from|note: |^\[ *[0-9]+s\] +[0-9]+ \||^\[ *[0-9]+s\] +\|' | head -60 | cut -c1-220
  echo "-- context of 'Bad exit status'"; m=$(grep -n 'Bad exit status' $F | head -1 | cut -d: -f1); [ -n "$m" ] && sed -n "$((m-25)),$((m+5))p" $F | grep -v -E 'inlined from|note: ' | cut -c1-220
  echo "-- compile progress: lines with [ N%]: $(grep -c -E '\[ *[0-9]+%\]' $F), last: $(grep -E '\[ *[0-9]+%\]' $F | tail -1 | cut -c1-120)"
  echo "-- warnings: $(grep -c 'warning:' $F)  errors 'error:' (compiler): $(grep -E '\.(c|cc|cpp|h|hpp):[0-9]+:[0-9]+: error:' $F | wc -l)"
done
echo "################ step sequence diff (markers only, timestamps removed)"
mk() { st "$1" | grep -E 'Executing\(%|Output path|Total time|Wrote: |Bad exit|tizen |package|sign|\[ERROR\]|BUILD|cmake --build|gmake\[[0-9]\]: (Entering|Leaving)|make\[[0-9]\]: (Entering|Leaving)|Linking CXX (shared library|executable)' | sed -E 's/[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]+/T/g' | cut -c1-160; }
diff <(mk $F1) <(mk $F2) | head -80
echo X36_DONE
