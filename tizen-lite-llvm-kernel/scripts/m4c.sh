[ "$(hostname)" = riscv-Alienware-Aurora-R16 ] || { echo "STOP: not the GCC server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY python3 - <<'PY'
# m4c: m4b + kernel shelve on the X24UL PARTIAL branch (s133: 14610152 on PARTIAL vdlinux @14599905, where 1229.5 moved vdlinux) and
# llvm-22 package line @14540048 (single-model llvm) -> @14598561 (= source of the neon 1229.x llvm: official+custom). Writes a NEW file.
import os, re, sys, hashlib, urllib.request
D = '/home1/chengkai/vd_tree/qb_manifest'; S = os.path.join(D, 'X24UL_O2_LLVMK_CustomMLGO_obs1225_QB.txt'); N = os.path.join(D, 'X24UL_O2_LLVMK_CustomMLGO_LLDO2_DCE_p12295_neon12294_QB.txt')
s = open(S).read()
if hashlib.md5(s.encode()).hexdigest() != 'a980c312cdcc810dac46387d90314c1b': sys.exit('STOP: A manifest md5 changed')
if os.path.exists(N): sys.exit('STOP: %s exists' % N)
op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
X = 'http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_%s/builddata/manifest/TIZEN-26-Tizen-Lite-X24UL-RELEASE_%s_armv7l.xml'
sk = lambda p: p.split('[INT]/')[-1]
def mani(r):
    t = op.open(X % (r, r), timeout=120).read().decode('utf-8', 'replace'); d = {}
    for m in re.finditer(r'<project\s+([^>]*)>', t):
        a = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1))); cl = re.findall(r'(\d{7,9})$', a.get('revision', '')); nm = a.get('name', '?').rstrip('/')
        if sk(nm) in d: sys.exit('STOP: %s: two projects with path %s' % (r, sk(nm)))
        d[sk(nm)] = (nm, cl[0] if cl else a.get('revision', '?'))
    return d
O, W = mani('20261223.7'), mani('20261229.5'); print('release manifests: 1223.7 %d, 1229.5 %d projects' % (len(O), len(W)))
def k(p):
    q = sk(p)
    if q in O: return q
    c = [x for x in O if p.endswith('/' + x)]
    return c[0] if len(c) == 1 else None
L = s.split('\n'); DL = [i for i, l in enumerate(L) if re.match(r'^\s*//\S+/\.\.\.@\d+\s*$', l)]
chg, mov, rem, other = [], [], [], []
for i in DL:
    p, n = L[i].strip().rsplit('/...@', 1); q = k(p)
    if q is None or O[q][1] != n: other.append((i, p, n)); continue
    if q not in W: rem.append(i); continue
    wn, wr = W[q]; np = wn if wn.startswith('//') else p
    if np != p: mov.append((p, np, n, wr))
    if np != p or wr != n: chg.append((q, n, wr)); L[i] = L[i].replace(p + '/...@' + n, np + '/...@' + wr)
print('== package lines changed (%d):' % len(chg)); [print('   %s %s -> %s' % (q[-90:], a, b)) for q, a, b in chg]
print('== of these, moved to another depot branch (%d):' % len(mov)); [print('   %s\n      -> %s' % (a, b)) for a, b, _, _ in mov]
print('== package lines removed (%d): %s' % (len(rem), [sk(L[i].strip()) for i in rem]))
shelf = [(p, n) for _, p, n in other if int(n) >= 14599000]
print('== depot lines not from 1223.7: %d (shelves %d, QB-only %s)' % (len(other), len(shelf), [sk(p) + '@' + n for _, p, n in other if int(n) < 14599000]))
bad = [(p, n) for p, n in shelf if any(a == p for a, _, _, _ in mov) and not p.endswith('/PRODUCT_2027/SYSARCH/Sysarch/bsp/vdlinux')] + [(p, n) for p, n in shelf if k(p) and k(p) in W and W[k(p)][0] != p and W[k(p)][0].startswith('//') and not p.endswith('/PRODUCT_2027/SYSARCH/Sysarch/bsp/vdlinux')]
if bad: print('STOP: package path of these shelves moved in 1229.5 (shelve must be redone on the new path): %s' % sorted(set(bad))); sys.exit(2)
add = sorted(q for q in set(W) - set(O))
for i in sorted(rem, reverse=True): del L[i]
shp = set(p for p, _ in shelf) | set(p for _, p, n in other)
pk = [i for i, l in enumerate(L) if re.match(r'^\s*//\S+/\.\.\.@\d+\s*$', l) and l.strip().rsplit('/...@', 1)[0] not in shp]
for q in add:
    nm, rv = W[q]
    if not nm.startswith('//'): sys.exit('STOP: added project without a depot path: %s' % nm)
    nl = '%s/...@%s' % (nm, rv); pos = next((i for i in pk if L[i].strip() > nl), pk[-1] + 1); ind = re.match(r'^(\s*)', L[pk[0]]).group(1)
    L.insert(pos, ind + nl); pk = sorted([j + (1 if j >= pos else 0) for j in pk] + [pos])
