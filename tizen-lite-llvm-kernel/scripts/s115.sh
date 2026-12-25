#!/bin/bash
# s115: all 48 X24UL module packages (our shelved sources: s108d core-tv, s108b, else s108 trees) against the -Os LLVM kernel of the
# newest s114 (KOS_OK). Normal build (no test flag). Gate MODS_OK = every package built. Errors of failed packages are printed.
set -u
die() { echo "STOP: $*"; exit 1; }
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || die "not the LLVM Native Server"
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; B4=$(ls -1d $ROOT/gbs/s104-* | tail -1); W8=$(ls -1d $ROOT/gbs/s108-* | tail -1)
W8B=$(ls -1d $ROOT/gbs/s108b-* | tail -1); W8D=$(ls -1d $ROOT/gbs/s108d-* | tail -1); K=$(ls -1d $ROOT/gbs/s114-* | tail -1)
[ -f $K/KOS_OK ] || die "no KOS_OK in $K"; KR=$(ls -1d $K/T/GBS-ROOT/local/repos/*/armv7l/RPMS | head -1)
PROD=http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/repos/product/armv7l/packages/
BASE=http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/repos/base/armv7l/packages/
W=$ROOT/gbs/s115-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p "$W/src" "$W/tmp" || die "work dir"
exec > >(tee "$W/report.txt") 2>&1
echo "W $W   kernel $KR"; AV=$(df -Pk "$W" | awk 'NR==2{print $4}'); echo "free $((AV/1024/1024)) GB"; [ "$AV" -gt 62914560 ] || die "need > 60 GB free (run c2)"
G="git -c core.hooksPath=/dev/null -c commit.gpgsign=false -c user.name=s115 -c user.email=s115@localhost"
echo "== 1 sources"; N=0
for R in $W8/src/*/; do p=$(basename $R); S=$R; [ -d "$W8B/src/$p/.git" ] && S=$W8B/src/$p
  if [ $p = mdp_core_mtk ]; then S=$W8D/src/mdp_core_mtk; [ "$(git -C $S log -1 --format=%s)" = "s108d fixes" ] || die "core-tv tree"; fi
  [ -d $S/.git ] || continue; grep -q 'test only' $S/packaging/*.spec 2>/dev/null && die "$p: test-only lines"
  $G clone -q $S $W/src/$p || die "clone $p"; N=$((N+1)); done; echo "   packages: $N"
cp $B4/build.conf $W/build.conf; L=$W/GBS-ROOT/local/repos/lite/armv7l/RPMS; mkdir -p "$L" "$W/krepo"
cp $KR/tztv-kernel*.rpm "$L/" && cp $KR/tztv-kernel*.rpm "$W/krepo/" && createrepo_c -q "$W/GBS-ROOT/local/repos/lite/armv7l" && createrepo_c -q "$W/krepo" || die "kernel repo"
printf '[general]\nprofile = profile.lite\n[profile.lite]\nrepos = repo.kernel, repo.product, repo.base\n[repo.kernel]\nurl = %s\n[repo.product]\nurl = %s\n[repo.base]\nurl = %s\n' "$W/krepo" "$PROD" "$BASE" > "$W/gbs.conf"
sudo -v || die sudo; ( while true; do sudo -n -v 2>/dev/null; sleep 60; done ) & KA=$!; trap 'kill $KA 2>/dev/null' EXIT
echo "== 2 GBS (normal build)"; T0=$(date +%s)
( cd "$W/src" && env -u CC -u CXX -u CFLAGS -u CXXFLAGS -u CPPFLAGS -u LDFLAGS -u MAKEFLAGS -u KCFLAGS \
  no_proxy="${no_proxy:-}${no_proxy:+,}repos.vd.sec.samsung.net" NO_PROXY="${NO_PROXY:-}${NO_PROXY:+,}repos.vd.sec.samsung.net" \
  LC_ALL=C CCACHE_DISABLE=1 TMPDIR="$W/tmp" gbs -c "$W/gbs.conf" build -A armv7l -B "$W/GBS-ROOT" -D "$W/build.conf" --threads 6 --fallback-to-native > "$W/gbs.log" 2>&1 ); RC=$?
LG=$W/GBS-ROOT/local/repos/lite/armv7l/logs; NF=$(ls $LG/fail 2>/dev/null | wc -l)
echo "   GBS_EXIT $RC  minutes $(( ($(date +%s)-T0)/60 ))  success $(ls $LG/success 2>/dev/null | wc -l)  fail $NF: $(ls $LG/fail 2>/dev/null | tr '\n' ' ')"
for lf in $LG/fail/*/log.txt; do [ -f "$lf" ] || continue; echo "-- $(basename $(dirname $lf))"
  sed -E 's/^\[ *[0-9.]+s\] *//' "$lf" | grep -E ':[0-9]+:[0-9]+: error: |Error [0-9]+|\*\*\* ' | grep -v '(ignored)' | awk '!s[$0]++' | head -12 | cut -c1-220 | sed 's/^/   /'; done
lf=$(ls $LG/success/*/log.txt 2>/dev/null | head -1); [ -n "$lf" ] && echo "   -O flag on a module compile line: $(grep -m1 -oE ' -O[0-9sz] ' $lf | head -1)"
NS=$(ls $LG/success 2>/dev/null | wc -l); [ "$NF" = 0 ] && [ "$NS" -ge "$N" ] && { touch $W/MODS_OK; echo "   MODS_OK"; } || echo "   MODULE BUILD FAILED"
echo "S115_DONE"
