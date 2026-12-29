[ "$(hostname)" = riscv-Alienware-Aurora-R16 ] || { echo "STOP: not the GCC server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY python3 - <<'PY'
# m1b (fix: repo path repos/<base|product>/armv7l/packages/; also checks the product repo):
# m1: (1) read the sdk-core version from the base repo of every LLVM-line manifest; (2) only if the base has 6.5.0 with Release < 3,
# add the two sdk-core lines (PACKAGE @14487833, SHELVE @14607588) in place; a backup .bak-m1-<time> is kept for every changed file.
import os, re, sys, gzip, hashlib, shutil, time, urllib.request
import xml.etree.ElementTree as ET
D = '/home1/chengkai/vd_tree/qb_manifest'
FILES = ['X24UL_O2_LLVMK_CustomMLGO_obs1225_QB.txt', 'X24UL_O2_LLVMK_OfficialMLGO_obs1225_QB.txt',
         'X24UL_O2_LLVMK_CustomMLGO_BFD_obs1225_QB.txt', 'X24UL_Os_LLVMKOs_bbs1223_QB.txt']
SDK = '//TIZEN/[MAIN]/[BASE2027_Prj]/[INT]/VD_PKGS/tizenappci/tizensdk-core'
PKG, SHV = SDK + '/...@14487833', SDK + '/...@14607588'
op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
get = lambda u: op.open(u, timeout=60).read()
fp = lambda t: hashlib.md5(''.join(l + '\n' for l in t.split('\n') if re.search(r'/\.\.\.@', l)).encode()).hexdigest()
cache = {}
def sdk_core(base):
    if base in cache: return cache[base]
    for sub in ('repos/base/armv7l/packages/', 'repos/product/armv7l/packages/'):
        r = base + sub
        try: md = ET.fromstring(get(r + 'repodata/repomd.xml'))
        except Exception as e: print('   (%s: %s)' % (r, e)); continue
        ns = {'r': 'http://linux.duke.edu/metadata/repo'}
        href = [d.find('r:location', ns).get('href') for d in md.findall('r:data', ns) if d.get('type') == 'primary']
        if not href: continue
        raw = get(r + href[0]); raw = gzip.decompress(raw) if href[0].endswith('.gz') else raw
        root = ET.fromstring(raw); c = '{http://linux.duke.edu/metadata/common}'
        vs = sorted({'%s-%s (%s)' % (p.find(c + 'version').get('ver'), p.find(c + 'version').get('rel'), p.find(c + 'arch').text)
                     for p in root.findall(c + 'package') if p.find(c + 'name').text == 'sdk-core'})
        cache[base] = (r, vs); return cache[base]
    cache[base] = (None, []); return cache[base]
ok = True; plan = []
for f in FILES:
    S = os.path.join(D, f)
    if not os.path.exists(S): print('== %s: not found, skipped' % f); continue
    s = open(S).read(); L = s.split('\n')
    urls = sorted({u for l in L for u in re.findall(r'https?://\S+', l) if re.search(r'base.*standard_\d{8}\.\d+', u)})
    prod = sorted({u for l in L for u in re.findall(r'https?://\S+', l) if re.search(r'RELEASE_\d{8}\.\d+', u)})
    print('== %s  md5 %s  depot %d  base %s' % (f, hashlib.md5(s.encode()).hexdigest(), sum(bool(re.search(r'/\.\.\.@', l)) for l in L), urls))
    if len(urls) != 1: print('   STOP: expected exactly 1 base URL'); ok = False; continue
    b = urls[0] if urls[0].endswith('/') else urls[0] + '/'
    repo, vs = sdk_core(b); print('   base sdk-core: %s   (repo %s)' % (vs or 'NOT FOUND', repo))
    if len(prod) != 1: print('   STOP: expected exactly 1 product RELEASE URL, found %s' % prod); ok = False; continue
    pb = prod[0] if prod[0].endswith('/') else prod[0] + '/'; prepo, pvs = sdk_core(pb)
    print('   product sdk-core: %s   (repo %s)' % (pvs or 'none', prepo))
    if prepo is None: print('   STOP: product repo metadata not readable'); ok = False; continue
    if pvs: print('   STOP: the product repo also has sdk-core; tell the LLVM PM'); ok = False; continue
    old = [l.strip() for l in L if SDK + '/' in l]
    if old: print('   STOP: manifest already has sdk-core lines: %s' % old); ok = False; continue
    good = [v for v in vs if re.match(r'^6\.5\.0-(\d+)(\.\d+)* ', v) and int(re.match(r'^6\.5\.0-(\d+)', v).group(1)) < 3]
    if len(vs) != 1 or not good: print('   STOP: base sdk-core is not exactly one 6.5.0 build with Release < 3 -> our Release 3 would not win; nothing written'); ok = False; continue
    plan.append((f, S, s, L))
if not ok: print('M1B_STOP: nothing written (all-or-nothing)'); sys.exit(1)
for f, S, s, L in plan:
    i0 = L.index('PACKAGE LIST:'); i1 = L.index('SHELVE LIST:'); i2 = next(i for i in range(i1, len(L)) if L[i].startswith('rpm Add & Delete'))
    lp = max([i for i in range(i0 + 1, i1) if '/...@' in L[i]] or [i0]); ls = max([i for i in range(i1 + 1, i2) if '/...@' in L[i]] or [i1])
    N = L[:lp + 1] + [PKG] + L[lp + 1:ls + 1] + [SHV] + L[ls + 1:]; n = '\n'.join(N)
    a = [l for l in L if re.search(r'/\.\.\.@', l)]; z = [l for l in N if re.search(r'/\.\.\.@', l)]
    if len(z) != len(a) + 2 or sorted(set(z) - set(a)) != sorted([PKG, SHV]): print('   STOP: unexpected depot change in %s' % f); sys.exit(1)
    bk = S + '.bak-m1-' + time.strftime('%Y%m%dT%H%M%S'); shutil.copy2(S, bk); open(S, 'w').write(n)
    print('== written %s: depot %d -> %d, md5(depot) %s, md5(file) %s  (backup %s)' % (f, len(a), len(z), fp(n), hashlib.md5(n.encode()).hexdigest(), os.path.basename(bk)))
    print('   PACKAGE LIST line %d: %s\n   SHELVE LIST line %d: %s' % (lp + 2, PKG, N.index(SHV) + 1, SHV))
print('M1B_DONE')
PY
