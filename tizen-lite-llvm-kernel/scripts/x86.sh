[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - "$(ls -1dt /tmp/x74.* 2>/dev/null | head -1)" <<'PY'
# x86 (read-only, seconds, uses the x74 download of A (clang) and MODS (GCC)): "hid_samsung: Unknown symbol hid_is_usb (err -2)" seen at
# ~4-5 s on both LLVM images (A, D). Is it GCC too? Who exports hid_is_usb, what does hid-samsung depend on, how is it loaded.
import glob, os, re, struct, sys
T = sys.argv[1] or sys.exit('STOP: x74 download not found in /tmp')
def elf(p):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    shs = S[si][4]; nm = lambda o: d[shs + o:d.index(b'\0', shs + o)].decode()
    st = [i for i, s in enumerate(S) if s[1] == 2][0]; strt = S[S[st][6]][4]; und = set(); exp = set()
    for k in range(S[st][5] // 16):
        a, v, z, info, o, sh = struct.unpack_from('<IIIBBH', d, S[st][4] + k * 16); s = d[strt + a:d.index(b'\0', strt + a)].decode('latin1')
        if sh == 0 and s and info >> 4 == 1: und.add(s)
        if s.startswith('__ksymtab_') and sh: exp.add(s[10:])
    mi = [x for s in S if nm(s[0]) == '.modinfo' for x in d[s[4]:s[4] + s[5]].split(b'\0') if x]
    return und, exp, [x.decode('latin1') for x in mi if x.startswith((b'depends=', b'vermagic=', b'name='))]
for tag in ('MODS_gcc', 'A_clang'):
    base = os.path.join(T, tag); print('== %s' % tag)
    hs = [p for p in glob.glob(base + '/**/hid-samsung.ko', recursive=True) + glob.glob(base + '/**/hid_samsung.ko', recursive=True) if '/debug/' not in p and '/release/' not in p]
    for p in hs:
        u, e, mi = elf(p); print('   %s: needs hid_is_usb %s; %s' % (p[len(base):], 'hid_is_usb' in u, mi))
    ex = [p[len(base):] for p in glob.glob(base + '/**/*.ko', recursive=True) if '/debug/' not in p and '/release/' not in p and 'hid_is_usb' in elf(p)[1]]
    print('   modules exporting hid_is_usb: %s' % ex)
    for sv in glob.glob(base + '/**/kernel_header/perf/Module.symvers', recursive=True):
        print('   kernel Module.symvers has hid_is_usb: %s' % any('\thid_is_usb\t' in l for l in open(sv)))
    for md in glob.glob(base + '/**/modules.dep', recursive=True):
        if '/debug/' in md or '/release/' in md: continue
        for l in open(md):
            if re.search(r'hid[-_]samsung\.ko', l): print('   %s: %s' % (md[len(base):], l.strip()[:200]))
    for f in glob.glob(base + '/**/modules-load.d/*', recursive=True) + glob.glob(base + '/**/modprobe.d/*', recursive=True):
        try: t = open(f, errors='replace').read()
        except Exception: continue
        if re.search(r'hid[-_]samsung|usbhid', t): print('   %s: %s' % (f[len(base):], ' | '.join(x for x in t.split('\n') if re.search(r'hid', x))[:200]))
print('X86_DONE')
PY
