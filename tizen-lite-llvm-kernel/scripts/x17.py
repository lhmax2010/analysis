#!/usr/bin/env python3
# x17 (read-only): context needed to write every X24UL module fix after s104/x16. Output stays on the server (product source).
import os, re, glob, sys, socket, subprocess, collections
if socket.gethostname() != 'risc-v-Alienware-Aurora-R16': sys.exit('STOP: not the LLVM Native Server')
ROOT = '/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel'; W = sorted(glob.glob(ROOT + '/gbs/s104-*'))[-1]; S = W + '/src'
print('W', W)
names = []
for d in glob.glob(S + '/*/'):
    for sp in glob.glob(d + 'packaging/*.spec'):
        m = re.search(r'^Name:\s*(\S+)', open(sp, errors='replace').read(), re.M)
        if m: names.append((m.group(1), d.rstrip('/')))
names.sort(key=lambda x: -len(x[0]))
def pdir(n):
    for nm, d in names:
        if n.startswith(nm + '-'): return d
FL = {}
def find(pd, rel):
    rel = os.path.normpath(rel)
    if pd not in FL: FL[pd] = [os.path.join(a, f) for a, _, fs in os.walk(pd) if '/.git' not in a for f in fs]
    c = [f for f in FL[pd] if f.endswith('/' + rel)]
    return min(c, key=len) if c else None
LC = {}
def L(f):
    if f not in LC: LC[f] = open(f, errors='replace').read().split('\n')
    return LC[f]
def ctx(f, a, b, mark=None):
    ls = L(f)
    for i in range(max(1, a), min(len(ls), b) + 1): print('   %s%6d| %s' % ('>' if i == mark else ' ', i, ls[i - 1].rstrip()[:170]))
def grepdir(pd, rx, exts=('.c', '.h'), mx=4, skip=None):
    out = []
    if pd not in FL: find(pd, 'x')
    for f in FL[pd]:
        if not f.endswith(exts): continue
        for i, l in enumerate(L(f), 1):
            if re.search(rx, l) and (f, i) != skip: out.append('%s:%d: %s' % (f[len(pd) + 1:], i, l.strip()[:150]))
            if len(out) >= mx: return out
    return out
D = collections.defaultdict(list)
for df in glob.glob(W + '/diag/*.txt'):
    n = os.path.basename(df)[:-4]; pd = pdir(n)
    if not pd: continue
    for l in open(df, errors='replace'):
        m = re.match(r'^(.+?):(\d+):(\d+): (warning|error): (.*?)(?: \[(-W[^\]]+)\])?$', l.rstrip())
        if m and 'pragma-messages' not in (m.group(6) or ''): D[(n, pd)].append((m.group(1), int(m.group(2)), int(m.group(3)), m.group(5), (m.group(6) or '').split(',')[-1]))
skip_pk = ('performeter', 'tee_test_suite', 'tztv-media-mtk-core-tv', 'wifi-drivers-LIC', 'tztv-media-mtk-demod-tv', 'tztv-ethernet-switch')
print('== 1 per site context (all packages except LIC / demod / ethernet-switch / GCC-only userspace)')
for (n, pd), ds in sorted(D.items()):
    if n.startswith(skip_pk): continue
    print('-- %s  [%s]' % (n, os.path.basename(pd)))
    for rel, ln, col, msg, g in ds:
        f = find(pd, rel)
        if not f: print('   NOT FOUND %s' % rel); continue
        print('  * %s:%d %s' % (os.path.normpath(rel), ln, g))
        if g == '-Wstrict-prototypes':
            ctx(f, ln, ln); m = re.search(r'(\w+)\s*\(\s*\)', L(f)[ln - 1])
            if m:
                fn = m.group(1)
                for x in grepdir(pd, r'\b%s\s*\(' % fn, mx=6, skip=(f, ln)): print('      ref ' + x)
        elif g == '-Wparentheses-equality': ctx(f, ln, ln)
        elif g in ('-Wself-assign', '-Wmisleading-indentation'): ctx(f, ln - 8, ln + 3, ln)
        elif g == '-Wimplicit-fallthrough': ctx(f, ln - 12, ln + 1, ln)
        elif g in ('-Wc23-extensions', '-Wtautological-overlap-compare'): ctx(f, ln - 4, ln + 14, ln)
        elif g == '-Wheader-guard': ctx(f, 1, 6, ln)
        elif g == '-Wcast-function-type-strict': ctx(f, ln - 3, ln + 1, ln)
        elif g == '-Wconstant-conversion':
            if ln > 1500: ctx(f, ln - 3, ln + 1, ln); continue
            ls = L(f); s = ln
            while s > 1 and not re.search(r'=\s*\{?\s*$|=\s*\{', ls[s - 1]): s -= 1
            print('   initializer starts %d: %s' % (s, ls[s - 1].strip()[:150])); ctx(f, ln - 6, ln + 1, ln)
            pp = [(i + 1, ls[i].strip()[:120]) for i in range(s - 1, ln) if ls[i].lstrip().startswith('#')]
            print('   preprocessor lines in the initializer: %s' % pp[:8])
        else: ctx(f, ln - 2, ln + 1, ln)
