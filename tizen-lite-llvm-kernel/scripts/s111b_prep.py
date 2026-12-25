#!/usr/bin/env python3
# s111b_prep.py <W>: A (pristine depot base) / B (exactly the shelved content) git trees for the 18 earlier module shelves.
# B = our latest tree (s108b, else s108), checked byte-wise against the shelve (p4 print @=CL; on mismatch the shelve wins and is reported).
# A = B with every shelved file put back to its base revision (#rev of the shelve record; added files removed, deleted files restored).
import os, sys, glob, subprocess, hashlib
ROOT = '/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel'; C4 = 'DEV-Toolchain-Tizen_Lite'; W = sys.argv[1]
SH = [14600226, 14600227, 14600228, 14600229, 14600230, 14600231, 14600232, 14600233, 14600234, 14600235, 14600237, 14600239, 14600240,
      14600243, 14600278, 14600279, 14600290, 14600293]
W8 = sorted(glob.glob(ROOT + '/gbs/s108-*'))[-1]; W8B = sorted(glob.glob(ROOT + '/gbs/s108b-*'))[-1]
def p4(*a):
    r = subprocess.run(['p4', '-c', C4] + list(a), capture_output=True)
    if r.returncode: sys.exit('STOP: p4 %s: %s' % (' '.join(a)[:120], r.stderr.decode('latin1')[:200]))
    return r.stdout
def git(t, *a): return subprocess.run(['git', '-C', t] + list(a), capture_output=True, text=True, encoding='latin-1')
G = ['-c', 'core.hooksPath=/dev/null', '-c', 'commit.gpgsign=false', '-c', 'user.name=s111b', '-c', 'user.email=s111b@localhost']
trees = {}
for d in sorted(os.listdir(W8 + '/src')):
    if d in ('mdp_core_mtk', 'vd_memps'): continue
    t = W8B + '/src/' + d if os.path.isdir(W8B + '/src/' + d + '/.git') else W8 + '/src/' + d
    if os.path.isdir(t + '/.git'): trees[d] = (t, set(git(t, 'ls-files').stdout.split('\n')) - {''})
ok = True; done = set()
for cl in SH:
    z = p4('-ztag', 'describe', '-S', '-s', str(cl)).decode('latin1').split('\n'); rec = {}
    for x in z:
        if x.startswith('... depotFile') or x.startswith('... rev') or x.startswith('... action'):
            k, v = x[4:].split(' ', 1); key = k.rstrip('0123456789'); i = int(k[len(key):]); rec.setdefault(i, {})[key] = v.strip()
    fs = [rec[i] for i in sorted(rec)]; best = None
    for f in fs:
        for d, (t, lf) in trees.items():
            m = [r for r in lf if f['depotFile'].endswith('/' + r)]
            if m:
                r = max(m, key=len); pre = f['depotFile'][:-len(r)]
                if best is None or len(r) > len(best[2]): best = (d, pre, r)
    if not best: print('   %d: no tree matches its files -> SKIP (not built locally)' % cl); ok = False; continue
    d, pre, _ = best; t = trees[d][0]
    if any(not f['depotFile'].startswith(pre) for f in fs): print('   %d: files outside %s -> STOP' % (cl, pre)); ok = False; continue
    if d in done: print('   %d: second shelve on %s -> STOP' % (cl, d)); ok = False; continue
    done.add(d); a = '%s/a/src/%s' % (W, d); b = '%s/b/src/%s' % (W, d)
    for x in (a, b): subprocess.run(['git'] + G + ['clone', '-q', t, x], check=True)
    nb = 0; na = 0
    for f in fs:
        rel = f['depotFile'][len(pre):]; act = f['action']
        sv = p4('print', '-q', '%s@=%d' % (f['depotFile'], cl)) if act != 'delete' else None
        pb = os.path.join(b, rel); cur = open(pb, 'rb').read() if os.path.exists(pb) else None
        if sv != cur:
            nb += 1
            if sv is None: os.remove(pb)
            else: os.makedirs(os.path.dirname(pb), exist_ok=True); open(pb, 'wb').write(sv)
        pa = os.path.join(a, rel)
        if act in ('add', 'branch', 'move/add'):
            if os.path.exists(pa): os.remove(pa)
        else:
            base = p4('print', '-q', '%s#%s' % (f['depotFile'], f['rev'])); os.makedirs(os.path.dirname(pa), exist_ok=True); open(pa, 'wb').write(base)
        na += 1
    for x, m in ((a, 'pristine base of %d' % cl), (b, 'shelve %d' % cl)):
        subprocess.run(['git'] + G + ['-C', x, 'add', '-A', '.'], check=True); subprocess.run(['git'] + G + ['-C', x, 'commit', '-q', '--allow-empty', '-m', m], check=True)
    print('   %d  %-28s files %2d  B differs from shelve: %d  (tree %s)' % (cl, d, len(fs), nb, os.path.basename(os.path.dirname(os.path.dirname(t)))))
print('   packages: %d' % len(done)); sys.exit(0 if ok and done else 1)
