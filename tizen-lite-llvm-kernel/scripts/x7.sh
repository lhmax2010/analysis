#!/bin/bash
# x7 (read-only): (1) run the clang inside our OBS base clang-accel (is it 22 or 19?)  (2) neon 20261119.1 build manifest:
# which P4 paths/CLs it took for llvm, qemu-accel, llvm-ml(go)-compiler, krb5, nss, qemu-linux-user  (3) why ours differ (osc log)
# Optional $1 = another base snapshot root URL (e.g. the bbs tizen-10.1-base-standard_20261223.5/ of X24UL_Os_QB.txt): same accel check
# (if a .../repos/base/armv7l/packages/ URL is given, the snapshot root is derived from it)
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel
O="env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY osc -A http://168.219.245.220:80"; PRJ=Tizen:10.0:Base:Dev:LLVM
T=$(mktemp -d $ROOT/gbs/x7-XXXX); trap 'rm -rf "${T:?}"' EXIT
python3 - "$T" "${1:-}" <<'PY'
import io, re, ssl, sys, gzip, urllib.request, xml.etree.ElementTree as ET
T = sys.argv[1]
op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ssl._create_unverified_context()))
g = lambda u, t=900: op.open(u, timeout=t).read()
C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'
roots = [('ours', 'http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261222.3/')]
if sys.argv[2]: roots.append(('arg', re.sub(r'repos/.*$', '', sys.argv[2].rstrip('/') + '/')))
W = re.compile(r'^(clang|llvm|qemu-accel-.*|clang-accel-.*|llvm-mlgo-compiler)$')
for tag, r in roots:
    print('== 1 %s %s' % (tag, r))
    for arch in ('armv7l', 'x86_64'):
        b = r + 'repos/base/%s/packages/' % arch
        try: h = [x.find(M + 'location').get('href') for x in ET.fromstring(g(b + 'repodata/repomd.xml')).findall(M + 'data') if x.get('type') == 'primary'][0]
        except Exception as e: print('   %s: no repo (%s)' % (arch, str(e)[:80])); continue
        found = []
        for ev, el in ET.iterparse(io.BytesIO(gzip.decompress(g(b + h, 1800))), events=('end',)):
            if el.tag == C + 'package':
                n = el.findtext(C + 'name')
                if W.match(n):
                    v = el.find(C + 'version'); found.append('%s-%s-%s' % (n, v.get('ver'), v.get('rel')))
                    if arch == 'armv7l' and n == 'clang-accel-x86_64-armv7l': open('%s/acc_%s.rpm' % (T, tag), 'wb').write(g(b + el.find(C + 'location').get('href'), 1800))
                el.clear()
        print('   %s: %s' % (arch, '  '.join(sorted(found))))
mans = [('neon 20261119.1', 'http://repos.vd.sec.samsung.net/base/tizen-10.1-base-neon/standard/tizen-10.1-base-neon-standard_20261119.1/builddata/manifest/')]
if len(roots) > 1: mans.append(('arg', roots[1][1] + 'builddata/manifest/'))
for lab, nb in mans:
    try: fs = sorted(set(re.findall(r'href="([^"?/][^"]*)"', g(nb).decode('latin1'))))
    except Exception as e: print('== 2 %s builddata/manifest: %s' % (lab, str(e)[:80])); continue
    print('== 2 %s builddata/manifest: %s' % (lab, ' '.join(fs)[:400]))
    for f in fs:
        if f.endswith('/'): continue
        x = g(nb + f, 300)
        if f.endswith('.gz'): x = gzip.decompress(x)
        L = x.decode('latin1').splitlines()
        hits = [l.strip()[:220] for l in L if re.search(r'(/|"|\b)(llvm|llvm-22|llvm-ml[a-z-]*compiler|qemu-accel|krb5|nss|qemu-linux-user|qemu)(/|"|\b)', l)]
        print('   %s (%d lines):' % (f, len(L))); [print('      ' + l) for l in hits[:20]]
        if not hits: print('      first lines: ' + ' | '.join(l.strip()[:120] for l in L[:4]))
PY
for a in $T/acc_*.rpm; do [ -f "$a" ] || continue; t=$(basename $a .rpm); x=$T/$t; mkdir -p $x; (cd $x && rpm2cpio $a | cpio -idmu --quiet 2>/dev/null)
  echo "== 1b ${t#acc_} clang-accel-x86_64-armv7l contents"
  for c in $x/emul/usr/bin/clang $x/emul/usr/bin/clang-[0-9]*; do [ -e "$c" ] || continue
    echo "   run $(basename $c) --version: $(LD_LIBRARY_PATH=$x/emul/usr/lib64:$x/emul/usr/lib $c --version 2>&1 | head -1)"; done
  echo "   .comment of clang-NN (the compiler that BUILT it): $(readelf -p .comment $x/emul/usr/bin/clang-[0-9]* 2>/dev/null | grep -o 'clang version.*\|GCC:.*' | sort -u | head -3 | tr '\n' '|')"; done
echo "== 3 our OBS: history of the packages that differ from neon"
for p in krb5 nss qemu-linux-user qemu llvm clang-contrib; do
  echo "   $p: $($O log $PRJ $p 2>&1 | grep -E '^r[0-9]+ ' | head -2 | cut -c1-120 | tr '\n' '|')"; done
echo "   neon-side mlgo compiler package on our OBS: $($O ls Tizen:10.0:Base:Neon 2>&1 | grep -i -E 'ml.*compiler' | tr '\n' ' ')"
echo X7_DONE
