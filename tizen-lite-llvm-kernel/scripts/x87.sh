[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - <<'PY'
# x87 (read-only, ~1 min, no big download): (1) is O2 b665 still downloadable; (2) image file sizes of all 8 images (the static "image size"
# item still missing in x85): every file under artifacts/<release>/images/ (2 levels), size from HEAD / directory listing.
import re, urllib.request
P = 'http://repos.vd.sec.samsung.net/priv/168.219.'
IMG = {'O2': P + '246.157:81/PRV/builds/b665/19766665/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261228.5/',
       'MODS': P + '246.249:81/PRV/builds/b253/19784253/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.5/',
       'A': P + '236.53:81/PRV/builds/b622/19799622/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.3/',
       'B': P + '236.43:81/PRV/builds/b684/19799684/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.2/',
       'C': P + '246.232:81/PRV/builds/b707/19799707/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.6/',
       'E': P + '236.45:81/PRV/builds/b729/19799729/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.4/',
       'D': P + '236.56:81/PRV/builds/b765/19799765/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.5/',
       '1229.5': P + '236.24:81/PRV/builds/b839/19799839/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.1/'}
op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
def ls(u):
    t = op.open(u, timeout=120).read().decode('utf-8', 'replace')
    return sorted({h for h in re.findall(r'href="([^"?#]+)"', t) if not h.startswith(('/', '..', 'http')) and h != './'})
def size(u):
    try:
        r = op.open(urllib.request.Request(u, method='HEAD'), timeout=120); return int(r.headers.get('Content-Length', -1))
    except Exception as e: return 'ERR %s' % e
for tag, base in IMG.items():
    try:
        top = ls(base + 'images/')
    except Exception as e: print('== %-6s images/ NOT AVAILABLE: %s' % (tag, e)); continue
    out = []
    for h in top:
        if h.endswith('/'):
            for f in ls(base + 'images/' + h):
                if not f.endswith('/'): out.append((h + f, size(base + 'images/' + h + f)))
        else: out.append((h, size(base + 'images/' + h)))
    print('== %-6s %d files' % (tag, len(out)))
    for f, z in out:
        if isinstance(z, int) and z > 1 << 20 or not isinstance(z, int): print('   %-90s %s' % (f, '{:,}'.format(z) if isinstance(z, int) else z))
print('X87_DONE')
PY
