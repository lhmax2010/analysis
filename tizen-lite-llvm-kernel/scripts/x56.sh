[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - <<'PY'
# x56 (read-only, ~2 min): what changed in X24UL product 20261229.5 vs 20261223.7 (and vs 20261218.8): rpms in the product repo + manifest projects
import gzip, re, urllib.request, xml.etree.ElementTree as ET
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=300).read()
C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'
P = 'http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_%s/'
def rpms(r):
    pb = P % r + 'repos/product/armv7l/packages/'
    h = [x.find(M + 'location').get('href') for x in ET.fromstring(g(pb + 'repodata/repomd.xml')).findall(M + 'data') if x.get('type') == 'primary'][0]
    raw = g(pb + h); root = ET.fromstring(gzip.decompress(raw) if h.endswith('.gz') else raw); d = {}
    for p in root.findall(C + 'package'):
        if p.find(C + 'arch').text == 'src': continue
        v = p.find(C + 'version'); d[p.find(C + 'name').text] = '%s-%s' % (v.get('ver'), v.get('rel'))
    return d
def mani(r):
    t = g(P % r + 'builddata/manifest/TIZEN-26-Tizen-Lite-X24UL-RELEASE_%s_armv7l.xml' % r).decode('utf-8', 'replace'); d = {}
    for m in re.finditer(r'<project\s+([^>]*)>', t):
        a = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1))); n = a.get('name', '?')
        d[n.split('[INT]/')[-1] if '[INT]/' in n else n] = a.get('revision', a.get('upstream', '?'))
    return d
def show(title, A, B, cap=60):
    add = sorted(set(B) - set(A)); rem = sorted(set(A) - set(B)); chg = sorted(k for k in set(A) & set(B) if A[k] != B[k])
    print('== %s: %d vs %d; added %d, removed %d, changed %d' % (title, len(A), len(B), len(add), len(rem), len(chg)))
    for lab, ks, f in (('added', add, lambda k: '%s %s' % (k, B[k])), ('removed', rem, lambda k: '%s %s' % (k, A[k])), ('changed', chg, lambda k: '%s %s -> %s' % (k, A[k], B[k]))):
        for k in ks[:cap]: print('   %-7s %s' % (lab, f(k)[:170]))
        if len(ks) > cap: print('   %-7s ... %d more' % (lab, len(ks) - cap))
R = {}
for r in ('20261218.8', '20261223.7', '20261229.5'):
    try: R[r] = (rpms(r), mani(r)); print('%s: %d binary rpms, %d manifest projects' % (r, len(R[r][0]), len(R[r][1])))
    except Exception as e: print('%s: ERROR %s' % (r, e))
if '20261223.7' in R and '20261229.5' in R:
    show('manifest projects 1223.7 -> 1229.5', R['20261223.7'][1], R['20261229.5'][1])
    show('binary rpms 1223.7 -> 1229.5', R['20261223.7'][0], R['20261229.5'][0])
if '20261218.8' in R and '20261223.7' in R:
    show('manifest projects 1218.8 -> 1223.7', R['20261218.8'][1], R['20261223.7'][1], 40)
    a = R['20261218.8'][0]; b = R['20261223.7'][0]; print('== binary rpms 1218.8 -> 1223.7: removed %s' % sorted(set(a) - set(b))[:40])
print('X56_DONE')
PY
