[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - "$(mktemp -d /tmp/x90.XXXX)" <<'PY'
# x90 (read-only check, ~5 min): new D2 image (VD_KERNEL_DEV MLGO model) against D before flashing:
# (1) utpa2k fix present; (2) full kernel .config diff D2 vs D (expected: only the MLGO model); (3) UTS strings + Makefile LDFLAGS;
# (4) product package versions that differ D2 vs D; (5) start archiving D2 images/ into the x89 store (detached).
import gzip, os, re, struct, subprocess, sys, urllib.request, xml.etree.ElementTree as ET
T = sys.argv[1]; P = 'http://repos.vd.sec.samsung.net/priv/168.219.'
IMG = [('D2', P + '236.41:81/PRV/builds/b672/19804672/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.9/'),
       ('D', P + '236.56:81/PRV/builds/b765/19799765/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.5/')]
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
cfg, pk = {}, {}
for tag, base in IMG:
    try:
        pb = base + 'repos/product/armv7l/packages/'; md = ET.fromstring(g(pb + 'repodata/repomd.xml')); loc = {x.get('type'): x.find(M + 'location').get('href') for x in md.findall(M + 'data')}
        raw = g(pb + loc['primary']); pr = ET.fromstring(gzip.decompress(raw) if loc['primary'].endswith('.gz') else raw)
        href = {p.find(C + 'name').text: (p.find(C + 'location').get('href'), p.find(C + 'version').get('ver') + '-' + p.find(C + 'version').get('rel')) for p in pr.findall(C + 'package') if p.find(C + 'arch').text == 'armv7l'}
        pk[tag] = {n: v for n, (h, v) in href.items()}
        for n in ('tztv-media-mtk-core-tv-perf', 'tztv-kernel-devel'):
            d = os.path.join(T, tag, n); os.makedirs(d, exist_ok=True); open(d + '/p.rpm', 'wb').write(g(pb + href[n][0]))
            subprocess.run('cd %s && rpm2cpio p.rpm | cpio -idmu --quiet 2>/dev/null' % d, shell=True)
        k = fsz(os.path.join(T, tag, 'tztv-media-mtk-core-tv-perf/lib/modules/linux/kernel/soc/perf/utpa2k.ko'), ('AUDIOOpen', 'CECOpen', 'SYSOpen'))
        ok = all(x in k and 'DUMMY' not in k[x] and int(k[x].split()[0]) > 64 for x in ('AUDIOOpen', 'CECOpen', 'SYSOpen'))
        kd = os.path.join(T, tag, 'tztv-kernel-devel/usr/include/kernel_header/perf')
        cfg[tag] = {l.split('=', 1)[0]: l.strip().split('=', 1)[1] for l in open(kd + '/.config', errors='replace') if l.startswith('CONFIG_') and '=' in l}
        txt = ''.join(open(os.path.join(kd, f), errors='replace').read() for f in ('include/generated/utsversion.h', 'include/generated/compile.h', 'include/generated/utsrelease.h') if os.path.exists(os.path.join(kd, f)))
        uts = dict(re.findall(r'#define\s+(UTS_VERSION|UTS_RELEASE|LINUX_COMPILE_HOST|LINUX_COMPILER)\s+"([^"]*)"', txt))
        L = open(kd + '/Makefile', errors='replace').read().split('\n') if os.path.exists(kd + '/Makefile') else []
        ld = ['l.%d: %s' % (i + 1, x.strip()[:100]) for i, x in enumerate(L) if 'LDFLAGS' in x and re.search(r'-O2|--icf', x)]
        print('== %-3s utpa2k fix %s: %s; kernel-devel %s' % (tag, 'OK' if ok else 'MISSING', k, href['tztv-kernel-devel'][1]))
        print('   %s' % uts); print('   Makefile LDFLAGS -O2/--icf: %s' % (ld or 'none'))
    except Exception as e: print('== %-3s ERROR %s' % (tag, e))
if len(cfg) == 2:
    ks = sorted(set(cfg['D2']) | set(cfg['D']))
    dif = [(x, cfg['D'].get(x, 'n'), cfg['D2'].get(x, 'n')) for x in ks if cfg['D'].get(x) != cfg['D2'].get(x)]
    print('== .config diff D -> D2: %d keys' % len(dif))
    for x, a, b in dif: print('   %-50s D=%-30s D2=%s' % (x, a[:30], b[:60]))
if len(pk) == 2:
    dv = [(n, pk['D'].get(n, '-'), pk['D2'].get(n, '-')) for n in sorted(set(pk['D']) | set(pk['D2'])) if pk['D'].get(n) != pk['D2'].get(n)]
    print('== product packages differing D -> D2: %d' % len(dv))
    for n, a, b in dv[:60]: print('   %-55s D=%-28s D2=%s' % (n, a, b))
X89 = '/home1/chengkai/vd-tree/workspace/temp/x24ul_images'
src = open(X89 + '/x89.py').read() if os.path.exists(X89 + '/x89.py') else ''
if src:
    s2 = re.sub(r"IMG = \[.*?\]\nop", "IMG = [('D2', '236.41:81/PRV/builds/b672/19804672/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.9/')]\nop", src, flags=re.S)
    open(X89 + '/x89_d2.py', 'w').write(s2)
    subprocess.Popen('nohup setsid /usr/bin/python3 %s/x89_d2.py %s >> %s/x89_d2.log 2>&1 < /dev/null &' % (X89, X89, X89), shell=True)
    print('== D2 archive started, log %s/x89_d2.log' % X89)
else: print('== x89 not found in %s: run x89 first, then x90 again' % X89)
print('X90_DONE')
PY
