#!/bin/bash
# s102: local GBS of the X24UL LLVM kernel (vdlinux @14571061 + shelve 14599434) in the X24UL O2 environment
#   repos: X24UL RELEASE_20261223.7 product + tizen-10.1-base-neon 20261119.1 base + a LOCAL repo with the LLVM 22.1.8
#          toolchain rpms (all rpms of the llvm source + clang-accel*) of our OBS base A 20261221.2 (x4: its x86 clang-accel
#          packs clang-22, the neon one clang-19). Base A clang = earlier SR models than llvm-22 @14598561 (the QB builds that).
#   build.conf = TIZEN_X24UL_build.conf@14565651
# Checks: compiler of vmlinux (.comment / banner), CONFIG_MLGO in .config, MLGO flags in a real .o.cmd, no .ARM.exidx in
# modules, module vermagic. Nothing is shelved or submitted. Needs sudo (GBS).
set -u
die() { echo "STOP: $*"; exit 1; }
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || die "not the LLVM Native Server"
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; C4=DEV-Toolchain-Tizen_Lite; P="p4 -c $C4"; XB=14571061; SH=14599434
VX='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSARCH/Sysarch/bsp/vdlinux'
BCP='//SHARED/PLATFORM_LICENSE/REL_BUILD_CONFIG/TV/26_Tizen_Lite_Prj/DEV/Trunk_2027_MP/1GB_UHD/TIZEN_X24UL_build.conf@14565651'
PROD=http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/repos/product/armv7l/packages/
BASE=http://repos.vd.sec.samsung.net/base/tizen-10.1-base-neon/standard/tizen-10.1-base-neon-standard_20261119.1/repos/base/armv7l/packages/
OBS=http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261221.2/repos/base/armv7l/packages/
W=$ROOT/gbs/s102-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p $W; exec > >(tee "$W/report.txt") 2>&1; echo "W $W"
$P login -s >/dev/null 2>&1 || die "p4 ticket expired"
CR=$(command -v createrepo_c || command -v createrepo) || die "no createrepo"
echo "== 1 LLVM 22 toolchain rpms from base A 20261221.2 -> local repo; accel facts"
mkdir -p $W/llvm22 $W/acc
python3 - "$OBS" "$BASE" $W/llvm22 $W/acc <<'PY' || die "fetch toolchain"
import io, re, sys, ssl, gzip, urllib.request, xml.etree.ElementTree as ET
b, nb, d, ad = sys.argv[1:5]; C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'; RP = '{http://linux.duke.edu/metadata/rpm}'
op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ssl._create_unverified_context()))
def pk(u):
    h = [x.find(M + 'location').get('href') for x in ET.fromstring(op.open(u + 'repodata/repomd.xml', timeout=300).read()).findall(M + 'data') if x.get('type') == 'primary'][0]
    for ev, el in ET.iterparse(io.BytesIO(gzip.decompress(op.open(u + h, timeout=1800).read())), events=('end',)):
        if el.tag == C + 'package':
            v = el.find(C + 'version'); yield (el.findtext(C + 'name'), el.findtext(C + 'arch'), v.get('ver') + '-' + v.get('rel'),
                   el.find(C + 'location').get('href'), el.find(C + 'format').findtext(RP + 'sourcerpm') or ''); el.clear()
acc = re.compile(r'^(clang|llvm|lld)-accel-'); n = 0; srcs = set()
for nm, ar, vr, loc, sr in pk(b):
    if ar in ('armv7l', 'noarch') and (re.match(r'^llvm(-[0-9]+)?-[0-9]', sr) or acc.match(nm)):
        open(d + '/' + loc.rsplit('/', 1)[1], 'wb').write(op.open(b + loc, timeout=3600).read()); n += 1; srcs.add(sr)
        if acc.match(nm): print('   baseA %-34s %-10s src %s' % (nm, vr, sr))
        if nm == 'clang-accel-x86_64-armv7l': open(ad + '/A.rpm', 'wb').write(open(d + '/' + loc.rsplit('/', 1)[1], 'rb').read())
