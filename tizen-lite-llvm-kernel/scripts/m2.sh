[ "$(hostname)" = riscv-Alienware-Aurora-R16 ] || { echo "STOP: not the GCC server"; false; } && python3 - <<'PY' 2>&1 | tee /tmp/m2.txt
# m2b: add the single line "-ssc-service" to the "rpm Add & Delete" section of A/B/C (nothing else changes). Backup .bak-m2-<time>,
# all-or-nothing. Also shows how X24UL_O2_QB.txt (the O2 manifest whose QB built images) writes that line, for comparison.
import hashlib, os, re, shutil, sys, time
D = '/home1/chengkai/vd_tree/qb_manifest'; REF = os.path.join(D, 'X24UL_O2_QB.txt')
OURS = ['X24UL_O2_LLVMK_CustomMLGO_obs1225_QB.txt', 'X24UL_O2_LLVMK_OfficialMLGO_obs1225_QB.txt', 'X24UL_O2_LLVMK_CustomMLGO_BFD_obs1225_QB.txt']
md5 = lambda t: hashlib.md5(t.encode()).hexdigest()
fp = lambda t: hashlib.md5(''.join(l + '\n' for l in t.split('\n') if re.search(r'/\.\.\.@', l)).encode()).hexdigest()
def sec(L):
    i = [k for k, l in enumerate(L) if l.startswith('rpm Add & Delete')]
    if len(i) != 1: return None, None
    j = next((k for k in range(i[0] + 1, len(L)) if re.match(r'^[A-Za-z][A-Za-z &/]+:\s*$', L[k])), len(L))
    return i[0], j
if os.path.exists(REF):
    R = open(REF).read().split('\n'); a, b = sec(R)
    print('== reference %s: ssc lines in its rpm Add & Delete: %s' % (os.path.basename(REF), [R[k] for k in range(a, b) if 'ssc' in R[k].lower()] if a is not None else 'no section'))
else: print('== reference %s not found (only shown for comparison)' % REF)
plan = []
for f in OURS:
    p = os.path.join(D, f); t = open(p).read(); L = t.split('\n'); x, y = sec(L)
    if x is None: sys.exit('M2_STOP: %s has no single "rpm Add & Delete" line; nothing written' % f)
    have = [L[k] for k in range(x, y) if 'ssc' in L[k].lower()]
    print('-- %s md5 %s: section lines %d-%d, ssc lines now: %s' % (f, md5(t), x + 1, y, have))
    if any(l.strip() == '-ssc-service' for l in have): sys.exit('M2_STOP: %s already has -ssc-service; nothing written' % f)
    last = max([k for k in range(x + 1, y) if L[k].strip()] or [x])
    plan.append((f, p, t, L, last))
for f, p, t, L, last in plan:
    N = L[:last + 1] + ['-ssc-service'] + L[last + 1:]; n = '\n'.join(N)
    if fp(n) != fp(t): sys.exit('M2_STOP: depot lines would change in %s' % f)
    bk = p + '.bak-m2-' + time.strftime('%Y%m%dT%H%M%S'); shutil.copy2(p, bk); open(p, 'w').write(n)
    print('== written %s: +1 line "-ssc-service" at line %d; md5 %s -> %s; depot lines unchanged (%s) (backup %s)' % (f, last + 2, md5(t), md5(n), fp(n), os.path.basename(bk)))
print('M2B_DONE')
PY
