[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && {
# x89: archive the images/ directory of all 8 X24UL images on this server before the QB artifacts expire.
# Runs detached (survives closing the terminal); resumable (finished files are skipped); verifies size, writes sha256.
# Order = priority: D, A, MODS, B, C, E, 1229.5, O2. Stops before a download that would leave < 20 GB free.
X89=/home1/chengkai/vd-tree/workspace/temp/x24ul_images
mkdir -p "${X89:?}" && cat > "${X89:?}/x89.py" <<'PY'
import re, os, sys, time, shutil, hashlib, urllib.request
ROOT = sys.argv[1]
P = 'http://repos.vd.sec.samsung.net/priv/168.219.'
IMG = [('D', '236.56:81/PRV/builds/b765/19799765/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.5/'),
       ('A', '236.53:81/PRV/builds/b622/19799622/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.3/'),
       ('MODS', '246.249:81/PRV/builds/b253/19784253/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.5/'),
       ('B', '236.43:81/PRV/builds/b684/19799684/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.2/'),
       ('C', '246.232:81/PRV/builds/b707/19799707/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.6/'),
       ('E', '236.45:81/PRV/builds/b729/19799729/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.4/'),
       ('1229.5', '236.24:81/PRV/builds/b839/19799839/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.1/'),
       ('O2', '246.157:81/PRV/builds/b665/19766665/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261228.5/')]
op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
def ls(u):
    t = op.open(u, timeout=120).read().decode('utf-8', 'replace')
    return sorted({h for h in re.findall(r'href="([^"?#]+)"', t) if not h.startswith(('/', '..', 'http')) and h != './'})
def head(u):
    return int(op.open(urllib.request.Request(u, method='HEAD'), timeout=120).headers.get('Content-Length', -1))
def files(base):
    out = []
    for h in ls(base + 'images/'):
        if h.endswith('/'):
            out += [h + f for f in ls(base + 'images/' + h) if not f.endswith('/')]
        else:
            out.append(h)
    return out
plan = []
for tag, rel in IMG:
    base = P + rel
    try:
        fl = [(f, head(base + 'images/' + f)) for f in files(base)]
    except Exception as e:
        print('PLAN %-6s NOT AVAILABLE: %s' % (tag, e), flush=True); continue
    print('PLAN %-6s %3d files %15s B' % (tag, len(fl), '{:,}'.format(sum(z for _, z in fl if z > 0))), flush=True)
    plan.append((tag, base, fl))
for tag, base, fl in plan:
    d = os.path.join(ROOT, tag); os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'SOURCE_URL.txt'), 'w') as w: w.write(base + 'images/\n')
    for f, z in fl:
        dst = os.path.join(d, 'images', f); os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.exists(dst) and os.path.getsize(dst) == z:
            print('SKIP %-6s %s' % (tag, f), flush=True); continue
        free = shutil.disk_usage(ROOT).free
        if free - max(z, 0) < 20 << 30:
            print('STOP_DISK before %s %s: free %s B, need %s B' % (tag, f, '{:,}'.format(free), '{:,}'.format(z)), flush=True); sys.exit(2)
        ok = False
        for att in range(1, 4):
            try:
                h = hashlib.sha256(); n = 0; t0 = time.time()
                with op.open(base + 'images/' + f, timeout=300) as r, open(dst + '.part', 'wb') as w:
                    while True:
                        b = r.read(8 << 20)
                        if not b: break
                        w.write(b); h.update(b); n += len(b)
                if z > 0 and n != z: raise IOError('size %d != %d' % (n, z))
                os.replace(dst + '.part', dst)
                with open(os.path.join(d, 'SHA256SUMS'), 'a') as w: w.write('%s  images/%s\n' % (h.hexdigest(), f))
                print('GOT  %-6s %-80s %15s B %6.0f s' % (tag, f, '{:,}'.format(n), time.time() - t0), flush=True); ok = True; break
            except Exception as e:
                print('RETRY %-6s %s attempt %d: %s' % (tag, f, att, e), flush=True); time.sleep(10)
        if not ok: print('FAIL %-6s %s' % (tag, f), flush=True)
    print('DONE_IMAGE %s' % tag, flush=True)
print('X89_DONE', flush=True)
PY
nohup setsid env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 "${X89:?}/x89.py" "${X89:?}" >> "${X89:?}/x89.log" 2>&1 < /dev/null &
echo "x89 started, pid $!, log ${X89}/x89.log"; df -h "${X89:?}" | tail -1; sleep 60; grep -E '^(PLAN|STOP|FAIL)' "${X89:?}/x89.log"; tail -3 "${X89:?}/x89.log"
echo "check later: grep -E '^(PLAN|DONE_IMAGE|STOP|FAIL|X89_DONE)' ${X89}/x89.log; tail -3 ${X89}/x89.log"
}
