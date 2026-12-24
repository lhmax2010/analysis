#!/bin/bash
# x7 (read-only): (1) run the clang inside our OBS base clang-accel (is it 22 or 19?)  (2) neon 20261119.1 build manifest:
# which P4 paths/CLs it took for llvm, qemu-accel, llvm-ml(go)-compiler, krb5, nss, qemu-linux-user  (3) why ours differ (osc log)
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel
O="env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY osc -A http://168.219.245.220:80"; PRJ=Tizen:10.0:Base:Dev:LLVM
T=$(mktemp -d $ROOT/gbs/x7-XXXX); trap 'rm -rf "${T:?}"' EXIT
python3 - "$T" <<'PY'
import io, re, ssl, sys, gzip, urllib.request, xml.etree.ElementTree as ET
T = sys.argv[1]
op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ssl._create_unverified_context()))
g = lambda u, t=900: op.open(u, timeout=t).read()
C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'
b = 'http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261222.3/repos/base/armv7l/packages/'
h = [x.find(M + 'location').get('href') for x in ET.fromstring(g(b + 'repodata/repomd.xml')).findall(M + 'data') if x.get('type') == 'primary'][0]
for ev, el in ET.iterparse(io.BytesIO(gzip.decompress(g(b + h, 1800))), events=('end',)):
    if el.tag == C + 'package':
        if el.findtext(C + 'name') == 'clang-accel-x86_64-armv7l':
            loc = el.find(C + 'location').get('href'); open(T + '/acc.rpm', 'wb').write(g(b + loc, 1800)); print('== 1 ours 20261222.3 ' + loc.rsplit('/', 1)[1])
        el.clear()
nb = 'http://repos.vd.sec.samsung.net/base/tizen-10.1-base-neon/standard/tizen-10.1-base-neon-standard_20261119.1/builddata/manifest/'
fs = sorted(set(re.findall(r'href="([^"?/][^"]*)"', g(nb).decode('latin1')))); print('== 2 neon 20261119.1 builddata/manifest: ' + ' '.join(fs)[:400])
for f in fs:
    if f.endswith('/'): continue
    x = g(nb + f, 300)
    if f.endswith('.gz'): x = gzip.decompress(x)
    L = x.decode('latin1').splitlines()
    hits = [l.strip()[:220] for l in L if re.search(r'(/|"|\b)(llvm|llvm-22|llvm-ml[a-z-]*compiler|qemu-accel|krb5|nss|qemu-linux-user|qemu)(/|"|\b)', l)]
    print('   %s (%d lines):' % (f, len(L))); [print('      ' + l) for l in hits[:20]]
    if not hits: print('      first lines: ' + ' | '.join(l.strip()[:120] for l in L[:4]))
PY
x=$T/x; mkdir -p $x; (cd $x && rpm2cpio ../acc.rpm | cpio -idmu --quiet 2>/dev/null)
for c in $x/emul/usr/bin/clang $x/emul/usr/bin/clang-[0-9]*; do
  echo "   run $(basename $c) --version: $(LD_LIBRARY_PATH=$x/emul/usr/lib64:$x/emul/usr/lib $c --version 2>&1 | head -1)"; done
echo "   .comment of clang-22 (the compiler that BUILT it): $(readelf -p .comment $x/emul/usr/bin/clang-[0-9]* 2>/dev/null | grep -m2 -o 'clang version.*\|GCC:.*' | tr '\n' '|')"
echo "== 3 our OBS: history of the packages that differ from neon"
for p in krb5 nss qemu-linux-user qemu llvm clang-contrib; do
  echo "   $p: $($O log $PRJ $p 2>&1 | grep -E '^r[0-9]+ ' | head -2 | cut -c1-120 | tr '\n' '|')"; done
echo "   neon-side mlgo compiler package on our OBS: $($O ls Tizen:10.0:Base:Neon 2>&1 | grep -i -E 'ml.*compiler' | tr '\n' ' ')"
echo X7_DONE