print('-- logo: field definitions'); pd = S + '/mdp_logo_mtk'
for x in grepdir(pd, r'm_dwPanelMaxDCLK|m_dwPanelMinDCLK|m_dwPanelDCLK|m_ucPanelHSyncBackPorch', exts=('.h',), mx=12): print('   ' + x)
print('== 2 wifi-drivers-LIC')
k = [x for x in D if x[0].startswith('wifi-drivers-LIC')]
if k:
    n, pd = k[0]; ds = D[k[0]]; shapes = collections.Counter(); occ = collections.Counter(); mac = collections.Counter(); detail = []
    for rel, ln, col, msg, g in ds:
        f = find(pd, rel)
        if g == '-Wlogical-not-parentheses': print('  * logical-not %s:%d' % (rel, ln)); ctx(f, ln - 3, ln + 4, ln); continue
        if g != '-Wunused-but-set-variable': continue
        v = re.search(r"variable '(\w+)'", msg).group(1); ls = L(f); dl = ls[ln - 1]
        end = ln
        while end < len(ls) and not ls[end].startswith('}'): end += 1
        multi = bool(re.search(r',', re.sub(r'\([^)]*\)|\{[^}]*\}|"[^"]*"', '', dl.split('=')[0] if '=' in dl else dl)))
        shapes['multi' if multi else 'single'] += 1; cls = []
        for i in range(ln + 1, end + 1):
            t = ls[i - 1]
            if not re.search(r'\b%s\b' % v, t): continue
            if re.match(r'^\s*%s\s*=(?!=)[^;]*\w\s*\(' % v, t): c = 'assign-call'
            elif re.match(r'^\s*%s\s*=(?!=)[^;(]*;' % v, t): c = 'assign-plain'
            elif re.match(r'^\s*(\+\+|--)?\s*%s\s*(\+\+|--)?\s*;' % v, t): c = 'incdec'
            elif re.match(r'^\s*%s\s*([-+*/|&^%%]|<<|>>)=' % v, t): c = 'compound'
            else:
                m = re.match(r'^\s*([A-Za-z_]\w*)', t); c = 'other:' + (m.group(1) if m else '?'); mac[c[6:]] += 1
            cls.append((i, c, t.strip()[:110])); occ[c.split(':')[0]] += 1
        if multi or any(c.startswith('other') for _, c, _ in cls): detail.append((rel, ln, v, dl.strip()[:110], cls))
    print('   %d unused-but-set sites; declarations %s; occurrences %s' % (sum(shapes.values()), dict(shapes), dict(occ)))
    print('   first identifier on "other" lines: %s' % mac.most_common(15))
    print('   sites with multi-declarator or "other" use: %d; first 40:' % len(detail))
    for rel, ln, v, dl, cls in detail[:40]:
        print('   - %s:%d %s | decl: %s' % (rel, ln, v, dl))
        for i, c, t in cls[:4]: print('        %d %-12s %s' % (i, c.split(':')[0], t))
    print('   macro definitions:')
    for m, _ in mac.most_common(6):
        for x in grepdir(pd, r'#\s*define\s+%s\b' % m, mx=4): print('      ' + x)
    print('   cast-function-type-strict source types: %s' % collections.Counter(re.search(r"cast from '([^']+)'", m).group(1)[:90] for _, _, _, m, g in ds if g == '-Wcast-function-type-strict' and "cast from '" in m).most_common(6))
    for x in grepdir(pd, r'PFN_OID_HANDLER_FUNC_REQ\b|PFN_OID_HANDLER_FUNC\b', exts=('.h',), mx=6): print('      ' + x)
    f = find(pd, 'mt7663/os/linux/gl_wext_priv.c'); ctx(f, 128, 146)
