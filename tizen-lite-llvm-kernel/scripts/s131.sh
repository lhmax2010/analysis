[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && cat > /tmp/s131.sh <<'EOS'
#!/bin/bash
# s131 (sudo, ~35 min): build shelve N 14609927 (s129 tree) with HQ's base tizen-10.1-base-neon 20261229.2 (= BASE_REPOS of HQ QB 38398116)
# and product 20261223.7 (= its PRODUCT_REPOS). Pass = GBS OK, .config MLGO_INLINER=y + MODEL "custom", selector in the perf Makefile rule.
set -u
die() { echo "S131_STOP: $*"; exit 1; }
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel
PROD=http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/repos/product/armv7l/packages/
BASE=http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base-neon/standard/tizen-10.1-base-neon-standard_20261229.2/repos/base/armv7l/packages/
W29=$(ls -1d $ROOT/gbs/s129-* | tail -1); grep -q 'S129_DONE  N=14609927' $W29/report.txt || die "s129 dir with N=14609927 not found"
W=$ROOT/gbs/s131-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p $W || die "work dir"; exec > >(tee "$W/report.txt") 2>&1; echo "W $W   s129 $W29"
AV=$(df -Pk "$W" | awk 'NR==2{print $4}'); [ "$AV" -gt 31457280 ] || die "need > 30 GB free"
git -C $W29/N/vdlinux status --porcelain | grep -q . && die "N tree modified"; cp $W29/build.conf $W/build.conf || die build.conf
sudo -v || die sudo; ( while true; do sudo -n -v 2>/dev/null; sleep 60; done ) & KA=$!; trap 'kill $KA 2>/dev/null' EXIT
B=$W/T; mkdir -p $B/tmp; T0=$(date +%s)
printf '[general]\nprofile = profile.x24\ntmpdir = %s\n[profile.x24]\nrepos = repo.product, repo.base\n[repo.product]\nurl = %s\n[repo.base]\nurl = %s\n' "$B/tmp" "$PROD" "$BASE" > $B/gbs.conf
( cd $W29/N/vdlinux && env -u CC -u CXX -u CFLAGS -u CXXFLAGS -u CPPFLAGS -u LDFLAGS -u MAKEFLAGS no_proxy="${no_proxy:-}${no_proxy:+,}repos.vd.sec.samsung.net" NO_PROXY="${NO_PROXY:-}${NO_PROXY:+,}repos.vd.sec.samsung.net" \
  LC_ALL=C CCACHE_DISABLE=1 TMPDIR="$B/tmp" gbs -c "$B/gbs.conf" build -A armv7l -B "$B/GBS-ROOT" -D "$W/build.conf" --threads 1 --fallback-to-native > "$B/gbs.log" 2>&1; echo $? > $B/rc )
R=$B/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.0; LG=$(ls -1d $B/GBS-ROOT/local/repos/*/armv7l/logs 2>/dev/null | head -1)
echo "-- N on neon 1229.2: GBS_EXIT $(cat $B/rc) after $(( ($(date +%s)-T0)/60 )) min  success: $(ls $LG/success 2>/dev/null | tr '\n' ' ') fail: $(ls $LG/fail 2>/dev/null | tr '\n' ' ')"
echo "   clang in build root: $(sudo chroot $R clang --version 2>/dev/null | head -1)"
if [ "$(cat $B/rc)" != 0 ]; then for lf in $LG/fail/*/log.txt; do sed -E 's/^\[ *[0-9.]+s\] ?//' $lf | grep -E 'error|Error [0-9]+' | awk '!s[$0]++' | head -15 | cut -c1-220 | sed 's/^/      /'; done; die "build failed"; fi
RP=$(ls -1d $B/GBS-ROOT/local/repos/*/armv7l/RPMS | head -1); X=$W/x; mkdir -p $X
(cd $X && rpm2cpio $(ls $RP/tztv-kernel-devel-[0-9]*.rpm | head -1) | cpio -idmu --quiet 2>/dev/null)
ok=1; for v in perf release debug; do c=$X/usr/include/kernel_header/$v/.config
  echo "   $v .config: $(grep -E '^(# )?CONFIG_(CC_VERSION_TEXT|LD_IS_LLD|MLGO|MLGO_INLINER|MLGO_INLINER_MODEL|MLGO_REGALLOC|LD_DEAD_CODE_DATA_ELIMINATION)[= ]' $c | tr '\n' ' ')"
  grep -q '^CONFIG_MLGO_INLINER=y' $c && grep -q '^CONFIG_MLGO_INLINER_MODEL="custom"' $c && grep -q '^CONFIG_LD_DEAD_CODE_DATA_ELIMINATION=y' $c || ok=0; done
echo "   perf Makefile selector rule: $(grep -n -E 'ml-inliner-model-selector' $X/usr/include/kernel_header/perf/Makefile | tr '\n' ' ' | cut -c1-200)"
echo "   kernel rpms: $(ls $RP | grep -E '^tztv-kernel' | tr '\n' ' ' | cut -c1-300)"
sudo rm -rf --one-file-system "${B:?}/GBS-ROOT/local/BUILD-ROOTS" "${B:?}/GBS-ROOT/local/cache"
[ $ok = 1 ] || die ".config not as expected"
echo "S131_DONE  N=14609927 builds on neon 20261229.2: MLGO_INLINER=y, MODEL custom, DCE=y"
EOS
chmod +x /tmp/s131.sh && sha256sum /tmp/s131.sh | cut -c1-12 && sudo -v && bash /tmp/s131.sh
