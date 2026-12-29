[ "$(hostname)" = riscv-Alienware-Aurora-R16 ] || { echo "STOP: not the GCC server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY python3 - <<'PY'
# m4: manifest for the latest product 20261229.5 + latest HQ base neon 20261229.4 + our optimal kernel (shelve 14610081) + our package shelves.
# Source = A manifest (1223.7-based). Package lines follow the 1223.7 -> 1229.5 release-manifest delta; nothing else changes. Writes a NEW file.
import os, re, sys, hashlib, urllib.request
D = '/home1/chengkai/vd_tree/qb_manifest'; S = os.path.join(D, 'X24UL_O2_LLVMK_CustomMLGO_obs1225_QB.txt'); N = os.path.join(D, 'X24UL_O2_LLVMK_CustomMLGO_LLDO2_DCE_p12295_neon12294_QB.txt')
s = open(S).read()
if hashlib.md5(s.encode()).hexdigest() != 'a980c312cdcc810dac46387d90314c1b': sys.exit('STOP: A manifest md5 changed')
if os.path.exists(N): sys.exit('STOP: %s exists' % N)
op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
X = 'http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_%s/builddata/manifest/TIZEN-26-Tizen-Lite-X24UL-RELEASE_%s_armv7l.xml'
def mani(r):
    try: t = op.open(X % (r, r), timeout=120).read().decode('utf-8', 'replace')
    except Exception as e: sys.exit('STOP: cannot read the %s release manifest from this server: %s' % (r, e))
    d = {}
    for m in re.finditer(r'<project\s+([^>]*)>', t):
        a = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1))); cl = re.findall(r'(\d{7,9})$', a.get('revision', ''))
        d[a.get('name', '?').rstrip('/')] = cl[0] if cl else a.get('revision', '?')
    return d
O, W = mani('20261223.7'), mani('20261229.5'); print('release manifests: 1223.7 %d projects, 1229.5 %d projects' % (len(O), len(W)))
def key(D, p):
    if p in D: return p
    suf = p.split('[INT]/')[-1]; c = [k for k in D if k == suf or k.endswith('/' + suf) or p.endswith('/' + k)]
    return c[0] if len(c) == 1 else None
L = s.split('\n'); DL = [i for i, l in enumerate(L) if re.match(r'^\s*//\S+/\.\.\.@\d+\s*$', l)]
print('A: %d lines, %d depot lines' % (len(L), len(DL)))
chg, rem, other, used = [], [], [], set()
for i in DL:
    p, n = L[i].strip().rsplit('/...@', 1); k = key(O, p)
    if k is None or O[k] != n: other.append((i, p, n)); continue
    used.add(k); kw = key(W, p)
    if kw is None: rem.append(i); continue
    if W[kw] != n: chg.append((i, p, n, W[kw])); L[i] = L[i].replace('/...@' + n, '/...@' + W[kw])
print('== package lines changed (%d):' % len(chg)); [print('   %s %s -> %s' % (p.split('[INT]/')[-1][-90:], a, b)) for i, p, a, b in chg]
print('== package lines removed (%d): %s' % (len(rem), [L[i].strip().split('[INT]/')[-1] for i in rem]))
print('== depot lines not matching 1223.7 (our shelves and QB-only lines, %d):' % len(other)); [print('   %s @%s' % (p.split('[INT]/')[-1][-90:], n)) for i, p, n in other]
add = sorted(k for k in set(W) - set(O))
for i in sorted(rem, reverse=True): del L[i]
pk = [i for i, l in enumerate(L) if re.match(r'^\s*//\S+/\.\.\.@\d+\s*$', l) and l.strip().rsplit('/...@', 1)[0] not in [p for _, p, _ in other]]
for k in add:
    if not k.startswith('//'): sys.exit('STOP: added project without a depot path: %s' % k)
    nl = '%s/...@%s' % (k, W[k]); pos = next((i for i in pk if L[i].strip() > nl), pk[-1] + 1); ind = re.match(r'^(\s*)', L[pk[0]]).group(1)
    L.insert(pos, ind + nl); pk = [j + (1 if j >= pos else 0) for j in pk] + [pos]; pk.sort()
print('== package lines added (%d): %s' % (len(add), [k.split('[INT]/')[-1] + '@' + W[k] for k in add]))
n = '\n'.join(L)
k = [i for i, l in enumerate(L) if l.strip().endswith('vdlinux/...@14604996')]
if len(k) != 1: sys.exit('STOP: %d lines with vdlinux/...@14604996' % len(k))
n = n.replace('vdlinux/...@14604996', 'vdlinux/...@14610081')
ob = 'obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261225.1'; nb = 'bbs/tizen-rsa/tizen-10.1-base-neon/standard/tizen-10.1-base-neon-standard_20261229.4'
c = n.count(ob)
if c < 1: sys.exit('STOP: OBS 1225.1 base URL not found')
n = n.replace(ob, nb); pc = n.count('TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7'); n = n.replace('TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7', 'TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261229.5')
NL = n.split('\n'); sc = [i for i, l in enumerate(NL) if l.strip() == '-ssc-service']
if len(sc) != 1: sys.exit('STOP: %d -ssc-service lines' % len(sc))
del NL[sc[0]]; n = '\n'.join(NL)
print('== kernel shelve 14604996 -> 14610081; base URL OBS 1225.1 -> neon 20261229.4 (%d); product 20261223.7 -> 20261229.5 (%d); -ssc-service removed' % (c, pc))
print('   URL lines now: %s' % [l.strip()[:150] for l in NL if 'http' in l][:6])
if len(chg) != 18 or len(rem) != 1 or len(add) != 2: sys.exit('STOP: expected 18 changed / 1 removed / 2 added package lines (x56); nothing written')
open(N, 'w').write(n); print('%s written: depot lines %d, md5(file) %s' % (os.path.basename(N), len([l for l in n.split('\n') if re.match(r'^\s*//\S+/\.\.\.@\d+\s*$', l)]), hashlib.md5(n.encode()).hexdigest()))
PY
