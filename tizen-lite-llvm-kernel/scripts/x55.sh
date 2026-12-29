[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - <<'PY'
# x55 (read-only, ~2 min): which X24UL product snapshots really provide ssc-service / sscservice-api rpms, and which list SSC-service
import gzip, re, urllib.request, xml.etree.ElementTree as ET
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=300).read()
C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'
P = 'http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/'
rel = sorted(set(re.findall(r'TIZEN-26-Tizen-Lite-X24UL-RELEASE_(\d{8}\.\d+)/', g(P).decode('utf-8', 'replace'))), key=lambda r: (r.split('.')[0], int(r.split('.')[1])))
print('X24UL release snapshots (last 12): %s' % rel[-12:])
for r in [x for x in rel if x >= '20261218'][-12:]:
    b = P + 'TIZEN-26-Tizen-Lite-X24UL-RELEASE_%s/' % r; out = []
    try:
        pb = b + 'repos/product/armv7l/packages/'
        h = [x.find(M + 'location').get('href') for x in ET.fromstring(g(pb + 'repodata/repomd.xml')).findall(M + 'data') if x.get('type') == 'primary'][0]
        raw = g(pb + h); root = ET.fromstring(gzip.decompress(raw) if h.endswith('.gz') else raw)
        hit = sorted('%s-%s-%s' % (p.find(C + 'name').text, p.find(C + 'version').get('ver'), p.find(C + 'version').get('rel')) for p in root.findall(C + 'package') if p.find(C + 'name').text in ('ssc-service', 'sscservice-api'))
        out.append('rpms: %s' % (hit or 'NONE'))
    except Exception as e: out.append('rpms: ? %s' % e)
    try:
        idx = g(b + 'builddata/').decode('utf-8', 'replace'); ms = []
        for sd in [s for s in sorted(set(re.findall(r'href="([^"?/][^"]*/)"', idx))) if re.search(r'manifest', s)][:2]:
            li = g(b + 'builddata/' + sd).decode('utf-8', 'replace')
            for f in sorted(set(re.findall(r'href="([^"]+\.(?:xml|txt))"', li)))[:4]:
                t = g(b + 'builddata/' + sd + f).decode('utf-8', 'replace')
                ls = [re.sub(r'\s+', ' ', l.strip())[:110] for l in t.split('\n') if 'SSC-service' in l and 'SSC-service-api' not in l]
                ms.append('%s: %s' % (f, ls[:1] or 'not listed'))
        out.append('manifest: %s' % (ms or 'no manifest dir'))
    except Exception as e: out.append('manifest: ? %s' % e)
    print('-- %s  %s' % (r, ' | '.join(out)))
print('X55_DONE')
PY
