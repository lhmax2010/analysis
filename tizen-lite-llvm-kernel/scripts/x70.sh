[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && cat > /tmp/x70.sh <<'EOS'
#!/bin/bash
# x70 (read-only, ~3 min): AUDIO/CEC code IS linked in the clang utpa2k.ko (42 prebuilts), yet AUDIOOpen/CECOpen resolve to the dummy.
# (1) symbol binding of AUDIOOpen/CECOpen/MVOPOpen in the prebuilt objects and in both .ko; (2) utopia.c: how the private header with the
# dummies is included (conditions); (3) local s108d utpa2k.ko; (4) QB build logs of mdp_core_mtk (A clang / MODS gcc): prebuilt lines, link, modpost.
G=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/gbs
S=$(ls -1d $G/s108d-20261225T054042Z/src/mdp_core_mtk 2>/dev/null | head -1); B=$S/X24UL/utopia3k
echo "== 1a prebuilt objects (perf): AUDIOOpen / CECOpen / *_Open_DUMMY"
for o in $B/projects/build/prebuilt_obj/6.12/MT5873/perf/apiAUDIO.o_shipped $B/projects/build/prebuilt_obj/6.12/MT5873/perf/apiCEC.o_shipped; do echo "   ${o##*/}: $(nm $o 2>/dev/null | grep -E ' (AUDIOOpen|CECOpen|AUDIORegisterToUtopia|CECRegisterToUtopia)$|_Open_DUMMY' | tr '\n' ';' | cut -c1-220)"; done
echo "   prebuilt objects defining any *Open (perf): $(for o in $B/projects/build/prebuilt_obj/6.12/MT5873/perf/*.o_shipped; do nm $o 2>/dev/null | grep -E ' [TtWw] [A-Za-z0-9_]*Open$' | sed "s|^|${o##*/}: |"; done | tr '\n' ';' | cut -c1-400)"
echo "== 2 utopia.c (s108d tree = shelve 14601030 content): include of the private header, and its conditions"
U=$B/mxlib/utopia_core/linux_kernel/utopia.c; grep -n -E '^\s*#\s*(if|ifdef|ifndef|elif|else|endif|include)' $U | awk -F: '$1<=200' | cut -c1-160 | sed 's/^/   /'
echo "-- utopia.c lines 120-160:"; sed -n '120,160p' $U | cut -c1-170 | sed 's/^/   /'
echo "-- where else AUDIOOpen / CECOpen appear in the tree (non-prebuilt):"; grep -rn -E '\b(AUDIOOpen|CECOpen)\b' $B --include='*.[ch]' 2>/dev/null | head -12 | cut -c1-200 | sed "s|$B/||; s/^/   /"
T=$(mktemp -d /tmp/x70.XXXX)
R=$(ls -1d $G/s108d-20261225T054042Z/GBS-ROOT/local/repos/lite/armv7l/RPMS 2>/dev/null); r=$(ls $R/tztv-media-mtk-core-tv-perf-*.rpm 2>/dev/null | head -1)
echo "== 3 local s108d rpm: ${r##*/}"; [ -n "$r" ] && (cd $T && rpm2cpio $r | cpio -idmu --quiet 2>/dev/null); K=$(find $T -name utpa2k.ko | head -1)
[ -n "$K" ] && echo "   utpa2k.ko $(stat -c %s $K) B; dummies $(nm $K | grep -c _Open_DUMMY); $(nm $K | grep -E ' (AUDIOOpen|AUDIO_Open_DUMMY|CECOpen|CEC_Open_DUMMY)$' | tr '\n' ';')"
env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - "$T" <<'PY'
import gzip, os, re, struct, subprocess, sys, urllib.request, ssl, xml.etree.ElementTree as ET
T = sys.argv[1]; ctx = ssl._create_unverified_context()
op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ctx)); g = lambda u: op.open(u, timeout=600).read()
IMG = {'A_clang': ('http://repos.vd.sec.samsung.net/priv/168.219.236.62:81/PRV/builds/b101/19784101/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.6/', 'b101/19784101'),
       'MODS_gcc': ('http://repos.vd.sec.samsung.net/priv/168.219.246.249:81/PRV/builds/b253/19784253/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.5/', 'b253/19784253')}
