[ "$(hostname)" = riscv-Alienware-Aurora-R16 ] || { echo "STOP: not the GCC server"; false; } && python3 - <<'PY' 2>&1 | tee /tmp/x44.txt
# x44: is A = (the O2 manifest whose QB built images) + our shelves only? And how does MODS differ? Read-only. Output also /tmp/x44.txt
import hashlib, os, re
D = '/home1/chengkai/vd_tree/qb_manifest'
def dep(f):
    L = open(os.path.join(D, f)).read().split('\n'); i1 = L.index('SHELVE LIST:')
    pk = {l.strip().split('/...@')[0]: l.strip() for l in L[:i1] if '/...@' in l}
    sh = {l.strip().split('/...@')[0]: l.strip() for l in L[i1:] if '/...@' in l}
    url = sorted({u for l in L for u in re.findall(r'https?://\S+', l)})
    return pk, sh, url
R = 'X24UL_O2_QB.txt'
for f in ('X24UL_O2_LLVMK_CustomMLGO_obs1225_QB.txt', 'X24UL_O2_MODS_bbs1223_QB.txt', 'X24UL_O2_bbs1223_QB.txt'):
    if not os.path.exists(os.path.join(D, f)): print('-- %s not found' % f); continue
    (rp, rs, ru), (p, s, u) = dep(R), dep(f)
    print('== %s vs %s' % (f, R))
    print('   PACKAGE lines: %d vs %d; only here %d, only in ref %d, same path other CL %d' % (len(p), len(rp), len(set(p) - set(rp)), len(set(rp) - set(p)), sum(p[k] != rp[k] for k in set(p) & set(rp))))
    for k in sorted(set(p) ^ set(rp))[:10]: print('      %s %s' % ('+' if k in p else '-', (p.get(k) or rp.get(k))[-100:]))
    for k in sorted(k for k in set(p) & set(rp) if p[k] != rp[k])[:10]: print('      ~ %s  ref @%s' % (p[k][-100:], rp[k].rsplit('@', 1)[1]))
    print('   SHELVE lines: %d vs %d; only here %d, only in ref %d' % (len(s), len(rs), len(set(s) - set(rs)), len(set(rs) - set(s))))
    for k in sorted(set(s) - set(rs))[:40]: print('      + %s' % s[k][-110:])
    for k in sorted(set(rs) - set(s))[:10]: print('      - %s' % rs[k][-110:])
    print('   URLs only here: %s' % sorted(set(u) - set(ru))); print('   URLs only in ref: %s' % sorted(set(ru) - set(u)))
print('X44_DONE')
PY
