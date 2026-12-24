#!/usr/bin/env python3
# s108c_diag.py <log.txt> <srcroot of mdp_core_mtk>: all clang diagnostics of the core-tv build, errors first (with notes), source line each
import re, sys, os, collections
log, src = sys.argv[1], sys.argv[2]
D = []; seen = set()
for l in open(log, errors='replace'):
    l = re.sub(r'^\[ *[0-9.]+s\] ?', '', l.rstrip('\n'))
    m = re.match(r'^(/home/abuild/rpmbuild/BUILD/[^/]+/)?(\S+?):(\d+):(\d+): (error|warning|note): (.*)$', l)
    if not m or m.group(2).startswith('scripts/kconfig'): continue
    rel = os.path.normpath(m.group(2)); k = (rel, m.group(3), m.group(4), m.group(5), m.group(6))
    if k in seen: continue
    seen.add(k); D.append(k)
def srcl(rel, ln):
    p = os.path.join(src, rel)
    try: return open(p, encoding='latin-1').read().split('\n')[int(ln) - 1].strip()[:170]
    except Exception: return '?'
g = collections.Counter(re.search(r'\[(-W[^\]]+)\]', x[4]).group(1).split(',')[-1] if '[-W' in x[4] else x[3] for x in D if x[3] != 'note')
f = collections.Counter(x[0].split('/mxlib/')[-1].rsplit('/', 1)[0] if '/mxlib/' in x[0] else os.path.dirname(x[0]) for x in D if x[3] != 'note')
print('   diagnostics (unique, notes excluded): %d   by group: %s' % (sum(g.values()), dict(g.most_common(20))))
print('   by directory: %s' % dict(f.most_common(15)))
print('-- errors (with following notes)')
for i, x in enumerate(D):
    if x[3] != 'error': continue
    print('   E %s:%s:%s %s' % (x[0].split('utopia3k/')[-1], x[1], x[2], x[4][:150])); print('       > ' + srcl(x[0], x[1]))
    for y in D[i + 1:i + 4]:
        if y[3] != 'note': break
        print('     n %s:%s %s' % (y[0].split('utopia3k/')[-1], y[1], y[4][:120])); print('       > ' + srcl(y[0], y[1]))
print('-- warnings (first 80)')
for x in [x for x in D if x[3] == 'warning'][:80]:
    print('   W %s:%s %s' % (x[0].split('utopia3k/')[-1], x[1], x[4][-90:])); print('       > ' + srcl(x[0], x[1]))
