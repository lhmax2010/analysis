[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - "$(mktemp -d /tmp/x81.XXXX)" <<'PY'
# x81 (read-only, ~5 min): before flashing, check each new image really carries the utpa2k fix (AUDIOOpen/CECOpen/SYSOpen = real functions,
# not 16-byte dummies) and the intended kernel config (compiler, linker, DCE, MLGO model) from tztv-kernel-devel perf .config.
import gzip, os, struct, subprocess, sys, urllib.request, xml.etree.ElementTree as ET
T = sys.argv[1]
IMG = [('A', 'http://repos.vd.sec.samsung.net/priv/168.219.236.53:81/PRV/builds/b622/19799622/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.3/'),
       ('B', 'http://repos.vd.sec.samsung.net/priv/168.219.236.43:81/PRV/builds/b684/19799684/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.2/'),
       ('C', 'http://repos.vd.sec.samsung.net/priv/168.219.246.232:81/PRV/builds/b707/19799707/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.6/'),
       ('E', 'http://repos.vd.sec.samsung.net/priv/168.219.236.45:81/PRV/builds/b729/19799729/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.4/'),
       ('D', 'http://repos.vd.sec.samsung.net/priv/168.219.236.56:81/PRV/builds/b765/19799765/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.5/'),
       ('1229.5', 'http://repos.vd.sec.samsung.net/priv/168.219.236.24:81/PRV/builds/b839/19799839/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.1/')]
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=900).read()
M = '{http://linux.duke.edu/metadata/repo}'; C = '{http://linux.duke.edu/metadata/common}'
def fsz(p, names):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    st = [i for i, s in enumerate(S) if s[1] == 2][0]; strt = S[S[st][6]][4]; out = {}; dum = set(); fn = []
    for k in range(S[st][5] // 16):
        a, v, z, info, o, sh = struct.unpack_from('<IIIBBH', d, S[st][4] + k * 16); nm = d[strt + a:d.index(b'\0', strt + a)].decode('latin1')
        if info & 15 == 2 and sh: fn.append((nm, sh, v, z)); dum |= {(sh, v)} if nm.endswith('_Open_DUMMY') else set()
    for nm, sh, v, z in fn:
        if nm in names: out[nm] = '%d B%s' % (z, ' = DUMMY' if (sh, v) in dum else '')
    return out
KEYS = ('CONFIG_CC_VERSION_TEXT', 'CONFIG_LD_VERSION', 'CONFIG_LD_IS_LLD', 'CONFIG_LD_IS_BFD', 'CONFIG_LD_DEAD_CODE_DATA_ELIMINATION', 'CONFIG_MLGO', 'CONFIG_MLGO_INLINER', 'CONFIG_MLGO_INLINER_MODEL')
for tag, base in IMG:
    try:
        pb = base + 'repos/product/armv7l/packages/'; md = ET.fromstring(g(pb + 'repodata/repomd.xml')); loc = {x.get('type'): x.find(M + 'location').get('href') for x in md.findall(M + 'data')}
        raw = g(pb + loc['primary']); pr = ET.fromstring(gzip.decompress(raw) if loc['primary'].endswith('.gz') else raw)
        href = {p.find(C + 'name').text: (p.find(C + 'location').get('href'), p.find(C + 'version').get('ver') + '-' + p.find(C + 'version').get('rel')) for p in pr.findall(C + 'package') if p.find(C + 'arch').text == 'armv7l'}
        res = {}
        for n in ('tztv-media-mtk-core-tv-perf', 'tztv-kernel-devel'):
            d = os.path.join(T, tag, n); os.makedirs(d, exist_ok=True); open(d + '/p.rpm', 'wb').write(g(pb + href[n][0]))
            subprocess.run('cd %s && rpm2cpio p.rpm | cpio -idmu --quiet 2>/dev/null' % d, shell=True)
        k = fsz(os.path.join(T, tag, 'tztv-media-mtk-core-tv-perf/lib/modules/linux/kernel/soc/perf/utpa2k.ko'), ('AUDIOOpen', 'CECOpen', 'SYSOpen'))
        cfg = os.path.join(T, tag, 'tztv-kernel-devel/usr/include/kernel_header/perf/.config')
        c = {l.split('=', 1)[0]: l.strip().split('=', 1)[1] for l in open(cfg) if '=' in l and l.startswith(KEYS)} if os.path.exists(cfg) else {}
        ok = all(x in k and 'DUMMY' not in k[x] and int(k[x].split()[0]) > 64 for x in ('AUDIOOpen', 'CECOpen', 'SYSOpen'))
        print('== %-6s utpa2k fix %s: %s; core-tv %s, kernel-devel %s' % (tag, 'OK' if ok else 'MISSING', k, href['tztv-media-mtk-core-tv-perf'][1], href['tztv-kernel-devel'][1]))
        print('   ' + '; '.join('%s=%s' % (x.replace('CONFIG_', ''), c.get(x, 'n')) for x in KEYS))
    except Exception as e: print('== %-6s ERROR %s' % (tag, e))
print('X81_DONE')
PY
