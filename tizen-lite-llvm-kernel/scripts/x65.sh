[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && cat > /tmp/x65.sh <<'EOS'
#!/bin/bash
# x65 (read-only, ~5 min): why the vendor prebuilt objects (prebuilt_obj/<KNL_VERSION>/<chip>/<mode>/*.o_shipped: AUDIO, CEC, SYS, ...) are
# linked into utpa2k.ko with GCC but not with clang. (1) prebuilt_obj dirs; (2) Makefile/Kbuild logic that selects them; (3) the QB build
# logs of tztv-media-mtk-core-tv in A (clang) and MODS (GCC): build mode, shipped objects, warnings; (4) functions in GCC .ko missing in clang.
P="p4 -c DEV-Toolchain-Tizen_Lite"; $P login -s >/dev/null 2>&1 || { echo "X65_STOP: p4 ticket expired: p4 -c DEV-Toolchain-Tizen_Lite login"; exit 1; }
U='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_core_mtk/X24UL/utopia3k'
UE=$(printf '%s' "$U" | sed 's/[][\.*^$/]/\\&/g')
echo "== 1 prebuilt_obj directories (files per dir)"
$P files "$U/projects/build/prebuilt_obj/...@14573863" 2>/dev/null | sed 's/#.*//' | sed "s|^$UE/projects/build/prebuilt_obj/||" | awk -F/ '{print $1"/"$2"/"$3}' | sort | uniq -c | sed 's/^/   /'
echo "== 2 build logic that mentions prebuilt_obj / o_shipped / KNL_VERSION / kernel_build_mode / compiler (@=14601030)"
for f in $($P files "$U/...@14573863" 2>/dev/null | sed 's/#.*//' | grep -E '/(Makefile[^/]*|Kbuild[^/]*|[^/]*\.mk)$' | grep -v prebuilt_obj); do
  t=$($P print -q "$f@=14601030" 2>/dev/null || $P print -q "$f@14573863"); h=$(echo "$t" | grep -n -E 'prebuilt_obj|o_shipped|KNL_VERSION *[:?]?=|kernel_build_mode *[:?]?=|CC_IS_CLANG|CC_IS_GCC|\bLLVM\b|clang|gcc --version|CROSS_COMPILE.*gcc|\$\(CC\).*version' | head -25)
  [ -n "$h" ] && { echo "---- ${f#"$U/"}"; echo "$h" | cut -c1-180 | sed 's/^/   /'; }; done
T=$(mktemp -d /tmp/x65.XXXX)
env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - "$T" <<'PY'
import gzip, os, re, struct, subprocess, sys, urllib.request, xml.etree.ElementTree as ET
T = sys.argv[1]
IMG = {'A_clang': 'http://repos.vd.sec.samsung.net/priv/168.219.236.62:81/PRV/builds/b101/19784101/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.6/',
       'MODS_gcc': 'http://repos.vd.sec.samsung.net/priv/168.219.246.249:81/PRV/builds/b253/19784253/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.5/'}
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=600).read()
gs = lambda u: g(u).decode('utf-8', 'replace'); M = '{http://linux.duke.edu/metadata/repo}'; C = '{http://linux.duke.edu/metadata/common}'
def ls(u):
    try: return sorted(set(re.findall(r'href="([^"?][^"]*)"', gs(u))) - {'../'})
    except Exception as e: return ['ERR %s' % e]
def find_log(base):
    out = []; stack = [base + 'builddata/']
    for _ in range(60):
        if not stack: break
        u = stack.pop(0)
        for e in ls(u):
            if e.startswith('ERR') or e.startswith('/') or e.startswith('http'): continue
            if e.endswith('/') and u.count('/') - base.count('/') < 5: stack.append(u + e)
            elif re.search(r'(mdp_core_mtk|media-mtk-core-tv)', e): out.append(u + e)
    return out
def fnset(p):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    st = [i for i, s in enumerate(S) if s[1] == 2][0]; strt = S[S[st][6]][4]; out = set()
    for k in range(S[st][5] // 16):
        a, v, z, info, o, sh = struct.unpack_from('<IIIBBH', d, S[st][4] + k * 16)
        if info & 15 == 2 and sh: out.add(d[strt + a:d.index(b'\0', strt + a)].decode('latin1'))
    return out
F = {}
for tag, base in IMG.items():
    print('== 3 %s builddata top: %s' % (tag, ls(base + 'builddata/')[:15]))
    logs = find_log(base); print('   build logs of mdp_core_mtk: %s' % logs[:4])
    for lu in logs[:1]:
        try:
            t = g(lu); t = (gzip.decompress(t) if lu.endswith('.gz') else t).decode('utf-8', 'replace').split('\n')
            pat = re.compile(r'Utopia build mode|KNL_VERSION|o_shipped|prebuilt|SHIPPED|compiler differs|LLVM=1|CC=clang|kernel_build_mode|apiAUDIO|drvCEC|warning: .*(objtool|modpost)|undefined!')
            hit = [l[:200] for l in t if pat.search(l)]; print('   %d matching log lines (first 40):' % len(hit)); [print('      ' + l) for l in hit[:40]]
        except Exception as e: print('   log read failed: %s' % e)
    pb = base + 'repos/product/armv7l/packages/'; md = ET.fromstring(g(pb + 'repodata/repomd.xml')); loc = {x.get('type'): x.find(M + 'location').get('href') for x in md.findall(M + 'data')}
    raw = g(pb + loc['primary']); pr = ET.fromstring(gzip.decompress(raw) if loc['primary'].endswith('.gz') else raw)
    pk = [p for p in pr.findall(C + 'package') if p.find(C + 'name').text == 'tztv-media-mtk-core-tv-perf'][0]
    d = os.path.join(T, tag); os.makedirs(d, exist_ok=True); open(d + '/p.rpm', 'wb').write(g(pb + pk.find(C + 'location').get('href')))
    subprocess.run('cd %s && rpm2cpio p.rpm | cpio -idmu --quiet 2>/dev/null' % d, shell=True); F[tag] = fnset(d + '/lib/modules/linux/kernel/soc/perf/utpa2k.ko')
miss = sorted(F['MODS_gcc'] - F['A_clang']); extra = sorted(F['A_clang'] - F['MODS_gcc'])
pre = lambda n: re.match(r'^_?(M?Api|MApi|MDrv|Drv|HAL|Hal|mapi|_MDrv|_HAL)?_?([A-Za-z]+?)(_|[A-Z][a-z])', n)
print('== 4 perf utpa2k.ko functions: GCC %d, clang %d; in GCC but not in clang: %d' % (len(F['MODS_gcc']), len(F['A_clang']), len(miss)))
grp = {}
for n in miss:
    k = re.sub(r'^(_+)', '', n); k = re.split(r'_', k)[1] if k.split('_')[0] in ('MApi', 'MDrv', 'HAL', 'Hal', 'MAPI', 'Drv', 'mapi', 'mhal', 'drv', 'api') and len(k.split('_')) > 1 else k.split('_')[0]
    grp.setdefault(k[:14], []).append(n)
for k, v in sorted(grp.items(), key=lambda kv: -len(kv[1]))[:25]: print('   %-14s %4d  e.g. %s' % (k, len(v), v[:3]))
print('   in clang but not in GCC: %d (e.g. %s)' % (len(extra), extra[:8]))
print('X65_DONE')
PY
EOS
chmod +x /tmp/x65.sh && bash /tmp/x65.sh
