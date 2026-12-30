[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - "$(mktemp -d /tmp/x73.XXXX)" <<'PY'
# x73 (read-only, ~2 min): why the clang utpa2k.ko FILE is bigger although its loaded size is smaller: per-section sizes, perf, clang vs GCC.
import gzip, os, struct, subprocess, sys, urllib.request, xml.etree.ElementTree as ET
T = sys.argv[1]
IMG = {'clang': 'http://repos.vd.sec.samsung.net/priv/168.219.236.62:81/PRV/builds/b101/19784101/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.6/',
       'gcc': 'http://repos.vd.sec.samsung.net/priv/168.219.246.249:81/PRV/builds/b253/19784253/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.5/'}
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=600).read()
M = '{http://linux.duke.edu/metadata/repo}'; C = '{http://linux.duke.edu/metadata/common}'
def secs(p):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    nm = lambda o: d[S[si][4] + o:d.index(b'\0', S[si][4] + o)].decode('latin1'); r = {}
    for s in S:
        n_ = nm(s[0]); k = n_ if not n_.startswith('.rel.') else '.rel.* (relocations)'
        if n_.startswith('.text.') or n_.startswith('.rodata.') or n_.startswith('.data.') or n_.startswith('.bss.'): k = n_.split('.')[1] + '.* (split)'
        f = s[5] if s[1] != 8 else 0; r[k] = r.get(k, [0, bool(s[2] & 2)]); r[k][0] += f
    return r, len(d)
R = {}
for tag, base in IMG.items():
    pb = base + 'repos/product/armv7l/packages/'; md = ET.fromstring(g(pb + 'repodata/repomd.xml')); loc = {x.get('type'): x.find(M + 'location').get('href') for x in md.findall(M + 'data')}
    raw = g(pb + loc['primary']); pr = ET.fromstring(gzip.decompress(raw) if loc['primary'].endswith('.gz') else raw)
    pk = [p for p in pr.findall(C + 'package') if p.find(C + 'name').text == 'tztv-media-mtk-core-tv-perf'][0]; d = os.path.join(T, tag); os.makedirs(d, exist_ok=True)
    open(d + '/p.rpm', 'wb').write(g(pb + pk.find(C + 'location').get('href'))); subprocess.run('cd %s && rpm2cpio p.rpm | cpio -idmu --quiet 2>/dev/null' % d, shell=True)
    R[tag] = secs(d + '/lib/modules/linux/kernel/soc/perf/utpa2k.ko')
(c, fc), (gg, fg) = R['clang'], R['gcc']
print('== perf utpa2k.ko file size: clang %d B, GCC %d B, diff %+d' % (fc, fg, fc - fg))
rows = sorted(set(c) | set(gg), key=lambda k: -abs(c.get(k, [0])[0] - gg.get(k, [0])[0]))
print('   %-28s %-6s %11s %11s %10s' % ('section (file bytes)', 'loaded', 'GCC', 'clang', 'diff'))
for k in rows[:22]:
    a = c.get(k, [0, None]); b = gg.get(k, [0, None]); print('   %-28s %-6s %11d %11d %+10d' % (k[:28], 'yes' if (a[1] or b[1]) else 'no', b[0], a[0], a[0] - b[0]))
sa = sum(v[0] for v in c.values() if not v[1]); sb = sum(v[0] for v in gg.values() if not v[1])
print('   not loaded (symtab/strtab/relocations/...): GCC %d, clang %d, diff %+d' % (sb, sa, sa - sb))
print('X73_DONE')
PY
