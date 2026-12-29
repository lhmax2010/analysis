[ "$(hostname)" = riscv-Alienware-Aurora-R16 ] || { echo "STOP: not the GCC server"; false; } && python3 - <<'PY' 2>&1 | tee /tmp/m2.txt
# m2: make the "rpm Add & Delete" section of A/B/C identical to the one of the O2 manifest whose QB built images (X24UL_O2_QB.txt).
# Only that section changes; a backup .bak-m2-<time> is kept; all-or-nothing. MODS / Os-LLVMK are only shown, not written.
import difflib, glob, hashlib, os, re, shutil, sys, time
D = '/home1/chengkai/vd_tree/qb_manifest'; REF = os.path.join(D, 'X24UL_O2_QB.txt')
OURS = ['X24UL_O2_LLVMK_CustomMLGO_obs1225_QB.txt', 'X24UL_O2_LLVMK_OfficialMLGO_obs1225_QB.txt', 'X24UL_O2_LLVMK_CustomMLGO_BFD_obs1225_QB.txt']
SHOW = ['X24UL_O2_MODS_bbs1223_QB.txt', 'X24UL_Os_MODS_bbs1223_QB.txt', 'X24UL_Os_LLVMKOs_bbs1223_QB.txt', 'X24UL_O2_bbs1223_QB.txt']
md5 = lambda t: hashlib.md5(t.encode()).hexdigest()
fp = lambda t: hashlib.md5(''.join(l + '\n' for l in t.split('\n') if re.search(r'/\.\.\.@', l)).encode()).hexdigest()
def sec(t):
    L = t.split('\n'); i = [k for k, l in enumerate(L) if l.startswith('rpm Add & Delete')]
    if len(i) != 1: return None, None, L
    j = next((k for k in range(i[0] + 1, len(L)) if re.match(r'^[A-Za-z][A-Za-z &/]+:\s*$', L[k])), len(L))
    return i[0], j, L
if not os.path.exists(REF):
    sys.exit('M2_STOP: %s not found; X24UL O2 manifests here: %s' % (REF, [os.path.basename(x) for x in glob.glob(os.path.join(D, 'X24UL*O2*'))]))
r = open(REF).read(); a, b, RL = sec(r)
if a is None: sys.exit('M2_STOP: no single "rpm Add & Delete" line in the reference')
RS = RL[a:b]
print('== reference %s md5 %s: rpm Add & Delete = lines %d-%d (%d lines); ssc lines: %s' % (os.path.basename(REF), md5(r), a + 1, b, len(RS), [l.strip() for l in RS if 'ssc' in l.lower()]))
plan = []
for f in OURS + SHOW:
    p = os.path.join(D, f)
    if not os.path.exists(p): print('-- %s: not found' % f); continue
    t = open(p).read(); x, y, L = sec(t)
    if x is None: print('-- %s: STOP no single "rpm Add & Delete" line' % f); plan = None if f in OURS else plan; continue
    S = L[x:y]; d = list(difflib.unified_diff(S, RS, 'this', 'reference', n=0, lineterm=''))
    print('-- %s md5 %s: section %d lines, ssc lines %s, diff to reference: %d lines' % (f, md5(t), len(S), [l.strip() for l in S if 'ssc' in l.lower()], len(d)))
    for l in d[:40]: print('      ' + l[:200])
    if f in OURS and plan is not None and d: plan.append((f, p, t, L, x, y))
if plan is None: sys.exit('M2_STOP: nothing written')
if not plan: sys.exit('M2_DONE: A/B/C sections already equal the reference, nothing written')
if len(plan) != 3: sys.exit('M2_STOP: only %d of 3 LLVM-line manifests differ; nothing written, tell the LLVM PM' % len(plan))
for f, p, t, L, x, y in plan:
    N = L[:x] + RS + L[y:]; n = '\n'.join(N)
    if fp(n) != fp(t): sys.exit('M2_STOP: depot lines would change in %s; nothing more written' % f)
    bk = p + '.bak-m2-' + time.strftime('%Y%m%dT%H%M%S'); shutil.copy2(p, bk); open(p, 'w').write(n)
    print('== written %s: md5 %s -> %s, depot fingerprint unchanged %s, depot lines %d (backup %s)' % (f, md5(t), md5(n), fp(n), sum(bool(re.search(r'/\.\.\.@', l)) for l in N), os.path.basename(bk)))
print('M2_DONE')
PY
