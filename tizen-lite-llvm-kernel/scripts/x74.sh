[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - "$(mktemp -d /tmp/x74.XXXX)" <<'PY'
# x74 (read-only, ~5 min): static sweep of EVERY out-of-tree + in-tree perf module of the LLVM image A (clang) vs MODS (GCC), for the two
# failure classes that stop a boot: (1) a real function replaced by a tiny stub (the utpa2k dummy class); (2) undefined symbols that neither
# the kernel nor any module exports (insmod "Unknown symbol"), beyond what the GCC image already has.
import gzip, os, re, struct, subprocess, sys, urllib.request, xml.etree.ElementTree as ET
T = sys.argv[1]
IMG = {'A_clang': 'http://repos.vd.sec.samsung.net/priv/168.219.236.62:81/PRV/builds/b101/19784101/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.6/',
       'MODS_gcc': 'http://repos.vd.sec.samsung.net/priv/168.219.246.249:81/PRV/builds/b253/19784253/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.5/'}
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=900).read()
M = '{http://linux.duke.edu/metadata/repo}'; C = '{http://linux.duke.edu/metadata/common}'; F = '{http://linux.duke.edu/metadata/filelists}'
def elf(p):
    d = open(p, 'rb').read()
    if d[:4] != b'\x7fELF': return None
    so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    st = [i for i, s in enumerate(S) if s[1] == 2]
    if not st: return None
    st = st[0]; strt = S[S[st][6]][4]; fn = {}; undef = set(); exp = set(); addr = {}
    for k in range(S[st][5] // 16):
        a, v, z, info, o, sh = struct.unpack_from('<IIIBBH', d, S[st][4] + k * 16); nm = d[strt + a:d.index(b'\0', strt + a)].decode('latin1')
        t, b = info & 15, info >> 4
        if not nm: continue
        if sh == 0 and b == 1: undef.add(nm)
        if nm.startswith('__ksymtab_') and nm != '__ksymtab_strings' and sh: exp.add(nm[10:])
        if t == 2 and sh: fn[nm] = (z, b); addr.setdefault((sh, v), []).append(nm)
    alias = {n for names in addr.values() if len(names) > 1 and any(re.search(r'(?i)dummy|empty|stub', x) for x in names) for n in names if not re.search(r'(?i)dummy|empty|stub', n)}
    return fn, undef, exp, alias
R = {}
for tag, base in IMG.items():
    pb = base + 'repos/product/armv7l/packages/'; md = ET.fromstring(g(pb + 'repodata/repomd.xml')); loc = {x.get('type'): x.find(M + 'location').get('href') for x in md.findall(M + 'data')}
    un = lambda h: (lambda r: gzip.decompress(r) if h.endswith('.gz') else r)(g(pb + h))
    fl = ET.fromstring(un(loc['filelists'])); want = {}
    for p in fl.findall(F + 'package'):
        if p.get('arch') != 'armv7l': continue
        fs = [f.text for f in p.findall(F + 'file') if f.text and f.text.endswith('.ko') and '/debug/' not in f.text and '/release/' not in f.text]
        if fs: want[p.get('name')] = fs
    pr = ET.fromstring(un(loc['primary'])); href = {p.find(C + 'name').text: p.find(C + 'location').get('href') for p in pr.findall(C + 'package') if p.find(C + 'arch').text == 'armv7l'}
    for n in ('tztv-kernel-devel',): want.setdefault(n, [])
    mods = {}; ksyms = set()
    for n, fs in sorted(want.items()):
        if n not in href: continue
        d = os.path.join(T, tag, n); os.makedirs(d, exist_ok=True); open(d + '/p.rpm', 'wb').write(g(pb + href[n]))
        subprocess.run('cd %s && rpm2cpio p.rpm | cpio -idmu --quiet 2>/dev/null' % d, shell=True)
        if n == 'tztv-kernel-devel':
            sv = d + '/usr/include/kernel_header/perf/Module.symvers'
            if os.path.exists(sv): ksyms |= {l.split('\t')[1] for l in open(sv) if l.count('\t') >= 2}
            continue
        for f in fs:
            e = elf(d + f) if os.path.exists(d + f) else None
            if e: mods[(n, os.path.basename(f))] = e
    R[tag] = (mods, ksyms); print('== %s: %d perf .ko in %d packages; kernel Module.symvers %d symbols' % (tag, len(mods), len({k[0] for k in mods}), len(ksyms)))
def unresolved(mods, ksyms):
    allexp = set(ksyms)
    for fn, undef, exp, alias in mods.values(): allexp |= exp
    return {k: sorted(u for u in v[1] if u not in allexp) for k, v in mods.items()}
(ma, ka), (mg, kg) = R['A_clang'], R['MODS_gcc']; ua, ug = unresolved(ma, ka), unresolved(mg, kg)
print('== 1 functions that became a tiny stub or a dummy alias in clang (GCC size >= 32 B, clang <= 16 B, or clang alias of a dummy/empty/stub):')
n1 = 0
for k in sorted(set(ma) & set(mg)):
    fa, fg = ma[k][0], mg[k][0]; hit = sorted(x for x in set(fa) & set(fg) if (fg[x][0] >= 32 and fa[x][0] <= 16) or (x in ma[k][3] and x not in mg[k][3]))
    if hit: n1 += len(hit); print('   %s/%s: %s' % (k[0], k[1], hit[:12]))
print('   total %d' % n1)
print('== 2 undefined symbols not exported by the kernel or any module, only in clang (vs the GCC image):')
n2 = 0
for k in sorted(ma):
    extra = sorted(set(ua.get(k, [])) - set(ug.get(k, [])))
    if extra: n2 += len(extra); print('   %s/%s: %s' % (k[0], k[1], extra[:12]))
print('   total %d' % n2)
print('== modules only in one image: clang-only %s; GCC-only %s' % (sorted('%s/%s' % k for k in set(ma) - set(mg))[:10], sorted('%s/%s' % k for k in set(mg) - set(ma))[:10]))
print('X74_DONE')
PY
