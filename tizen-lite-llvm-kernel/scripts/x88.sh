[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - "$(mktemp -d /home1/chengkai/vd-tree/workspace/temp/x88.XXXX)" "$(ls -1dt /home1/chengkai/vd-tree/workspace/temp/x85.* | head -1)" <<'PY'
# x88 = x85 for O2 b665 only (others re-read from the x85 CSVs): O2 is the HQ-kernel reference for the report.
# x85 (read-only, ~20-40 min, downloads every .ko package + tztv-kernel-perf of 7 images): STATIC comparison for the benchmark report.
# Per image: rpm sizes (repo metadata), kernel uImage/zImage, every perf .ko (in-tree + out-of-tree): file size and loaded size = SHF_ALLOC
# sections without .init*/.exit* (same metric as x72/x73). Pairs: D-MODS, A-MODS (kernel effect), B-A, C-A, E-A, D-E. Full CSV in the work dir.
import csv, gzip, os, re, struct, subprocess, sys, urllib.request, xml.etree.ElementTree as ET
T = sys.argv[1]; X85 = sys.argv[2]; P = 'http://repos.vd.sec.samsung.net/priv/168.219.'
IMG = {'O2': 'http://repos.vd.sec.samsung.net/priv/168.219.246.157:81/PRV/builds/b665/19766665/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261228.5/'}
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=1800).read()
M = '{http://linux.duke.edu/metadata/repo}'; C = '{http://linux.duke.edu/metadata/common}'; F = '{http://linux.duke.edu/metadata/filelists}'
def ko_size(p):
    d = open(p, 'rb').read()
    if d[:4] != b'\x7fELF': return None
    so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    shs = S[si][4]; nm = lambda o: d[shs + o:d.index(b'\0', shs + o)].decode()
    return sum(s[5] for s in S if s[2] & 2 and not nm(s[0]).startswith(('.init', '.exit'))), len(d)
R = {}
for tag, base in IMG.items():
    pb = base + 'repos/product/armv7l/packages/'
    try:
        md = ET.fromstring(g(pb + 'repodata/repomd.xml'))
    except Exception as e: print('== %-6s ERROR (expired?) %s' % (tag, e)); continue
    loc = {x.get('type'): x.find(M + 'location').get('href') for x in md.findall(M + 'data')}
    un = lambda h: (lambda r: gzip.decompress(r) if h.endswith('.gz') else r)(g(pb + h))
    pr = ET.fromstring(un(loc['primary'])); rpm = {}; href = {}
    for p in pr.findall(C + 'package'):
        if p.find(C + 'arch').text not in ('armv7l', 'noarch'): continue
        n = p.find(C + 'name').text; rpm[n] = int(p.find(C + 'size').get('package')); href[n] = p.find(C + 'location').get('href')
    fl = ET.fromstring(un(loc['filelists'])); want = {}
    for p in fl.findall(F + 'package'):
        fs = [f.text for f in p.findall(F + 'file') if f.text and f.text.endswith('.ko') and '/debug/' not in f.text and '/release/' not in f.text]
        if fs and p.get('arch') == 'armv7l': want[p.get('name')] = fs
    want.setdefault('tztv-kernel-perf', [])
    ko = {}; kern = {}
    for n, fs in sorted(want.items()):
        if n not in href: continue
        d = os.path.join(T, tag, n); os.makedirs(d, exist_ok=True); open(d + '/p.rpm', 'wb').write(g(pb + href[n]))
        subprocess.run('cd %s && rpm2cpio p.rpm | cpio -idmu --quiet 2>/dev/null; rm -f p.rpm' % d, shell=True)
        if n == 'tztv-kernel-perf':
            for f in ('perf/uImage', 'perf/zImage'):
                if os.path.exists(os.path.join(d, f)): kern[f] = os.path.getsize(os.path.join(d, f))
            fs = [os.path.join(dp, x)[len(d):] for dp, dn, fn in os.walk(d) for x in fn if x.endswith('.ko')]
        for f in fs:
            if os.path.exists(d + f):
                s = ko_size(d + f)
                if s: ko[(n, os.path.basename(f))] = s
        subprocess.run('rm -rf "%s"' % d, shell=True)
    R[tag] = (rpm, ko, kern)
    intree = {k: v for k, v in ko.items() if k[0] == 'tztv-kernel-perf'}
    print('== %-6s rpms %d (%.1f MB); kernel %s; perf .ko %d (loaded %d B, file %d B); in-tree %d (loaded %d B)' % (tag, len(rpm), sum(rpm.values()) / 1e6,
          kern, len(ko), sum(v[0] for v in ko.values()), sum(v[1] for v in ko.values()), len(intree), sum(v[0] for v in intree.values())))
