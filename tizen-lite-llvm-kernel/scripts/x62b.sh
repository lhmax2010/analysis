[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && cat > /tmp/x62b.sh <<'EOS'
#!/bin/bash
# x62b (read-only, ~5 min): LLVM images crash in utpa2k (a Utopia module Open returns 0 without an instance); GCC images incl. MODS boot.
# (1) diffs of shelve 14601030 for the Utopia core / MVOP / build Makefile files; (2) artifacts URLs of QB 38405241 (A) and 38405505 (MODS)
# from the hub page (or args 1/2); (3) utpa2k.ko of A vs MODS: compiler markers, MVOP Open functions and UtopiaOpen disassembled.
P="p4 -c DEV-Toolchain-Tizen_Lite"; $P login -s >/dev/null 2>&1 || { echo "X62_STOP: p4 ticket expired: p4 -c DEV-Toolchain-Tizen_Lite login"; exit 1; }
MC='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_core_mtk'
echo "== 1 shelve 14601030: diffs of Utopia core / MVOP / build files"
for f in X24UL/utopia3k/projects/build/Makefile X24UL/utopia3k/mxlib/utopia_core/linux_kernel/utopia.c X24UL/utopia3k/mxlib/utopia_core/utopia_driver_id.h X24UL/utopia3k/mxlib/utopia_core/utopia_driver_id_private.h X24UL/utopia3k/mxlib/drv/mvop/drvMVOP.c X24UL/utopia3k/mxlib/hal/MT5873/dms/include/halDMS.h; do
  echo "---- $f"; r=$($P fstat -T headRev "$MC/$f@14573863" 2>/dev/null | awk '{print $3}'); $P diff2 -du "$MC/$f@14573863" "$MC/$f@=14601030" 2>/dev/null | sed 1d | head -120 | cut -c1-180; done
echo "== 2 artifacts URLs"
A=${1:-}; MO=${2:-}
for q in; do u=$(env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY curl -sk --max-time 30 "https://vdcosmos-hub.sec.samsung.net/build/$q" | grep -o 'http://repos.vd.sec.samsung.net/priv/[^"<> ]*/artifacts/TIZEN-[^"<>/ ]*/' | head -1)
  echo "   QB $q from hub: ${u:-not found}"; [ "$q" = 38405241 ] && [ -z "$A" ] && A=$u; [ "$q" = 38405505 ] && [ -z "$MO" ] && MO=$u; done
echo "   A: ${A:-NONE}   MODS: ${MO:-NONE}"
T=$(mktemp -d /tmp/x62.XXXX)
env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - "$T" "$A" "$MO" "$(command -v llvm-objdump)" <<'PY'
import gzip, os, re, struct, subprocess, sys, hashlib, urllib.request, xml.etree.ElementTree as ET
T, A, MO, OD = sys.argv[1:5]
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=600).read()
M = '{http://linux.duke.edu/metadata/repo}'; C = '{http://linux.duke.edu/metadata/common}'
def elf(p):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    nm = lambda t, o: d[t + o:d.index(b'\0', t + o)].decode('latin1'); sec = {nm(S[si][4], s[0]): s for s in S}; fun = []
    for s in S:
        if s[1] == 2:
            st = S[s[6]][4]
            for k in range(s[5] // 16):
                a, v, z, info, o, sh = struct.unpack_from('<IIIBBH', d, s[4] + k * 16)
                if info & 15 == 2: fun.append((nm(st, a), z))
    return sec, fun
def get(tag, base):
    if not base.startswith('http'): print('== 3 %s: no URL' % tag); return None
    pb = base.rstrip('/') + '/repos/product/armv7l/packages/'
    try:
        md = ET.fromstring(g(pb + 'repodata/repomd.xml')); loc = {x.get('type'): x.find(M + 'location').get('href') for x in md.findall(M + 'data')}
        raw = g(pb + loc['primary']); pr = ET.fromstring(gzip.decompress(raw) if loc['primary'].endswith('.gz') else raw)
    except Exception as e: print('== 3 %s: repo not readable %s' % (tag, e)); return None
    pk = [p for p in pr.findall(C + 'package') if p.find(C + 'name').text == 'tztv-media-mtk-core-tv' and p.find(C + 'arch').text == 'armv7l'][0]
    d = os.path.join(T, tag); os.makedirs(d, exist_ok=True); open(d + '/p.rpm', 'wb').write(g(pb + pk.find(C + 'location').get('href')))
    subprocess.run('cd %s && rpm2cpio p.rpm | cpio -idmu --quiet 2>/dev/null' % d, shell=True)
    ks = sorted(subprocess.run('cd %s && find . -name utpa2k.ko' % d, shell=True, capture_output=True, text=True).stdout.split())
    p = os.path.join(d, ([k for k in ks if '/perf/' in k] or ks)[0]); sec, fun = elf(p); data = open(p, 'rb').read()
    print('== 3 %s: %s (%d B, md5 %s); sections with llvm: %s; __gnu_mcount_nc %s' % (tag, p.split(tag + '/')[1], len(data), hashlib.md5(data).hexdigest()[:12], [x for x in sec if 'llvm' in x], b'__gnu_mcount_nc' in data))
    mv = sorted(n for n, z in fun if re.search(r'(?i)mvop', n) and re.search(r'(?i)open', n)); print('   MVOP open functions: %s' % mv)
    return p, mv
res = {t: get(t, u) for t, u in (('A_LLVM', A), ('MODS_GCC', MO))}
names = sorted(set(sum([r[1] for r in res.values() if r], [])))[:3] + ['UtopiaOpen']
for t, r in res.items():
    if not r or not OD: continue
    for fn in names:
        o = [l for l in subprocess.run([OD, '-d', '-r', '--triple=armv7a-linux-gnueabihf', '--disassemble-symbols=' + fn, r[0]], capture_output=True, text=True).stdout.split('\n') if l.strip()][2:]
        print('== 4 %s %s (%d lines, first 90)' % (t, fn, len(o))); [print('   ' + l[:130]) for l in o[:90]]
D2 = 'http://repos.vd.sec.samsung.net/priv/168.219.236.40:81/PRV/builds/b668/19787668/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.12/'
print('== 5 D2 (QB 38411159): which clang built the kernel, and was VD_KERNEL_DEV selected?')
try:
    pb = D2 + 'repos/product/armv7l/packages/'; md = ET.fromstring(g(pb + 'repodata/repomd.xml')); loc = {x.get('type'): x.find(M + 'location').get('href') for x in md.findall(M + 'data')}
    raw = g(pb + loc['primary']); pr = ET.fromstring(gzip.decompress(raw) if loc['primary'].endswith('.gz') else raw)
    pk = {p.find(C + 'name').text: p for p in pr.findall(C + 'package') if p.find(C + 'arch').text in ('armv7l', 'x86_64', 'noarch')}
    print('   product-repo compiler rpms: %s' % sorted('%s-%s-%s.%s' % (n, p.find(C + 'version').get('ver'), p.find(C + 'version').get('rel'), p.find(C + 'arch').text) for n, p in pk.items() if re.match(r'^(clang|llvm|lld|clang-accel.*|llvm-libs)$', n)))
    kd = pk.get('tztv-kernel-devel'); d = os.path.join(T, 'D2'); os.makedirs(d, exist_ok=True); open(d + '/kd.rpm', 'wb').write(g(pb + kd.find(C + 'location').get('href')))
    subprocess.run('cd %s && rpm2cpio kd.rpm | cpio -idmu --quiet 2>/dev/null' % d, shell=True)
    for v in ('perf', 'release', 'debug'):
        c = os.path.join(d, 'usr/include/kernel_header/%s/.config' % v)
        L = [l.strip() for l in open(c)] if os.path.exists(c) else []
        print('   %s .config: %s' % (v, [l for l in L if re.match(r'^(# )?CONFIG_(CC_VERSION_TEXT|MLGO|MLGO_INLINER|MLGO_INLINER_MODEL|LD_DEAD_CODE_DATA_ELIMINATION)[= ]', l)] or 'missing'))
except Exception as e: print('   D2 check failed: %s' % e)
print('X62_DONE')
PY
EOS
chmod +x /tmp/x62b.sh && bash /tmp/x62b.sh 'http://repos.vd.sec.samsung.net/priv/168.219.236.62:81/PRV/builds/b101/19784101/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.6/' 'http://repos.vd.sec.samsung.net/priv/168.219.246.249:81/PRV/builds/b253/19784253/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.5/'
