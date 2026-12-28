#!/bin/bash
# s120 (sudo, local GBS, nothing shelved/submitted): reproduce the QB failure of native-home
#   //TIZEN_APP/[TV]/[Eden_Prj]/[INT]/NATIVEAPP/native-home/...@14573570 (QB b146 O2-LLVMK and the -Os QB b027 both stopped there)
# on (a) bbs tizen-10.1-base 20261223.5 (base of those QBs) and (b) our OBS tizen-10.0-base-dev-llvm 20261225.1 (base of the next
# Custom/Official MLGO QBs); product repo X24UL RELEASE_20261223.7, build.conf of s104. Prints the error lines of a failed build.
set -u
die() { echo "STOP: $*"; exit 1; }
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || die "not the LLVM Native Server"
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; C4=DEV-Toolchain-Tizen_Lite; P="p4 -c $C4"; CL=14573570
NH='//TIZEN_APP/[TV]/[Eden_Prj]/[INT]/NATIVEAPP/native-home'
PROD=http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/repos/product/armv7l/packages/
BBS=http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/repos/base/armv7l/packages/
OBS=http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261225.1/repos/base/armv7l/packages/
B4=$(ls -1d $ROOT/gbs/s104-* | tail -1); W=$ROOT/gbs/s120-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p $W || die "work dir"
exec > >(tee "$W/report.txt") 2>&1; echo "W $W"
$P login -s >/dev/null 2>&1 || die "p4 ticket expired: p4 -c $C4 login"
echo "== 1 source native-home @$CL"; echo "   last change: $($P changes -m1 "$NH/...@$CL" 2>/dev/null | cut -c1-150)"
printf 'native_home\t%s\n' "$NH" > $W/view.tsv; python3 $ROOT/bin/p4cl.py view $C4 $W/view.tsv | sed 's/^/   /' || die view
LP=$($P -ztag where "$NH/..." | awk '/^\.\.\. path /{sub(/^\.\.\. path /,""); sub(/\/\.\.\.$/,""); print; exit}'); [ -n "$LP" ] || die "native-home not in client view"
[ -z "$($P opened "$NH/..." 2>/dev/null)" ] || die "files under native-home are opened in $C4"
$P sync -q --parallel=threads=8 "$NH/...@$CL" 2>&1 | grep -v -E 'up-to-date' | head -5
S=$W/src/native-home; mkdir -p $S; cp -a "$LP/." $S/ || die copy; chmod -R u+w $S; echo "   staged $(find $S -type f | wc -l) files, $(du -sh $S | cut -f1)"
ls $S/packaging/*.spec >/dev/null 2>&1 || die "no packaging/*.spec in $S"; echo "   spec: $(ls $S/packaging/*.spec | xargs -n1 basename | tr '\n' ' ')"
grep -h -E '^(Name|Version|BuildRequires).*' $S/packaging/*.spec | head -40 | tr '\n' ';' | cut -c1-900 | sed 's/^/   /'; echo
( cd $S && git -c core.hooksPath=/dev/null init -q . && git add -A -f . && git -c user.name=s120 -c user.email=s120@localhost commit -q -m "native-home @$CL" ) || die git
cp $B4/build.conf $W/build.conf || die build.conf
sudo -v || die sudo; ( while true; do sudo -n -v 2>/dev/null; sleep 60; done ) & KA=$!; trap 'kill $KA 2>/dev/null' EXIT
for X in bbs obs; do eval BU=\$$(echo $X | tr a-z A-Z); D=$W/$X; mkdir -p $D/tmp
  echo "== 2$X GBS native-home on $(echo $BU | grep -oE 'tizen-10[^/]*standard_[0-9.]+')"
  printf '[general]\nprofile = profile.nh\ntmpdir = %s\n[profile.nh]\nrepos = repo.product, repo.base\n[repo.product]\nurl = %s\n[repo.base]\nurl = %s\n' "$D/tmp" "$PROD" "$BU" > $D/gbs.conf
  T0=$(date +%s)
  ( cd $S && env -u CC -u CXX -u CFLAGS -u CXXFLAGS -u CPPFLAGS -u LDFLAGS -u MAKEFLAGS \
    no_proxy="${no_proxy:-}${no_proxy:+,}repos.vd.sec.samsung.net" NO_PROXY="${NO_PROXY:-}${NO_PROXY:+,}repos.vd.sec.samsung.net" \
    LC_ALL=C CCACHE_DISABLE=1 TMPDIR="$D/tmp" gbs -c $D/gbs.conf build -A armv7l -B $D/GBS-ROOT -D $W/build.conf --threads 1 --fallback-to-native > $D/gbs.log 2>&1 ); rc=$?
  LG=$(ls -1d $D/GBS-ROOT/local/repos/*/armv7l/logs 2>/dev/null | head -1)
  echo "   GBS_EXIT $rc  minutes $(( ($(date +%s)-T0)/60 ))  success: $(ls $LG/success 2>/dev/null | tr '\n' ' ') fail: $(ls $LG/fail 2>/dev/null | tr '\n' ' ')"
  lf=$(ls $LG/*/*/log.txt 2>/dev/null | head -1)
  if [ -n "$lf" ]; then
    echo "   toolchain: $(sed -E 's/^\[ *[0-9.]+s\] ?//' $lf | grep -oE 'installing (gcc|clang|llvm|libstdc\+\+|clang-force-options|gcc-force-options)[^ ]*-[0-9][^ ]*' | sort -u | tr '\n' ' ' | cut -c1-400)"
    if [ $rc != 0 ]; then echo "   -- error lines (unique, first 40)"
      sed -E 's/^\[ *[0-9.]+s\] ?//' $lf | grep -E 'error:|Error [0-9]+|undefined reference|No such file|nothing provides|unresolvable|fatal|FAILED|CMake Error' | grep -v '(ignored)' | awk '!s[$0]++' | head -40 | cut -c1-230 | sed 's/^/      /'
      echo "   -- last 25 lines"; sed -E 's/^\[ *[0-9.]+s\] ?//' $lf | tail -n 25 | cut -c1-230 | sed 's/^/      /'; fi
  else echo "   no build log (dependency stage?): $(grep -E 'nothing provides|unresolvable|error' $D/gbs.log | head -10 | cut -c1-230 | tr '\n' '|')"; fi
  sudo rm -rf "${D:?}/GBS-ROOT/local/BUILD-ROOTS"; done
echo "S120_DONE  report: $W/report.txt"