K = {}; RP = {}
for r in csv.DictReader(open(os.path.join(X85, 'ko.csv'))): K.setdefault(r['image'], {})[(r['package'], r['ko'])] = (int(r['loaded']), int(r['file']))
for r in csv.DictReader(open(os.path.join(X85, 'rpm.csv'))): RP.setdefault(r['image'], {})[r['package']] = int(r['size'])
KERN = {'MODS': {'perf/uImage': 13736576, 'perf/zImage': 6447720}, 'A': {'perf/uImage': 13455616, 'perf/zImage': 6418928}, 'D': {'perf/uImage': 13257728, 'perf/zImage': 6227984},
        'B': {'perf/uImage': 13670272, 'perf/zImage': 6537576}, 'C': {'perf/uImage': 13422848, 'perf/zImage': 6246136}, 'E': {'perf/uImage': 13422848, 'perf/zImage': 6297992}}
for t in KERN:
    if t in K: R[t] = (RP.get(t, {}), K[t], KERN[t])
with open(os.path.join(T, 'ko.csv'), 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['image', 'package', 'ko', 'loaded', 'file'])
    for tag, (rpm, ko, kern) in R.items():
        for (p, k), (a, b) in sorted(ko.items()): w.writerow([tag, p, k, a, b])
with open(os.path.join(T, 'rpm.csv'), 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['image', 'package', 'size'])
    for tag, (rpm, ko, kern) in R.items():
        for p, s in sorted(rpm.items()): w.writerow([tag, p, s])
def pair(x, y, top=20):
    if x not in R or y not in R: print('== %s vs %s: missing' % (x, y)); return
    (rx, kx, nx), (ry, ky, ny) = R[x], R[y]; com = set(kx) & set(ky)
    lx = sum(kx[k][0] for k in com); ly = sum(ky[k][0] for k in com)
    it = [k for k in com if k[0] == 'tztv-kernel-perf']; ox = [k for k in com if k[0] != 'tztv-kernel-perf']
    f = lambda ks, i, K: sum(K[k][i] for k in ks)
    print('== %s vs %s: kernel %s vs %s' % (x, y, nx, ny))
    print('   common .ko %d: loaded %d vs %d B (%+d, %+.2f%%); in-tree %d: %+d B (%+.2f%%); out-of-tree %d: %+d B (%+.2f%%); file %+d B' % (len(com), lx, ly, lx - ly,
          100.0 * (lx - ly) / ly if ly else 0, len(it), f(it, 0, kx) - f(it, 0, ky), 100.0 * (f(it, 0, kx) - f(it, 0, ky)) / max(1, f(it, 0, ky)),
          len(ox), f(ox, 0, kx) - f(ox, 0, ky), 100.0 * (f(ox, 0, kx) - f(ox, 0, ky)) / max(1, f(ox, 0, ky)), f(com, 1, kx) - f(com, 1, ky)))
    only = sorted(set(kx) - set(ky)), sorted(set(ky) - set(kx))
    if only[0] or only[1]: print('   only in %s: %s; only in %s: %s' % (x, ['%s/%s' % k for k in only[0]][:10], y, ['%s/%s' % k for k in only[1]][:10]))
    dd = sorted(com, key=lambda k: kx[k][0] - ky[k][0])
    print('   largest loaded decreases: %s' % ', '.join('%s %+d' % (k[1], kx[k][0] - ky[k][0]) for k in dd[:top] if kx[k][0] - ky[k][0] < 0))
    print('   largest loaded increases: %s' % ', '.join('%s %+d' % (k[1], kx[k][0] - ky[k][0]) for k in reversed(dd[-top:]) if kx[k][0] - ky[k][0] > 0))
    rc = set(rx) & set(ry); rd = sorted(rc, key=lambda p: rx[p] - ry[p])
    print('   rpm total %+d B over %d common packages; only in %s %d, only in %s %d' % (sum(rx[p] - ry[p] for p in rc), len(rc), x, len(set(rx) - set(ry)), y, len(set(ry) - set(rx))))
    print('   rpm largest changes: %s' % ', '.join('%s %+d' % (p, rx[p] - ry[p]) for p in (rd[:10] + rd[-10:]) if rx[p] != ry[p]))
for x, y in (('D', 'O2'), ('A', 'O2'), ('MODS', 'O2')): pair(x, y)
print('X88_DONE  (CSV: %s/ko.csv, rpm.csv)' % T)
PY
