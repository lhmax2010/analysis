[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && /usr/bin/python3 - <<'PY' 2>&1 | tee /tmp/x41.txt
# x41: the image (mic) stage only. 16 = A (vdlinux 14604996), 17 = C (14605669), 18 = B (14605003). Read-only. Output also in /tmp/x41.txt
import re, collections
D = '/home1/chengkai/vd-tree/logs/full-log (%d).txt'
strong = re.compile(r'(Error <|\berror:|ERROR|conflicts with|nothing provides|is needed by|not installable|cannot install|Unable to|Problem \d|'
                    r'Traceback|No such file|Failed to|failed to|no package provides|Requires:|Unresolved|Bad exit|returned non-zero)')
macro = re.compile(r'^\s*-?\d+: |^%|^\s*%\{|BUG: \'|WARNING No matching')
for n, tag in ((16, 'A CustomMLGO'), (17, 'C CustomMLGO+GNU ld'), (18, 'B OfficialMLGO')):
    L = open(D % n, errors='replace').read().split('\n')
    cr = [i for i, l in enumerate(L) if re.search(r'\bmic\s+(cr|create)\b|mic\.py|/usr/bin/mic\b', l)]
    st = [i for i, l in enumerate(L) if re.search(r'\bmic\b|Execute_mic|\.ks\b', l)]
    s0 = cr[0] if cr else (max(0, st[-1] - 6000) if st else max(0, len(L) - 6000))
    print('=' * 100); print('== log %d = %s: %d lines; image stage starts at line %d (%s)' % (n, tag, len(L), s0 + 1, L[s0][:160]))
    hits = [i for i in range(s0, len(L)) if strong.search(L[i]) and not macro.search(L[i])]
    keys = collections.Counter(re.sub(r'\d+', '#', L[i].strip())[:200] for i in hits)
    print('   strong error lines in the image stage: %d, distinct %d' % (len(hits), len(keys)))
    for k, c in keys.most_common(30): print('   %4d x %s' % (c, k))
    if n == 16:
        print('   -- first 12 strong hits with context (log 16 only):')
        shown = set()
        for i in hits:
            k = re.sub(r'\d+', '#', L[i].strip())[:200]
            if k in shown: continue
            shown.add(k)
            for j in range(max(s0, i - 3), min(len(L), i + 4)): print('   %7d%s %s' % (j + 1, '>' if j == i else ':', L[j][:300]))
            print('   ' + '-' * 30)
            if len(shown) >= 12: break
        print('   -- last 40 lines of log 16:')
        for j in range(max(0, len(L) - 41), len(L)): print('   %7d: %s' % (j + 1, L[j][:300]))
print('X41_DONE')
PY