for nm, ar, vr, loc, sr in pk(nb):
    if acc.match(nm) or nm in ('clang', 'llvm', 'qemu-accel-x86_64-armv7l'):
        print('   neon  %-34s %-10s src %s' % (nm, vr, sr))
        if nm == 'clang-accel-x86_64-armv7l': open(ad + '/N.rpm', 'wb').write(op.open(nb + loc, timeout=3600).read())
print('   %d rpms copied; source rpms: %s' % (n, ' '.join(sorted(srcs)))); sys.exit(0 if n else 1)
PY
ls $W/llvm22/*.rpm | xargs -n1 basename | tr '\n' ' ' | fold -w 200 | sed 's/^/      /'; echo
for k in N A; do x=$W/acc/x$k; mkdir -p $x; (cd $x && rpm2cpio ../$k.rpm | cpio -idmu --quiet 2>/dev/null)
  for c in $x/emul/usr/bin/clang-[0-9]*; do echo "   accel $k $(basename $c): $(LD_LIBRARY_PATH=$x/emul/usr/lib64:$x/emul/usr/lib $c --version 2>&1 | head -1)"; done; done
echo "   P4 accel sources in BASE2027 / [MAIN]:"; for n in clang-accel qemu-accel llvm-accel; do $P dirs "//TIZEN/[MAIN]/[BASE2027_Prj]/[INT]/platform/upstream/$n*" 2>/dev/null | sed 's/^/      /'; done
$CR -q $W/llvm22 >/dev/null 2>&1 || die createrepo
echo "== 2 sources: vdlinux @$XB + shelve $SH, build.conf"
S=$W/src/vdlinux; mkdir -p $W/src; P4CLIENT_D3=$C4 python3 $ROOT/bin/st3.py "$VX" "@$XB" $S | tail -1 | sed 's/^/   /'
[ -d $S/packaging ] || die "staging"
n=0; for f in $($P describe -s -S $SH | sed -n 's/^\.\.\. \(\/\/[^#]*\)#.*/\1/p'); do r=${f#"$VX/"}; mkdir -p "$S/$(dirname "$r")"; $P print -q "$f@=$SH" > "$S/$r" || die "print $r"; n=$((n+1)); done
echo "   shelve files applied: $n"; [ $n = 26 ] || die "expected 26"
( cd $S && git -c core.hooksPath=/dev/null init -q . && git add -A . && git -c user.name=s102 -c user.email=s102@localhost commit -q -m "vdlinux @$XB + $SH" ) || die git
$P print -q "$BCP" > $W/build.conf; [ -s $W/build.conf ] || die "build.conf"; echo "   build.conf $(md5sum < $W/build.conf | cut -c1-12)"
echo "== 3 local GBS tztv-kernel (long: debug/perf/release)"
sudo -v || die sudo; ( while true; do sudo -n -v 2>/dev/null; sleep 60; done ) & KA=$!; trap 'kill $KA 2>/dev/null' EXIT
B=$W/T; mkdir -p $B/tmp
printf '[general]\nprofile = profile.x24\ntmpdir = %s\n[profile.x24]\nrepos = repo.llvm22, repo.product, repo.base\n[repo.llvm22]\nurl = %s\n[repo.product]\nurl = %s\n[repo.base]\nurl = %s\n' "$B/tmp" "$W/llvm22" "$PROD" "$BASE" > $B/gbs.conf
T0=$(date +%s)
( cd $S && env -u CC -u CXX -u CFLAGS -u CXXFLAGS -u CPPFLAGS -u LDFLAGS -u MAKEFLAGS \
  no_proxy="${no_proxy:-}${no_proxy:+,}repos.vd.sec.samsung.net" NO_PROXY="${NO_PROXY:-}${NO_PROXY:+,}repos.vd.sec.samsung.net" \
  LC_ALL=C CCACHE_DISABLE=1 TMPDIR="$B/tmp" gbs -c "$B/gbs.conf" build -A armv7l -B "$B/GBS-ROOT" -D "$W/build.conf" --threads 1 --fallback-to-native > "$B/gbs.log" 2>&1 ); rc=$?
