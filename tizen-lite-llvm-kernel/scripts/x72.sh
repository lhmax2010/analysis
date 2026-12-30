[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - "$(mktemp -d /tmp/x72.XXXX)" <<'PY'
# x72 (read-only, ~3 min): how much memory do the MTK core-tv modules take, and clang vs GCC: per .ko the size of the SHF_ALLOC sections
# (what the module loader allocates: text / rodata / data / bss), perf variant, A (clang) vs MODS (GCC); plus the in-tree modules for scale.
import gzip, os, struct, subprocess, sys, urllib.request, xml.etree.ElementTree as ET
T = sys.argv[1]
IMG = {'A_clang': 'http://repos.vd.sec.samsung.net/priv/168.219.236.62:81/PRV/builds/b101/19784101/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.6/',
       'MODS_gcc': 'http://repos.vd.sec.samsung.net/priv/168.219.246.249:81/PRV/builds/b253/19784253/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.5/'}
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=600).read()
M = '{http://linux.duke.edu/metadata/repo}'; C = '{http://linux.duke.edu/metadata/common}'
def alloc(p):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    nm = lambda o: d[S[si][4] + o:d.index(b'\0', S[si][4] + o)].decode('latin1'); r = {'text': 0, 'ro': 0, 'data': 0, 'bss': 0, 'init': 0}
    for s in S:
        if not s[2] & 2 or not s[5]: continue
        name = nm(s[0])
        k = 'init' if name.startswith('.init') or name.startswith('.exit') else 'bss' if s[1] == 8 else 'text' if s[2] & 4 else 'data' if s[2] & 1 else 'ro'
        r[k] += s[5]
    return r
R = {}
for tag, base in IMG.items():
    pb = base + 'repos/product/armv7l/packages/'; md = ET.fromstring(g(pb + 'repodata/repomd.xml')); loc = {x.get('type'): x.find(M + 'location').get('href') for x in md.findall(M + 'data')}
    raw = g(pb + loc['primary']); pr = ET.fromstring(gzip.decompress(raw) if loc['primary'].endswith('.gz') else raw)
    for rpm in ('tztv-media-mtk-core-tv-perf', 'tztv-kernel-perf'):
        pk = [p for p in pr.findall(C + 'package') if p.find(C + 'name').text == rpm][0]; d = os.path.join(T, tag, rpm); os.makedirs(d, exist_ok=True)
        open(d + '/p.rpm', 'wb').write(g(pb + pk.find(C + 'location').get('href'))); subprocess.run('cd %s && rpm2cpio p.rpm | cpio -idmu --quiet 2>/dev/null' % d, shell=True)
        R[(tag, rpm)] = {os.path.relpath(os.path.join(a, f), d): alloc(os.path.join(a, f)) for a, _, fs in os.walk(d) for f in fs if f.endswith('.ko')}
tot = lambda r: sum(v for k, v in r.items() if k != 'init')
for rpm, label in (('tztv-media-mtk-core-tv-perf', 'MTK core-tv modules (perf)'), ('tztv-kernel-perf', 'in-tree kernel modules (perf)')):
    a, gc = R[('A_clang', rpm)], R[('MODS_gcc', rpm)]
    ta = sum(tot(v) for v in a.values()); tg = sum(tot(v) for v in gc.values())
    print('== %s: %d .ko (clang) / %d (GCC); loaded size w/o init: clang %d B, GCC %d B, clang-GCC %+d B (%+.1f%%)' % (label, len(a), len(gc), ta, tg, ta - tg, 100.0 * (ta - tg) / tg if tg else 0))
    if rpm == 'tztv-media-mtk-core-tv-perf':
        for k in sorted(set(a) | set(gc), key=lambda k: -tot(gc.get(k, a.get(k)))):
            x, y = a.get(k), gc.get(k)
            if x and y: print('   %-22s GCC %9d (text %8d ro %8d data %7d bss %7d)  clang %9d  diff %+8d' % (k.split('/')[-1], tot(y), y['text'], y['ro'], y['data'], y['bss'], tot(x), tot(x) - tot(y)))
            else: print('   %-22s only in %s' % (k.split('/')[-1], 'clang' if x else 'GCC'))
print('X72_DONE')
PY
