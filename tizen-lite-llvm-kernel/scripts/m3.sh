[ "$(hostname)" = riscv-Alienware-Aurora-R16 ] || { echo "STOP: not the GCC server"; false; } && python3 - <<'PY' 2>&1 | tee /tmp/m3.txt
# m3: every X24UL QB manifest gets "-ssc-service" in its rpm Add & Delete (added only where missing, backup .bak-m3-<time>, depot lines
# unchanged), and prints its rpm Add & Delete differences against X24UL_O2_QB.txt (the manifest whose QB built images).
import difflib, glob, hashlib, os, re, shutil, sys, time
D = '/home1/chengkai/vd_tree/qb_manifest'; REF = os.path.join(D, 'X24UL_O2_QB.txt')
md5 = lambda t: hashlib.md5(t.encode()).hexdigest()
fp = lambda t: hashlib.md5(''.join(l + '\n' for l in t.split('\n') if re.search(r'/\.\.\.@', l)).encode()).hexdigest()
def sec(L):
    i = [k for k, l in enumerate(L) if l.startswith('rpm Add & Delete')]
    if len(i) != 1: return None, None
    j = next((k for k in range(i[0] + 1, len(L)) if re.match(r'^[A-Za-z][A-Za-z &/]+:\s*$', L[k])), len(L))
    return i[0], j
R = open(REF).read().split('\n'); a, b = sec(R); RS = [l.rstrip() for l in R[a:b] if l.strip()]
print('== reference X24UL_O2_QB.txt: rpm Add & Delete %d non-empty lines' % len(RS))
for p in sorted(glob.glob(os.path.join(D, 'X24UL*_QB.txt'))):
    f = os.path.basename(p); t = open(p).read(); L = t.split('\n'); x, y = sec(L)
    if x is None: print('-- %-48s STOP: no single rpm Add & Delete line, not touched' % f); continue
    S = [l.rstrip() for l in L[x:y] if l.strip()]
    d = [l for l in difflib.unified_diff(S, RS, n=0, lineterm='') if l[:1] in '+-' and l[:3] not in ('+++', '---')]
    has = any(l.strip() == '-ssc-service' for l in L[x:y])
    msg = '-- %-48s md5 %s depot %d  -ssc-service %s  rpmA&D diff to reference: %d' % (f, md5(t), sum(bool(re.search(r'/\.\.\.@', l)) for l in L), 'yes' if has else 'NO', len(d))
    print(msg); [print('      %s' % l[:160]) for l in d[:12]]
    if has: continue
    last = max([k for k in range(x + 1, y) if L[k].strip()] or [x]); N = L[:last + 1] + ['-ssc-service'] + L[last + 1:]; n = '\n'.join(N)
    if fp(n) != fp(t): print('      STOP: depot lines would change, not written'); continue
    bk = p + '.bak-m3-' + time.strftime('%Y%m%dT%H%M%S'); shutil.copy2(p, bk); open(p, 'w').write(n)
    print('      written: +"-ssc-service" at line %d, md5 -> %s (backup %s)' % (last + 2, md5(n), os.path.basename(bk)))
print('M3_DONE')
PY
