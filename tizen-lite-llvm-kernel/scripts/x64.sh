[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && cat > /tmp/x64.sh <<'EOS'
#!/bin/bash
# x64 (read-only, ~5 min): (1) which <X>Open are only the weak dummy in the clang utpa2k.ko but real in the GCC one (perf variant);
# (2) who called UtopiaOpen in the crash: map the utpa2k return addresses from the oops stack (module core base 0xbebe5000) to functions;
# (3) prebuilt objects / compiler switches in the utopia3k tree.
P="p4 -c DEV-Toolchain-Tizen_Lite"; $P login -s >/dev/null 2>&1 || { echo "X64_STOP: p4 ticket expired: p4 -c DEV-Toolchain-Tizen_Lite login"; exit 1; }
T=$(mktemp -d /tmp/x64.XXXX)
env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - "$T" "$(command -v llvm-objdump)" <<'PY'
import gzip, os, re, struct, subprocess, sys, urllib.request, xml.etree.ElementTree as ET
T, OD = sys.argv[1:3]
IMG = {'A_clang': 'http://repos.vd.sec.samsung.net/priv/168.219.236.62:81/PRV/builds/b101/19784101/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.6/',
       'MODS_gcc': 'http://repos.vd.sec.samsung.net/priv/168.219.246.249:81/PRV/builds/b253/19784253/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.5/'}
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=600).read()
M = '{http://linux.duke.edu/metadata/repo}'; C = '{http://linux.duke.edu/metadata/common}'
def syms(p):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    sn = lambda o: d[S[si][4] + o:d.index(b'\0', S[si][4] + o)].decode('latin1'); secn = [sn(s[0]) for s in S]
    st = [i for i, s in enumerate(S) if s[1] == 2][0]; strt = S[S[st][6]][4]; out = []
    for k in range(S[st][5] // 16):
        a, v, z, info, o, sh = struct.unpack_from('<IIIBBH', d, S[st][4] + k * 16)
        out.append((d[strt + a:d.index(b'\0', strt + a)].decode('latin1'), v, z, info & 15, info >> 4, secn[sh] if 0 < sh < len(secn) else sh))
    return out
K = {}
for tag, base in IMG.items():
    pb = base + 'repos/product/armv7l/packages/'; md = ET.fromstring(g(pb + 'repodata/repomd.xml')); loc = {x.get('type'): x.find(M + 'location').get('href') for x in md.findall(M + 'data')}
    raw = g(pb + loc['primary']); pr = ET.fromstring(gzip.decompress(raw) if loc['primary'].endswith('.gz') else raw)
    pk = [p for p in pr.findall(C + 'package') if p.find(C + 'name').text == 'tztv-media-mtk-core-tv-perf'][0]
    d = os.path.join(T, tag); os.makedirs(d, exist_ok=True); open(d + '/p.rpm', 'wb').write(g(pb + pk.find(C + 'location').get('href')))
    subprocess.run('cd %s && rpm2cpio p.rpm | cpio -idmu --quiet 2>/dev/null' % d, shell=True); K[tag] = d + '/lib/modules/linux/kernel/soc/perf/utpa2k.ko'
S = {t: syms(p) for t, p in K.items()}
def opens(sy):
    fn = [x for x in sy if x[3] == 2 and x[5] == '.text']; addr = {}
    for x in fn: addr.setdefault(x[1], []).append(x[0])
    o = {x[0]: x for x in fn if re.search(r'Open$', x[0]) and '_DUMMY' not in x[0]}
    real = {n for n, x in o.items() if not any('_DUMMY' in y for y in addr[x[1]])}; dumb = {n for n, x in o.items() if any('_DUMMY' in y for y in addr[x[1]])}
    return o, real, dumb
oc, rc, dc = opens(S['A_clang']); og, rg, dg = opens(S['MODS_gcc'])
print('== 1 perf utpa2k.ko: <X>Open (not *_DUMMY) defined: clang %d (real %d, = a dummy address %d); gcc %d (real %d, = dummy %d)' % (len(oc), len(rc), len(dc), len(og), len(rg), len(dg)))
print('   real in GCC but only the dummy in clang (%d): %s' % (len(rg & dc), sorted(rg & dc)))
print('   real in GCC but not defined at all in clang: %s' % sorted(rg - set(oc)))
print('   real in clang but not in GCC: %s' % sorted(rc - rg)[:20])
fn = sorted((x[1], x[2], x[0]) for x in S['A_clang'] if x[3] == 2 and x[5] == '.text')
def at(off):
    c = [f for f in fn if f[0] <= off < f[0] + max(f[1], 4)]; return ('%s+0x%x' % (c[-1][2], off - c[-1][0])) if c else '?'
uo = [x for x in S['A_clang'] if x[0] == 'UtopiaOpen' and x[3] == 2]
print('== 2 clang perf: UtopiaOpen at .text+0x%x (oops PC bebe909c = base 0xbebe5000 + 0x%x)' % (uo[0][1] if uo else -1, 0xbebe909c - 0xbebe5000))
for a in (0xbebe909c, 0xbec42064, 0xbec42028, 0xbebe8f1c, 0xbebf9224, 0xbebf1394, 0xbec42174, 0xbec42170):
    print('   0x%08x -> .text+0x%05x = %s' % (a, a - 0xbebe5000, at(a - 0xbebe5000)))
if OD:
    for a in (0xbec42064, 0xbebe8f1c):
        off = a - 0xbebe5000; f = [f for f in fn if f[0] <= off < f[0] + max(f[1], 4)]
        if not f: continue
        o = subprocess.run([OD, '-d', '-r', '--triple=armv7a-linux-gnueabihf', '--start-address=0x%x' % max(f[-1][0], off - 0x60), '--stop-address=0x%x' % (off + 8), K['A_clang']], capture_output=True, text=True).stdout.split('\n')
        print('== 3 around return address 0x%x (%s):' % (a, at(off))); [print('   ' + l[:140]) for l in o if re.match(r'^\s+[0-9a-f]+:', l) or 'R_ARM' in l]
PY
echo "== 4 prebuilt objects / compiler switches under utopia3k (@14573863)"
U='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_core_mtk/X24UL/utopia3k'
$P files "$U/...@14573863" 2>/dev/null | sed 's/#.*//' | grep -E '\.(o|a|o_shipped|a_shipped|obj|lib|ko)$' | sed "s|^$(printf '%s' "$U" | sed 's/[][\.*^$/]/\\&/g')/||" | awk '{print}' | head -40 | sed 's/^/   /'
echo "   count: $($P files "$U/...@14573863" 2>/dev/null | sed 's/#.*//' | grep -c -E '\.(o|a|o_shipped|a_shipped)$')"
$P print -q "$U/projects/build/Makefile@=14601030" | grep -n -E 'CC_IS_CLANG|clang|__clang__|_shipped|\.a\b|prebuilt|PREBUILT|LIB_|obj-\$|lib.*\.o' | head -30 | cut -c1-170 | sed 's/^/   /'
echo X64_DONE
EOS
chmod +x /tmp/x64.sh && bash /tmp/x64.sh