M = '{http://linux.duke.edu/metadata/repo}'; C = '{http://linux.duke.edu/metadata/common}'
def syms(p, names):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    sn = lambda o: d[S[si][4] + o:d.index(b'\0', S[si][4] + o)].decode('latin1'); secn = [sn(s[0]) for s in S]
    st = [i for i, s in enumerate(S) if s[1] == 2][0]; strt = S[S[st][6]][4]; out = []; byaddr = {}
    for k in range(S[st][5] // 16):
        a, v, z, info, o, sh = struct.unpack_from('<IIIBBH', d, S[st][4] + k * 16); nm = d[strt + a:d.index(b'\0', strt + a)].decode('latin1')
        if info & 15 == 2: byaddr.setdefault((sh, v), []).append(nm)
        if nm in names: out.append((nm, {0: 'LOCAL', 1: 'GLOBAL', 2: 'WEAK'}.get(info >> 4, info >> 4), v, z, secn[sh] if 0 < sh < len(secn) else sh, (sh, v)))
    return [(a, b, '0x%x' % c, z, e, [x for x in byaddr.get(f, []) if x != a]) for a, b, c, z, e, f in out]
for tag, (base, bm) in IMG.items():
    pb = base + 'repos/product/armv7l/packages/'; md = ET.fromstring(g(pb + 'repodata/repomd.xml')); loc = {x.get('type'): x.find(M + 'location').get('href') for x in md.findall(M + 'data')}
    raw = g(pb + loc['primary']); pr = ET.fromstring(gzip.decompress(raw) if loc['primary'].endswith('.gz') else raw)
    pk = [p for p in pr.findall(C + 'package') if p.find(C + 'name').text == 'tztv-media-mtk-core-tv-perf'][0]
    d = os.path.join(T, tag); os.makedirs(d, exist_ok=True); open(d + '/p.rpm', 'wb').write(g(pb + pk.find(C + 'location').get('href')))
    subprocess.run('cd %s && rpm2cpio p.rpm | cpio -idmu --quiet 2>/dev/null' % d, shell=True)
    print('== 1b %s perf utpa2k.ko symbols:' % tag)
    for x in syms(d + '/lib/modules/linux/kernel/soc/perf/utpa2k.ko', {'AUDIOOpen', 'CECOpen', 'MVOPOpen', 'AUDIO_Open_DUMMY', 'CEC_Open_DUMMY', 'AUDIORegisterToUtopia', 'CECRegisterToUtopia'}):
        print('   %-22s %-6s value %s size %d sec %s  same address: %s' % x)
    v = pk.find(C + 'version'); lu = 'https://vdcosmos-bm.sec.samsung.net/publish/cosmos/Build_Report/bm/RBS/%s/html/Build_Report_armv7l/logs/success/tztv-media-mtk-core-tv-%s-%s/log.txt' % (bm, v.get('ver'), v.get('rel'))
    print('== 4 %s QB build log: %s' % (tag, lu))
    try:
        t = g(lu).decode('utf-8', 'replace').split('\n'); print('   %d lines' % len(t))
        pat = re.compile(r'Add prebuilt obj : "perf"|Kernel build mode|LLVM=1|CC=clang|LD \[M\].*utpa2k\.ko|modpost.*utpa2k\.ko|error:|warning: .*alias|weak')
        hit = [l[:220] for l in t if pat.search(l)]; seen = set()
        for l in hit:
            k = re.sub(r'^\[ *[0-9]+s\] ', '', l)
            if k not in seen: seen.add(k); print('      ' + l)
            if len(seen) >= 18: break
        so = [l for l in t if 'utpa2k-system-objs=' in l]
        for l in so[:3]: w = l.split(); print('   utpa2k-system-objs: %d words, prebuilt %d' % (len(w), sum('prebuilt_obj' in x for x in w)))
    except Exception as e: print('   log not readable: %s' % e)
PY
echo X70_DONE
EOS
chmod +x /tmp/x70.sh && bash /tmp/x70.sh
