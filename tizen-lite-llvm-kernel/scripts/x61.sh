[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && cat > /tmp/x61.sh <<'EOS'
#!/bin/bash
# x61 (read-only, ~4 min): utpa2k crash = a module Open callback returns 0 without setting the instance. Ships in mdp_core_mtk
# (tztv-media-mtk-core-tv), which carries OUR shelve 14601030. (1) files and diff of shelve 14601030, MVOP-related parts first;
# (2) utpa2k.ko in the LLVM image and the MODS image (args 1, 2 = QB artifacts URLs): compiler markers, UtopiaOpen, md5 vs b665.
A=${1:-}; MO=${2:-}; R='http://repos.vd.sec.samsung.net/priv/168.219.246.157:81/PRV/builds/b665/19766665/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261228.5/'
P="p4 -c DEV-Toolchain-Tizen_Lite"; $P login -s >/dev/null 2>&1 || { echo "X61_STOP: p4 ticket expired: p4 -c DEV-Toolchain-Tizen_Lite login"; exit 1; }
MC='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_core_mtk'
echo "== 1 shelve 14601030 (mdp_core_mtk)"; $P describe -s -S 14601030 | sed -n '1,6p' | cut -c1-200
$P describe -s -S 14601030 | sed -n 's/^\.\.\. \(\/\/[^#]*\)#\([0-9]*\) \(.*\)/\1 #\2 \3/p' | sed "s#^$(printf '%s' "$MC" | sed 's/[][\.*^$/]/\\&/g')/##" | sed 's/^/   /'
echo "-- files of shelve 14601030 or package mdp_core_mtk@14573863 that mention MVOP"
$P describe -s -S 14601030 | sed -n 's/^\.\.\. \(\/\/[^#]*\)#.*/\1/p' | while read -r f; do n=$($P print -q "$f@=14601030" 2>/dev/null | grep -c -i mvop); [ "$n" != 0 ] && echo "   $n MVOP lines: ${f#"$MC/"}"; done
echo "-- diff of shelve 14601030 vs its base (first 400 lines)"; $P describe -S -du 14601030 2>/dev/null | sed -n '/^==== /,$p' | head -400 | cut -c1-200
T=$(mktemp -d /tmp/x61.XXXX); OD=$(command -v llvm-objdump)
env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - "$T" "$R" "$A" "$MO" "$OD" <<'PY'
import gzip, os, re, struct, subprocess, sys, hashlib, urllib.request, xml.etree.ElementTree as ET
T, REF, A, MO, OD = sys.argv[1:6]
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=600).read()
M = '{http://linux.duke.edu/metadata/repo}'; C = '{http://linux.duke.edu/metadata/common}'; F = '{http://linux.duke.edu/metadata/filelists}'
def secs(p):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    nm = lambda o: d[S[si][4] + o:d.index(b'\0', S[si][4] + o)].decode('latin1'); return {nm(s[0]): d[s[4]:s[4] + s[5]] for s in S}
def get(tag, base):
    pb = base.rstrip('/') + '/repos/product/armv7l/packages/'; print('== 2 %s: %s' % (tag, pb))
    try: md = ET.fromstring(g(pb + 'repodata/repomd.xml'))
    except Exception as e: print('   repo not readable: %s' % e); return None
    loc = {x.get('type'): x.find(M + 'location').get('href') for x in md.findall(M + 'data')}; un = lambda h: (lambda r: gzip.decompress(r) if h.endswith('.gz') else r)(g(pb + h))
    pr = ET.fromstring(un(loc['primary'])); pk = [p for p in pr.findall(C + 'package') if p.find(C + 'name').text == 'tztv-media-mtk-core-tv' and p.find(C + 'arch').text == 'armv7l']
    if not pk: print('   no tztv-media-mtk-core-tv'); return None
    v = pk[0].find(C + 'version'); href = pk[0].find(C + 'location').get('href'); d = os.path.join(T, tag); os.makedirs(d, exist_ok=True)
    open(d + '/p.rpm', 'wb').write(g(pb + href)); subprocess.run('cd %s && rpm2cpio p.rpm | cpio -idmu --quiet 2>/dev/null' % d, shell=True)
    kos = sorted(subprocess.run('cd %s && find . -name utpa2k.ko' % d, shell=True, capture_output=True, text=True).stdout.split())
    print('   rpm tztv-media-mtk-core-tv-%s-%s; utpa2k.ko: %s' % (v.get('ver'), v.get('rel'), kos)); out = {}
    for k in kos:
        p = os.path.join(d, k); s = secs(p); data = open(p, 'rb').read()
        mi = dict(x.decode('latin1').split('=', 1) for x in s.get('.modinfo', b'').split(b'\0') if b'=' in x)
        print('   %s: %d B md5 %s vermagic %s' % (k, len(data), hashlib.md5(data).hexdigest()[:12], mi.get('vermagic')))
        print('      compiler markers: llvm sections %s, .comment %s, __gnu_mcount_nc %s' % ([x for x in s if 'llvm' in x][:4], [x.decode('latin1') for x in s.get('.comment', b'').split(b'\0') if x][:2], b'__gnu_mcount_nc' in data))
        out[k.split('/')[-2]] = p
    return out
res = {'b665': get('O2_GCC_b665', REF)}
for tag, u in (('LLVM_image', A), ('MODS', MO)):
    res[tag] = get(tag, u) if u.startswith('http') else print('== 2 %s: URL not given' % tag)
for tag in ('LLVM_image', 'MODS'):
    x = res.get(tag)
    if not x: continue
    for var, p in sorted(x.items()):
        b = (res['b665'] or {}).get(var)
        if b: print('== %s %s utpa2k.ko identical to b665: %s' % (tag, var, open(p, 'rb').read() == open(b, 'rb').read()))
    p = x.get('perf') or list(x.values())[0]
    if OD:
        o = [l for l in subprocess.run([OD, '-d', '-r', '--triple=armv7a-linux-gnueabihf', '--disassemble-symbols=UtopiaOpen', p], capture_output=True, text=True).stdout.split('\n') if l.strip()]
        print('== %s UtopiaOpen (%s, first 45 lines)' % (tag, p.split('/')[-2])); [print('   ' + l[:140]) for l in o[2:47]]
print('X61_DONE')
PY
EOS
chmod +x /tmp/x61.sh && bash /tmp/x61.sh 'PASTE_A_IMAGE_ARTIFACTS_URL' 'PASTE_MODS_IMAGE_ARTIFACTS_URL'
