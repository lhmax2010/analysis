[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - <<'PY' 2>&1 | tee /tmp/x42.txt
# x42: mic "Unable to find package: ssc-service" -> where does ssc-service come from, and which repo has it? Read-only. Output also /tmp/x42.txt
import gzip, re, urllib.request, xml.etree.ElementTree as ET
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=120).read()
C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'
L = open('/home1/chengkai/vd-tree/logs/full-log (16).txt', errors='replace').read().split('\n')
print('== 1 log 16 (A): every line that mentions ssc-service (max 30)')
h = [i for i, l in enumerate(L) if 'ssc-service' in l]; print('   %d lines' % len(h))
for i in h[:30]: print('   %7d: %s' % (i + 1, L[i][:260]))
print('== 2 log 16: where the .ks files and repos come from (max 40)')
k = [i for i, l in enumerate(L) if re.search(r'(image-configurations|\.ks\b.*(http|/repos/|copy|download|wget|cp )|^\s*repo --|repo --name|Retrieving repo|baseurl|--baseurl)', l, re.I)]
for i in k[:40]: print('   %7d: %s' % (i + 1, L[i][:260]))
def prim(base):
    try:
        hh = [x.find(M + 'location').get('href') for x in ET.fromstring(g(base + 'repodata/repomd.xml')).findall(M + 'data') if x.get('type') == 'primary'][0]
    except Exception as e: return None, str(e)
    raw = g(base + hh); raw = gzip.decompress(raw) if hh.endswith('.gz') else raw
    return ET.fromstring(raw), None
def has(base, names=('ssc-service',)):
    r, e = prim(base)
    if r is None: return 'repo not readable (%s)' % e
    out = []
    for p in r.findall(C + 'package'):
        n = p.find(C + 'name').text
        if n in names or n.startswith('ssc'):
            v = p.find(C + 'version'); out.append('%s-%s-%s' % (n, v.get('ver'), v.get('rel')))
    return ', '.join(sorted(out)) or 'NO ssc* package'
P = 'http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/'
print('== 3 which repos have ssc* packages')
for name, u in (('OBS base 20261225.1 (A/B/C)', 'http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261225.1/repos/base/armv7l/packages/'),
                ('bbs base 20261223.5', 'http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/repos/base/armv7l/packages/'),
                ('product RELEASE_20261223.7', P + 'TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/repos/product/armv7l/packages/')):
    print('   %-32s %s' % (name, has(u)))
try:
    rel = sorted(set(re.findall(r'TIZEN-26-Tizen-Lite-X24UL-RELEASE_(\d{8}\.\d+)/', g(P).decode('utf-8', 'replace'))))
    print('   product releases on the server: %d, last 6: %s' % (len(rel), rel[-6:]))
    for r in rel[-4:]:
        print('   %-32s %s' % ('product RELEASE_' + r, has(P + 'TIZEN-26-Tizen-Lite-X24UL-RELEASE_%s/repos/product/armv7l/packages/' % r)))
except Exception as e: print('   product release list not readable: %s' % e)
print('== 4 the successful O2 QB b665: artifacts index')
A = 'http://repos.vd.sec.samsung.net/priv/168.219.246.157:81/PRV/builds/b665/19766665/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261228.5/'
try:
    t = g(A).decode('utf-8', 'replace'); print('   ' + ' '.join(sorted(set(re.findall(r'href="([^"?/][^"]*)"', t)))[:40]))
    for sub in ('repos/product/armv7l/packages/', 'repos/armv7l/packages/'):
        print('   b665 %-28s %s' % (sub, has(A + sub)))
except Exception as e: print('   not readable: %s' % e)
print('X42_DONE')
PY