print('== package lines added (%d): %s' % (len(add), [W[q][0] + '@' + W[q][1] for q in add]))
n = '\n'.join(L)
if len([l for l in L if l.strip().endswith('vdlinux/...@14604996')]) != 1: sys.exit('STOP: kernel shelve line')
vk = [l.strip() for l in L if sk(l.strip()).startswith('PRODUCT_2027/SYSARCH/Sysarch/bsp/vdlinux/...@')]
print('   vdlinux lines: %s' % vk)
VT = '//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSARCH/Sysarch/bsp/vdlinux'; VP = '//TIZEN/[MP_T101_2027_PARTIAL]/[X24UL_1G_UHD_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSARCH/Sysarch/bsp/vdlinux'
if VP + '/...@14599905' not in vk: sys.exit('STOP: vdlinux package line is not PARTIAL @14599905 (shelve 14610152 is on PARTIAL @14599905)')
if n.count(VT + '/...@14604996') != 1: sys.exit('STOP: TRUNK kernel shelve line @14604996 not found once')
n = n.replace(VT + '/...@14604996', VP + '/...@14610152')
lv = [l for l in n.split('\n') if l.strip().endswith('platform/upstream/llvm-22/...@14540048')]
if len(lv) != 1: sys.exit('STOP: %d llvm-22@14540048 lines' % len(lv))
n = n.replace('platform/upstream/llvm-22/...@14540048', 'platform/upstream/llvm-22/...@14598561')
ob = 'obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261225.1'; nb = 'bbs/tizen-rsa/tizen-10.1-base-neon/standard/tizen-10.1-base-neon-standard_20261229.4'
c = n.count(ob); n = n.replace(ob, nb); pc = n.count('TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7'); n = n.replace('TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7', 'TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261229.5')
NL = n.split('\n'); sc = [i for i, l in enumerate(NL) if l.strip() == '-ssc-service']
if c != 1 or pc != 1 or len(sc) != 1: sys.exit('STOP: base URL %d / product URL %d / -ssc-service %d (expected 1 each)' % (c, pc, len(sc)))
del NL[sc[0]]; n = '\n'.join(NL)
if len(chg) != 18 or len(rem) != 1 or len(add) != 2: sys.exit('STOP: expected 18 changed / 1 removed / 2 added (x56); nothing written')
dl = [l.strip() for l in NL if re.match(r'^\s*//\S+/\.\.\.@\d+\s*$', l)]; dup = sorted(set(x for x in [sk(l.rsplit('/...@', 1)[0]) for l in dl] if [sk(y.rsplit('/...@', 1)[0]) for y in dl].count(x) > 2))
open(N, 'w').write(n); print('== kernel shelve TRUNK 14604996 -> PARTIAL 14610152; llvm-22 @14540048 -> @14598561; base -> neon 20261229.4; product -> 20261229.5; -ssc-service removed')
print('   vdlinux / llvm-22 lines now: %s' % [l for l in dl if '/bsp/vdlinux/' in l or '/llvm-22/' in l])
print('%s written: depot lines %d (A 2265), md5(file) %s; paths listed more than twice: %s' % (os.path.basename(N), len(dl), hashlib.md5(n.encode()).hexdigest(), dup or 'none'))
PY
