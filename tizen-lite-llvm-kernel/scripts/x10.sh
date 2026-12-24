#!/bin/bash
# x10 (read-only): the 2 open gaps of x9. Uses x9's output dir (latest gbs/x9-*).
#  1 gcc-contrib: which CL 1223.5 used; the lines of our diff that touch build flags / clang (our wrapper fix?) vs HQ
#  2 clang-contrib (only ours): what it installs; clang config files (*.cfg) in the clang rpms of HQ 1223.5 and ours
#  3 qemu-accel baselibs_body / spec.in diff (rest of the LLVMgold change)
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; P="p4 -c DEV-Toolchain-Tizen_Lite"
O="env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY osc -A http://168.219.245.220:80"; PRJ=Tizen:10.0:Base:Dev:LLVM
U='//TIZEN/[MAIN]/[BASE2027_Prj]/[INT]/platform/upstream'
W=$(ls -1d $ROOT/gbs/x9-* | tail -1); [ -d "$W/gcc-contrib" ] || { echo "STOP: no x9 output"; exit 1; }; echo "x9 dir $W"
$P login -s >/dev/null 2>&1 || { echo "STOP: p4 ticket expired"; exit 1; }
T=$(mktemp -d $ROOT/gbs/x10-XXXX); trap 'rm -rf "${T:?}"' EXIT
echo "== 1 gcc-contrib"
echo "   P4 BASE2027 gcc-contrib latest: $($P changes -m3 -s submitted "$U/gcc-contrib/..." | cut -c1-110 | tr '\n' '|')"
echo "   ours (OBS) log: $($O log $PRJ gcc-contrib 2>&1 | grep -E '^r[0-9]+ ' | head -3 | cut -c1-100 | tr '\n' '|')"
echo "   our VCS line: $(grep -m1 '^VCS' $W/gcc-contrib/ours/gcc-contrib.spec)"
echo "   diff lines (HQ head < / ours >) about build flags, clang, toolchain:"
diff $W/gcc-contrib/hq/gcc-contrib.spec $W/gcc-contrib/ours/gcc-contrib.spec | grep -E '^[<>]' | grep -i -E 'set_build_flags|clang|force_incompatible|toolchain|__spec_|optflags|%build|%install|_toolchain|cc_|cflags' | head -40 | cut -c1-200 | sed 's/^/      /'
echo "== 2 clang-contrib and clang config files"
python3 - "$T" <<'PY'
import io, re, ssl, sys, gzip, urllib.request, xml.etree.ElementTree as ET
T = sys.argv[1]
op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ssl._create_unverified_context()))
g = lambda u, t=900: op.open(u, timeout=t).read()
C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'
R = {'hq': 'http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/',
     'ours': 'http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261222.3/'}
for k, r in R.items():
    b = r + 'repos/base/armv7l/packages/'
    h = [x.find(M + 'location').get('href') for x in ET.fromstring(g(b + 'repodata/repomd.xml')).findall(M + 'data') if x.get('type') == 'primary'][0]
    for ev, el in ET.iterparse(io.BytesIO(gzip.decompress(g(b + h, 1800))), events=('end',)):
        if el.tag == C + 'package':
            if el.findtext(C + 'name') in ('clang', 'clang-contrib', 'gcc-contrib', 'clang-accel-x86_64-armv7l') and el.findtext(C + 'arch') in ('armv7l', 'noarch'):
                open('%s/%s__%s.rpm' % (T, k, el.findtext(C + 'name')), 'wb').write(g(b + el.find(C + 'location').get('href'), 1800))
            el.clear()
    if k == 'hq':
        L = [l for f in ('tizen-10.1-base-standard_20261223.5_armv7l.xml',) for l in g(r + 'builddata/manifest/' + f).decode('latin1').splitlines() if re.search(r'/(gcc-contrib|clang-contrib)"', l)]
        print('   1223.5 manifest: ' + ' || '.join(re.sub(r'.*name="([^"]*)".*revision="([^"]*)".*', r'\1 @ \2', l.strip()) for l in L))
PY
for r in $T/*.rpm; do b=$(basename $r .rpm)
  if [[ $b == *clang-contrib ]]; then echo "   $b files: $(rpm -qlp --nosignature $r 2>/dev/null | tr '\n' ' ' | cut -c1-600)"; echo "      scripts: $(rpm -qp --scripts --nosignature $r 2>/dev/null | tr '\n' ' ' | cut -c1-400)"; fi
  cf=$(rpm -qlp --nosignature $r 2>/dev/null | grep -E '\.cfg$|clang.*config|/etc/clang'); [ -n "$cf" ] && echo "   $b cfg files: $(echo $cf | tr '\n' ' ')"
  x=$T/x_$b; mkdir -p $x; (cd $x && rpm2cpio $r | cpio -idmu --quiet 2>/dev/null)
  for f in $cf; do [ -f "$x$f" ] && echo "      $f: $(grep -v '^#' "$x$f" | tr '\n' ' ' | cut -c1-300)"; done; done
echo "   gcc-contrib wrapper scripts with clang/set_build_flags lines (rpm content):"
for k in hq ours; do r=$T/${k}__gcc-contrib.rpm; [ -f $r ] || { echo "      $k: no gcc-contrib rpm"; continue; }
  echo "      $k files: $(rpm -qlp --nosignature $r | grep -v -E '\.py$' | tr '\n' ' ' | cut -c1-300)"; done
echo "== 3 qemu-accel non-spec diffs"
for f in baselibs_body qemu-accel.spec.in; do $P print -q "$U/qemu-accel/packaging/$f@13584803" > $T/hq_$f; $O cat $PRJ qemu-accel $f > $T/ours_$f 2>/dev/null
  echo "   $f:"; diff $T/hq_$f $T/ours_$f | grep -E '^[<>]' | head -12 | cut -c1-200 | sed 's/^/      /'; done
echo X10_DONE