LG=$(ls -1d $B/GBS-ROOT/local/repos/*/armv7l/logs | head -1); echo "   GBS_EXIT $rc  minutes $(( ($(date +%s)-T0)/60 ))  success: $(ls $LG/success 2>/dev/null | tr '\n' ' ') fail: $(ls $LG/fail 2>/dev/null | tr '\n' ' ')"
for lf in $LG/*/*/log.txt; do [ -f "$lf" ] && sed -E 's/^\[ *[0-9]+s\] ?//' $lf | grep -E 'installing (clang|llvm|libllvm|clang-accel|llvm-mlgo)[^ ]*-[0-9]' | sed 's/^/      /'; done
for lf in $LG/fail/*/log.txt; do [ -f "$lf" ] && sed -E 's/^\[ *[0-9]+s\] ?//' $lf | grep -E 'error:|Error [0-9]+' | awk '!s[$0]++' | head -15 | cut -c1-200 | sed 's/^/      /'; done
R=$B/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.0
echo "   compile command sample: $(sudo find $R/home/abuild/rpmbuild/BUILD -name '.*.o.cmd' 2>/dev/null | head -400 | sudo xargs -r grep -h -m1 -E '^(saved)?cmd_.*\.o :=' 2>/dev/null | grep -m1 clang | tr ' ' '\n' | grep -E 'clang$|^-mllvm|enable-ml|regalloc|^-O[0-9s]' | tr '\n' ' ')"
echo "   which clang ran: $(sudo readlink -f $R/usr/bin/clang 2>/dev/null) ; $(sudo chroot $R /usr/bin/clang --version 2>/dev/null | head -1)"
[ $rc = 0 ] || die "build failed"
echo "== 4 checks on the built rpms"
RP=$(ls -1d $B/GBS-ROOT/local/repos/*/armv7l/RPMS | head -1); X=$W/x; mkdir -p $X
for r in $RP/tztv-kernel-perf-*.rpm $RP/tztv-kernel-devel-*.rpm; do [ -f "$r" ] && (cd $X && rpm2cpio $r | cpio -idmu --quiet 2>/dev/null); done
for c in $(find $X -path '*kernel_header/perf/.config'); do echo "   perf .config: $(grep -E 'CONFIG_(CC_VERSION_TEXT|MLGO|MLGO_INLINER|MLGO_REGALLOC|LD_IS_LLD)=' $c | tr '\n' ' ')"; done
python3 - $X <<'PY'
import os, re, sys, glob, struct
X = sys.argv[1]; n = e = 0; vm = set()
for p in glob.glob(X + '/**/*.ko', recursive=True):
    d = open(p, 'rb').read()
    if d[:4] != b'\x7fELF': continue
    so, = struct.unpack_from('<I', d, 0x20); es, k, si = struct.unpack_from('<HHH', d, 0x2e)
    S = [struct.unpack_from('<10I', d, so + i * es) for i in range(k)]
    sn = [d[S[si][4] + s[0]: d.index(b'\0', S[si][4] + s[0])].decode('latin1') for s in S]
    n += 1; e += any('exidx' in x for x in sn); m = re.search(rb'vermagic=([^\0]*)', d); vm.add(m.group(1).decode() if m else '-')
print('   modules in tztv-kernel-perf: %d, with .ARM.exidx: %d, vermagic: %s' % (n, e, sorted(vm)[:3]))
PY
echo "   rpms: $(ls $RP | grep -v debug | tr '\n' ' ' | cut -c1-300)"
sudo rm -rf "${B:?}/GBS-ROOT/local/BUILD-ROOTS"
echo "S102_DONE  repo: $RP"
