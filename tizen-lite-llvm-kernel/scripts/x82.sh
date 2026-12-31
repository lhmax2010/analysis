[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - "$(ls -1dt /tmp/x81.* 2>/dev/null | head -1)" <<'PY'
# x82 (read-only, ~2 min): per image the expected kernel identity for the board step 0 (UTS_VERSION / compile host from tztv-kernel-devel perf)
# and whether the kernel link uses ld.lld -O2 (A and E have identical .config; the difference is in the top Makefile).
import glob, gzip, os, re, subprocess, sys, urllib.request, xml.etree.ElementTree as ET
T = sys.argv[1] or sys.exit('STOP: x81 download not found in /tmp (run x81 first)')
MODS = 'http://repos.vd.sec.samsung.net/priv/168.219.246.249:81/PRV/builds/b253/19784253/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.5/'
d = os.path.join(T, 'MODS', 'tztv-kernel-devel')
if not os.path.isdir(d):
    op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=900).read()
    M = '{http://linux.duke.edu/metadata/repo}'; C = '{http://linux.duke.edu/metadata/common}'; pb = MODS + 'repos/product/armv7l/packages/'
    try:
        md = ET.fromstring(g(pb + 'repodata/repomd.xml')); loc = {x.get('type'): x.find(M + 'location').get('href') for x in md.findall(M + 'data')}
        raw = g(pb + loc['primary']); pr = ET.fromstring(gzip.decompress(raw) if loc['primary'].endswith('.gz') else raw)
        h = [p.find(C + 'location').get('href') for p in pr.findall(C + 'package') if p.find(C + 'name').text == 'tztv-kernel-devel' and p.find(C + 'arch').text == 'armv7l'][0]
        os.makedirs(d); open(d + '/p.rpm', 'wb').write(g(pb + h)); subprocess.run('cd %s && rpm2cpio p.rpm | cpio -idmu --quiet 2>/dev/null' % d, shell=True)
    except Exception as e: print('MODS download failed (artifact expired?): %s' % e)
for tag in ('A', 'B', 'C', 'E', 'D', '1229.5', 'MODS'):
    k = os.path.join(T, tag, 'tztv-kernel-devel/usr/include/kernel_header/perf')
    if not os.path.isdir(k): print('== %-6s kernel-devel not found' % tag); continue
    txt = ''
    for f in ('include/generated/utsversion.h', 'include/generated/compile.h', 'include/generated/utsrelease.h'):
        if os.path.exists(os.path.join(k, f)): txt += open(os.path.join(k, f), errors='replace').read()
    uts = dict(re.findall(r'#define\s+(UTS_VERSION|UTS_RELEASE|LINUX_COMPILE_BY|LINUX_COMPILE_HOST|LINUX_COMPILER)\s+"([^"]*)"', txt))
    mk = os.path.join(k, 'Makefile'); ld = []
    if os.path.exists(mk):
        L = open(mk, errors='replace').read().split('\n')
        ld = ['l.%d: %s' % (i + 1, x.strip()[:110]) for i, x in enumerate(L) if re.search(r'LDFLAGS', x) and re.search(r'-O2|--lto-O|-O3|--icf', x)]
    print('== %-6s %s' % (tag, uts or 'no UTS strings'))
    print('   Makefile LDFLAGS with -O2/--icf: %s' % (ld or 'none'))
print('X82_DONE')
PY
