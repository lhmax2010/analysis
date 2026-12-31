[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - "$(ls -1dt /home1/chengkai/vd-tree/workspace/temp/x83.* 2>/dev/null | head -1)" <<'PY'
# x83b = x83 with a fixed vmlinux finder (x83 found no file named vmlinux*: scan every ELF / .gz / .xz for start_kernel + linux_banner).
# x83 (read-only, ~10-20 min, downloads kernel debuginfo): what DCE removed in the D kernel. D = E + LD_DEAD_CODE_DATA_ELIMINATION (+ KEEP
# fixes); both ld.lld -O2, same sources. Compare D vs E vmlinux: ALLOC section sizes, linker-table symbols (initcalls, __setup, params,
# ksymtab, of/early tables) and functions present in E but gone in D. A dropped table entry = a real functional loss (UNVERIFIED until seen).
import gzip, os, re, struct, subprocess, sys, urllib.request, xml.etree.ElementTree as ET
T = sys.argv[1] or sys.exit('STOP: x83 work dir not found (run x83 first)')
IMG = {'E': 'http://repos.vd.sec.samsung.net/priv/168.219.236.45:81/PRV/builds/b729/19799729/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.4/',
       'D': 'http://repos.vd.sec.samsung.net/priv/168.219.236.56:81/PRV/builds/b765/19799765/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.5/'}
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=1800).read()
M = '{http://linux.duke.edu/metadata/repo}'; C = '{http://linux.duke.edu/metadata/common}'
def repo(u):
    md = ET.fromstring(g(u + 'repodata/repomd.xml')); loc = {x.get('type'): x.find(M + 'location').get('href') for x in md.findall(M + 'data')}
    raw = g(u + loc['primary']); pr = ET.fromstring(gzip.decompress(raw) if loc['primary'].endswith('.gz') else raw)
    return {p.find(C + 'name').text: p.find(C + 'location').get('href') for p in pr.findall(C + 'package')}
import lzma
def find_vm(d):
    big = []
    for dp, dn, fn in os.walk(d):
        for f in fn:
            p = os.path.join(dp, f)
            try: z = os.path.getsize(p)
            except OSError: continue
            if z > 4 << 20: big.append((z, p))
    big.sort(reverse=True); print('   largest files: %s' % [(p[len(d):], z >> 20) for z, p in big[:8]])
    for z, p in big:
        data = open(p, 'rb').read()
        if data[:2] == b'\x1f\x8b': data = gzip.decompress(data)
        elif data[:6] == b'\xfd7zXZ\x00': data = lzma.decompress(data)
        if data[:4] != b'\x7fELF' or b'start_kernel' not in data or b'linux_banner' not in data: continue
        out = p + '.elf' if not open(p, 'rb').read(4) == b'\x7fELF' else p
        if out != p: open(out, 'wb').write(data)
        return out
    return None
VM = {}
for tag, base in IMG.items():
    got = None
    for sub, names in (('repos/product/armv7l/debug/', ('tztv-kernel-perf-debuginfo', 'tztv-kernel-debuginfo')), ('repos/product/armv7l/packages/', ('tztv-kernel-perf',))):
        r = None
        for n in names:
            d = os.path.join(T, tag, n)
            if not os.path.isdir(d):
                r = r or repo(base + sub); os.makedirs(d, exist_ok=True); open(d + '/p.rpm', 'wb').write(g(base + sub + r[n]))
                subprocess.run('cd %s && rpm2cpio p.rpm | cpio -idmu --quiet 2>/dev/null; rm -f p.rpm' % d, shell=True)
            print('== %s %s' % (tag, n)); got = find_vm(d); print('   vmlinux: %s' % (got[len(d):] if got else 'none'))
            if got: break
        if got: break
    VM[tag] = got
if not (VM.get('D') and VM.get('E')): sys.exit('STOP: no vmlinux for D and E (largest files printed above)')
def elf(p):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    shs = S[si][4]; nm = lambda o: d[shs + o:d.index(b'\0', shs + o)].decode()
    secs = {nm(s[0]): (s[5], s[2]) for s in S if s[2] & 2}; st = [i for i, s in enumerate(S) if s[1] == 2][0]; strt = S[S[st][6]][4]; syms = {}
    for k in range(S[st][5] // 16):
        a, v, z, info, o, sh = struct.unpack_from('<IIIBBH', d, S[st][4] + k * 16)
        if not sh or sh >= n: continue
        s = d[strt + a:d.index(b'\0', strt + a)].decode('latin1')
        if s and not s.startswith(('$a', '$d', '$t')): syms[s] = (info & 15, z, nm(S[sh][0]))
    return secs, syms
(sd, yd), (se, ye) = elf(VM['D']), elf(VM['E'])
print('== 1 ALLOC sections: present in E but not in D, or different size (D - E)')
for s in sorted(set(sd) | set(se)):
    a, b = sd.get(s, (None,))[0], se.get(s, (None,))[0]
    if a != b: print('   %-34s D %10s  E %10s  %s' % (s, a, b, '' if a is None or b is None else '%+d' % (a - b)))
CAT = [('initcall', r'^__initcall_'), ('setup', r'^__setup_'), ('param', r'^__param_'), ('ksymtab', r'^__ksymtab_'), ('of/early tables', r'^__(of_table|earlycon|irqchip_of|clk_of|timer_of|reservedmem_of|cpu_method_of)_'),
       ('exitcall', r'^__exitcall_'), ('tracepoint', r'^__tracepoint_'), ('kunit/other __', r'^__UNIQUE_ID_')]
print('== 2 linker-table symbols: count D / E, names in E missing in D')
for name, rx in CAT:
    a = {s for s in yd if re.match(rx, s)}; b = {s for s in ye if re.match(rx, s)}; miss = sorted(b - a)
    print('   %-16s D %6d  E %6d  missing in D %d%s' % (name, len(a), len(b), len(miss), (': ' + ', '.join(miss[:40])) if miss and name != 'kunit/other __' else ''))
fd = {s for s, v in yd.items() if v[0] == 2}; fe = {s: v for s, v in ye.items() if v[0] == 2}; gone = sorted((s for s in fe if s not in fd), key=lambda s: -fe[s][1])
print('== 3 functions in E not in D: %d (sum %d B); largest 60:' % (len(gone), sum(fe[s][1] for s in gone)))
print('   ' + ', '.join('%s(%d)' % (s, fe[s][1]) for s in gone[:60]))
od = {s for s, v in yd.items() if v[0] == 1}; oe = {s: v for s, v in ye.items() if v[0] == 1}; ogone = sorted((s for s in oe if s not in od), key=lambda s: -oe[s][1])
print('== 4 objects in E not in D: %d (sum %d B); largest 60:' % (len(ogone), sum(oe[s][1] for s in ogone)))
print('   ' + ', '.join('%s(%d,%s)' % (s, oe[s][1], oe[s][2]) for s in ogone[:60]))
kw = re.compile(r'(?i)(net|sock|tcp|udp|inet|ipv6|tls|crypto|cipher|aes|sha|hmac|x509|pkcs|key|cert|random|rng|time|ntp|rtc)')
print('== 5 gone functions matching net/crypto/time keywords (first 80): %s' % ', '.join([s for s in gone if kw.search(s)][:80]))
print('X83_DONE  (work dir %s; delete after review)' % T)
PY
