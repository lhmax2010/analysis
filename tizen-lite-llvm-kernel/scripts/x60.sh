[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && cat > /tmp/x60.sh <<'EOS'
#!/bin/bash
# x60 (read-only, ~3 min): utpa2k.ko oops on the LLVM-kernel images. For the LLVM image (arg 1 = its QB artifacts URL) and the O2 GCC image
# b665: which rpm ships utpa2k.ko, its compiler (.comment), vermagic, md5; disassembly of UtopiaOpen; how the utpa2k package builds (spec).
A=${1:-}; R='http://repos.vd.sec.samsung.net/priv/168.219.246.157:81/PRV/builds/b665/19766665/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261228.5/'
T=$(mktemp -d /tmp/x60.XXXX); OD=$(command -v llvm-objdump || ls /usr/bin/llvm-objdump-* 2>/dev/null | sort -V | tail -1); echo "work $T  objdump: ${OD:-none}"
env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - "$T" "$R" "$A" "${OD:-}" <<'PY'
import gzip, os, re, struct, subprocess, sys, hashlib, urllib.request, xml.etree.ElementTree as ET
T, REF, A, OD = sys.argv[1:5]
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=600).read()
M = '{http://linux.duke.edu/metadata/repo}'; C = '{http://linux.duke.edu/metadata/common}'; F = '{http://linux.duke.edu/metadata/filelists}'; RP = '{http://linux.duke.edu/metadata/rpm}'
def elf(p):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    nm = lambda o: d[S[si][4] + o:d.index(b'\0', S[si][4] + o)].decode('latin1'); return {nm(s[0]): d[s[4]:s[4] + s[5]] for s in S}
def look(tag, base):
    pb = base + 'repos/product/armv7l/packages/'; print('== %s: %s' % (tag, pb))
    try: md = ET.fromstring(g(pb + 'repodata/repomd.xml'))
    except Exception as e: print('   repo not readable: %s' % e); return None
    loc = {x.get('type'): x.find(M + 'location').get('href') for x in md.findall(M + 'data')}
    un = lambda h: (lambda r: gzip.decompress(r) if h.endswith('.gz') else r)(g(pb + h))
    fl = ET.fromstring(un(loc['filelists'])); hit = None
    for p in fl.findall(F + 'package'):
        fs = [f.text for f in p.findall(F + 'file') if f.text and f.text.endswith('/utpa2k.ko')]
        if fs: hit = (p.get('name'), p.find(F + 'version').get('ver'), p.find(F + 'version').get('rel'), p.get('arch'), fs[0]); break
    if not hit: print('   no rpm ships utpa2k.ko'); return None
    pr = ET.fromstring(un(loc['primary'])); pk = [p for p in pr.findall(C + 'package') if p.find(C + 'name').text == hit[0] and p.find(C + 'arch').text == hit[3]][0]
    href = pk.find(C + 'location').get('href'); srpm = pk.find(C + 'format').find(RP + 'sourcerpm').text
    d = os.path.join(T, tag); os.makedirs(d, exist_ok=True); open(d + '/p.rpm', 'wb').write(g(pb + href))
    subprocess.run('cd %s && rpm2cpio p.rpm | cpio -idmu --quiet 2>/dev/null' % d, shell=True)
    ko = d + hit[4]; s = elf(ko); data = open(ko, 'rb').read()
    cm = sorted(set(x.decode('latin1') for x in s.get('.comment', b'').split(b'\0') if x))
    mi = dict(x.decode('latin1').split('=', 1) for x in s.get('.modinfo', b'').split(b'\0') if b'=' in x)
    kos = subprocess.run('cd %s && find . -name "*.ko" | sort' % d, shell=True, capture_output=True, text=True).stdout.split()
    print('   rpm %s-%s-%s (%s), source rpm %s; %d .ko in it' % (hit[0], hit[1], hit[2], hit[3], srpm, len(kos)))
    print('   %s: %d B, md5 %s' % (hit[4], len(data), hashlib.md5(data).hexdigest()))
    print('   .comment: %s' % cm); print('   vermagic: %s; srcversion %s' % (mi.get('vermagic'), mi.get('srcversion')))
    for k in kos[:12]:
        if k.endswith('/utpa2k.ko'): continue
        c = sorted(set(x.decode('latin1') for x in elf(os.path.join(d, k)).get('.comment', b'').split(b'\0') if x)); print('      other %s: %s' % (k.split('/')[-1], c[:2]))
    return ko, srpm
r = look('O2_GCC_b665', REF); a = look('LLVM_image', A) if A.startswith('http') else print('== LLVM image URL not given (arg 1) -> only the GCC image')
if r and a: print('== utpa2k.ko identical in both images: %s' % (open(r[0], 'rb').read() == open(a[0], 'rb').read()))
for tag, x in (('LLVM_image', a), ('O2_GCC_b665', r)):
    if x and OD:
        out = subprocess.run([OD, '-d', '-r', '--triple=armv7a-linux-gnueabihf', '--disassemble-symbols=UtopiaOpen', x[0]], capture_output=True, text=True).stdout.split('\n')
        print('== %s UtopiaOpen (first 70 lines)' % tag); [print('   ' + l[:150]) for l in out if l.strip()][:0]
        for l in [l for l in out if l.strip()][:70]: print('   ' + l[:150])
print('== utpa2k package: source rpm -> P4 path -> spec build lines')
src = (a or r)[1] if (a or r) else None
if src:
    name = re.sub(r'-[^-]+-[^-]+\.src\.rpm$', '', src); print('   source package: %s' % name)
    try:
        t = g('http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/builddata/manifest/packages_vcs_TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7_armv7l.xml').decode('utf-8', 'replace')
        m = re.search(r'<package name="%s" vcs="([^"]+)"' % re.escape(name), t); vcs = m.group(1).rstrip('/') if m else None; print('   vcs: %s' % vcs)
        if vcs:
            fl = subprocess.run(['p4', '-c', 'DEV-Toolchain-Tizen_Lite', 'files', vcs.rstrip('.').rstrip('/') + '/packaging/...'], capture_output=True, text=True).stdout
            specs = [l.split('#')[0] for l in fl.split('\n') if l.split('#')[0].endswith('.spec')]; print('   specs: %s' % specs)
            for sp in specs[:2]:
                body = subprocess.run(['p4', '-c', 'DEV-Toolchain-Tizen_Lite', 'print', '-q', sp], capture_output=True, text=True).stdout.split('\n')
                for i, l in enumerate(body):
                    if re.search(r'make|CC=|LLVM|CROSS|clang|gcc|kernel_header|KDIR|\.ko|prebuilt|binary|cp -|install -', l): print('   %4d %s' % (i + 1, l[:160]))
    except Exception as e: print('   spec lookup failed: %s' % e)
print('X60_DONE')
PY
EOS
chmod +x /tmp/x60.sh && bash /tmp/x60.sh 'PASTE_LLVM_IMAGE_ARTIFACTS_URL_HERE'
