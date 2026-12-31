[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - "$(ls -1dt /home1/chengkai/vd-tree/workspace/temp/x83.* 2>/dev/null | head -1)" "$(ls -1dt /tmp/x81.* 2>/dev/null | head -1)" <<'PY'
# x83c (read-only, ~1 min, no download): D vs E (E = D without DCE). x83b skipped tztv-kernel-perf's lib/modules/perf/6.12.60/kernel/vmlinux
# (4 MB) because it has no symbol names -> use it for the section table; take symbols from System.map (kernel-devel / tztv-kernel-perf).
import os, re, struct, sys
T, X81 = sys.argv[1:3]
if not T: sys.exit('STOP: x83 work dir not found')
def sec(p):
    d = open(p, 'rb').read()
    if d[:4] != b'\x7fELF': return None, 'not ELF (magic %r)' % d[:6]
    so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    shs = S[si][4]; nm = lambda o: d[shs + o:d.index(b'\0', shs + o)].decode()
    has_sym = any(s[1] == 2 for s in S)
    return {nm(s[0]): s[5] for s in S if s[2] & 2}, 'ELF, %d sections, symtab %s' % (n, 'yes' if has_sym else 'no')
def smap(tag):
    c = []
    for base in (os.path.join(T, tag), os.path.join(X81, tag) if X81 else ''):
        if not base or not os.path.isdir(base): continue
        for dp, dn, fn in os.walk(base):
            for f in fn:
                if f.startswith('System.map'): c.append(os.path.join(dp, f))
    c = [x for x in c if '/perf' in x] or c
    if not c: return None, None
    s = {}
    for l in open(c[0], errors='replace'):
        p = l.split()
        if len(p) >= 3: s[p[2]] = (int(p[0], 16), p[1])
    return s, c[0]
V, M = {}, {}
for tag in ('D', 'E'):
    vm = os.path.join(T, tag, 'tztv-kernel-perf/lib/modules/perf/6.12.60/kernel/vmlinux')
    V[tag], info = sec(vm) if os.path.exists(vm) else (None, 'missing')
    M[tag], src = smap(tag)
    print('== %s vmlinux: %s; System.map: %s (%s symbols)' % (tag, info, src, len(M[tag]) if M[tag] else 0))
if V['D'] and V['E']:
    print('== 1 ALLOC sections differing (D - E) or present in only one')
    for s in sorted(set(V['D']) | set(V['E'])):
        a, b = V['D'].get(s), V['E'].get(s)
        if a != b: print('   %-34s D %10s  E %10s  %s' % (s, a, b, '' if a is None or b is None else '%+d' % (a - b)))
if M['D'] and M['E']:
    yd, ye = M['D'], M['E']
    CAT = [('initcall', r'^__initcall_'), ('setup', r'^__setup_'), ('param', r'^__param_'), ('ksymtab', r'^__ksymtab_'), ('kstrtab', r'^__kstrtab_'),
           ('of/early tables', r'^__(of_table|earlycon|irqchip_of|clk_of|timer_of|reservedmem_of|cpu_method_of)_'), ('exitcall', r'^__exitcall_'),
           ('tracepoint', r'^__tracepoint_'), ('*_start/_end markers', r'^__(start|stop)_|_start$|_end$')]
    print('== 2 linker-table symbols: D / E, in E but missing in D')
    for name, rx in CAT:
        a = {s for s in yd if re.search(rx, s)}; b = {s for s in ye if re.search(rx, s)}; miss = sorted(b - a)
        print('   %-22s D %6d  E %6d  missing in D %d%s' % (name, len(a), len(b), len(miss), (': ' + ', '.join(miss[:60])) if miss else ''))
    t = {'T', 't', 'W', 'w'}; fd = {s for s, v in yd.items() if v[1] in t}; fe = {s for s, v in ye.items() if v[1] in t}; gone = sorted(fe - fd)
    print('== 3 text symbols in E not in D: %d; first 150: %s' % (len(gone), ', '.join(gone[:150])))
    dd = {s for s, v in yd.items() if v[1] in 'DdBbRr'}; de = {s for s, v in ye.items() if v[1] in 'DdBbRr'}; dgone = sorted(de - dd)
    print('== 4 data symbols in E not in D: %d; first 150: %s' % (len(dgone), ', '.join(dgone[:150])))
    kw = re.compile(r'(?i)(net|sock|tcp|udp|inet|ipv6|tls|crypto|cipher|aes|sha|hmac|x509|pkcs|key|cert|random|rng|ntp|rtc|time|bpf|sec|audit|cgroup|ns_)')
    print('== 5 gone symbols matching net/crypto/security/time keywords: %s' % ', '.join([s for s in gone + dgone if kw.search(s)][:120]))
print('X83C_DONE')
PY
