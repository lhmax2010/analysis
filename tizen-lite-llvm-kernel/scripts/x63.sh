[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && cat > /tmp/x63.sh <<'EOS'
#!/bin/bash
# x63 (read-only, ~5 min): hypothesis = in the clang build, references to the weak aliases <X>Open -> <X>_Open_DUMMY are bound to the
# DUMMY at compile time, so a registered Open callback is the dummy (returns 0, no instance). Checks: (1) where the dummies / weak aliases
# are defined and how utopia.c uses the <X>Open names; (2) in utpa2k.ko of A (clang) and MODS (GCC), every relocation that points to an
# *Open* symbol (who references the dummy vs the real function), for all utpa2k.ko variants (perf too).
P="p4 -c DEV-Toolchain-Tizen_Lite"; $P login -s >/dev/null 2>&1 || { echo "X63_STOP: p4 ticket expired: p4 -c DEV-Toolchain-Tizen_Lite login"; exit 1; }
MC='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_core_mtk/X24UL/utopia3k/mxlib/utopia_core'
echo "== 1 sources (@=14601030)"
H=$($P print -q "$MC/utopia_driver_id_private.h@=14601030"); echo "-- utopia_driver_id_private.h: $(echo "$H" | wc -l) lines; preprocessor lines:"; echo "$H" | grep -n -E '^\s*#' | head -20 | cut -c1-160
echo "-- MVOP lines:"; echo "$H" | grep -n -i mvop | cut -c1-170
echo "-- files in utopia_core that include utopia_driver_id_private.h or use _DUMMY / Open tables:"
$P files "$MC/...@=14601030" 2>/dev/null | sed 's/#.*//' | while read -r f; do t=$($P print -q "$f@=14601030" 2>/dev/null); n1=$(echo "$t" | grep -c 'utopia_driver_id_private.h'); n2=$(echo "$t" | grep -c -E '##Open|Open\)|Open,'); [ "$n1$n2" != 00 ] && echo "   ${f#"$MC/"}: includes private.h $n1, Open-table lines $n2"; done
echo "-- utopia.c lines around the Open table / setup:"; $P print -q "$MC/linux_kernel/utopia.c@=14601030" | grep -n -E 'utopia_driver_id|##Open|Open\b.*,|MVOP|RegisterToUtopia|_DUMMY' | head -40 | cut -c1-170
T=$(mktemp -d /tmp/x63.XXXX)
env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - "$T" <<'PY'
import gzip, os, re, struct, subprocess, sys, urllib.request, xml.etree.ElementTree as ET
T = sys.argv[1]
IMG = {'A_clang': 'http://repos.vd.sec.samsung.net/priv/168.219.236.62:81/PRV/builds/b101/19784101/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.6/',
       'MODS_gcc': 'http://repos.vd.sec.samsung.net/priv/168.219.246.249:81/PRV/builds/b253/19784253/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.5/'}
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=600).read()
M = '{http://linux.duke.edu/metadata/repo}'; C = '{http://linux.duke.edu/metadata/common}'; F = '{http://linux.duke.edu/metadata/filelists}'
def refs(p):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    sn = lambda o: d[S[si][4] + o:d.index(b'\0', S[si][4] + o)].decode('latin1'); names = [sn(s[0]) for s in S]
    st = [i for i, s in enumerate(S) if s[1] == 2][0]; strt = S[S[st][6]][4]; sym = []
    for k in range(S[st][5] // 16):
        a, v, z, info, o, sh = struct.unpack_from('<IIIBBH', d, S[st][4] + k * 16); sym.append((d[strt + a:d.index(b'\0', strt + a)].decode('latin1'), v, z, info & 15, info >> 4, sh))
    bysec = {}
    for nm, v, z, t, b, sh in sym:
        if nm and sh and sh < 0xff00 and t in (1, 2): bysec.setdefault(sh, []).append((v, z, nm))
    out = []
    for i, s in enumerate(S):
        if s[1] != 9: continue
        tgt = s[7]
        for k in range(s[5] // 8):
            off, info = struct.unpack_from('<II', d, s[4] + k * 8); nm = sym[info >> 8][0]
            if 'Open' not in nm: continue
            own = [x for x in bysec.get(tgt, []) if x[0] <= off < x[0] + max(x[1], 1)]
            out.append((nm, names[tgt], own[0][2] if own else '?', off - own[0][0] if own else off))
    defs = sorted(nm for nm, v, z, t, b, sh in sym if 'Open' in nm and sh and t == 2)
    return out, defs
for tag, base in IMG.items():
    pb = base + 'repos/product/armv7l/packages/'; md = ET.fromstring(g(pb + 'repodata/repomd.xml')); loc = {x.get('type'): x.find(M + 'location').get('href') for x in md.findall(M + 'data')}
    un = lambda h: (lambda r: gzip.decompress(r) if h.endswith('.gz') else r)(g(pb + h))
    fl = ET.fromstring(un(loc['filelists'])); want = {}
    for p in fl.findall(F + 'package'):
        for f in p.findall(F + 'file'):
            if f.text and f.text.endswith('/utpa2k.ko'): want.setdefault((p.get('name'), p.get('arch')), []).append(f.text)
    pr = ET.fromstring(un(loc['primary'])); href = {(p.find(C + 'name').text, p.find(C + 'arch').text): p.find(C + 'location').get('href') for p in pr.findall(C + 'package')}
    print('== 2 %s: rpms with utpa2k.ko: %s' % (tag, {k[0]: v for k, v in want.items()}))
    for (n, a), files in want.items():
        d = os.path.join(T, tag, n); os.makedirs(d, exist_ok=True); open(d + '/p.rpm', 'wb').write(g(pb + href[(n, a)]))
        subprocess.run('cd %s && rpm2cpio p.rpm | cpio -idmu --quiet 2>/dev/null' % d, shell=True)
        for f in files:
            r, defs = refs(d + f); dm = [x for x in r if '_DUMMY' in x[0]]
            print('-- %s %s: Open functions defined %d (dummies %d); relocations to *Open*: %d, to *_DUMMY: %d' % (tag, f.split('/')[-2], len(defs), len([x for x in defs if '_DUMMY' in x]), len(r), len(dm)))
            for x in [x for x in r if 'MVOP' in x[0]]: print('   MVOP ref: %s <- %s:%s+0x%x' % x)
            for x in dm[:12]: print('   DUMMY ref: %s <- %s:%s+0x%x' % x)
print('X63_DONE')
PY
EOS
chmod +x /tmp/x63.sh && bash /tmp/x63.sh
