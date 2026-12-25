#!/usr/bin/env python3
# s113: after a failed s108d run, turn MECHANICAL clang errors of the newest s108d log into recorded edits (bin/s108d_auto.jsonl, applied by
# s108d_patch.py on the next run, old line asserted). Only: -Wstrict-prototypes "f()" -> "f(void)", -Wparentheses-equality "((a == b))" ->
# "(a == b)", -Wself-assign "x = x;" -> "(void)x;". Anything else -> exit 2 (needs the PM). exit 0 = new edits recorded, 3 = nothing new.
import os, re, sys, glob, json
R = '/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel'; W = sorted(glob.glob(R + '/gbs/s108d-*'))[-1]; T = W + '/src/mdp_core_mtk'; A = R + '/bin/s108d_auto.jsonl'
lf = glob.glob(W + '/GBS-ROOT/local/repos/lite/armv7l/logs/*/*/log.txt')[0]
lg = [re.sub(r'^\[ *[0-9.]+s\] ?', '', x) for x in open(lf, encoding='latin-1').read().split('\n')]
files = [os.path.relpath(os.path.join(d, f), T) for d, _, fs in os.walk(T) if '/.git' not in d for f in fs if f.endswith(('.c', '.h'))]
old = [json.loads(x) for x in open(A)] if os.path.exists(A) else []; have = {(e['f'], e['l']) for e in old}; new = []; bad = []
def resolve(p):
    p = re.sub(r'^.*?/rpmbuild/BUILD/[^/]+/', '', p); p = re.sub(r'^(\.\./|\./)+', '', p)
    c = [f for f in files if f == p or f.endswith('/' + p)]
    return c[0] if len(c) == 1 else None
for x in lg:
    m = re.match(r'(\S+?):(\d+):(\d+): error: (.*)\[-Werror,(-W[\w-]+)\]\s*$', x)
    if not m: continue
    rel = resolve(m.group(1)); ln = int(m.group(2)); fl = m.group(5)
    if rel is None: bad.append('unresolved path ' + m.group(1)); continue
    if (rel, ln) in have: continue
    L = open(os.path.join(T, rel), encoding='latin-1', newline='').read().split('\n'); s = L[ln - 1]; t = None
    if fl == '-Wstrict-prototypes':
        if re.search(r'\w\s*\(\s*\)(\s*[{;]?\s*)$', s): t = re.sub(r'\(\s*\)(\s*[{;]?\s*)$', r'(void)\1', s)
    elif fl == '-Wparentheses-equality':
        k = re.findall(r'\(\(([^()]*==[^()]*)\)\)', s)
        if len(k) == 1: t = s.replace('((%s))' % k[0], '(%s)' % k[0])
    elif fl == '-Wself-assign':
        k = re.fullmatch(r'(\s*)([A-Za-z_]\w*)\s*=\s*\2\s*;(.*)', s)
        if k: t = '%s(void)%s;%s' % (k.group(1), k.group(2), k.group(3))
    if t is None or t == s: bad.append('%s:%d %s: %s' % (rel, ln, fl, s.strip()[:120])); continue
    have.add((rel, ln)); new.append({'f': rel, 'l': ln, 'old': s, 'new': t, 'flag': fl})
for e in new: print('   auto %s:%d %s\n      - %s\n      + %s' % (e['f'], e['l'], e['flag'], e['old'].strip()[:150], e['new'].strip()[:150]))
for b in bad: print('   NEEDS PM: ' + b)
if new: open(A, 'a').write(''.join(json.dumps(e) + '\n' for e in new))
sys.exit(2 if bad else (0 if new else 3))
