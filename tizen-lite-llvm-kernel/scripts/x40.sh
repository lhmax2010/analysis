[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && /usr/bin/python3 - <<'PY' 2>&1 | tee /tmp/x40.txt
# x40: why did mic fail? Read-only scan of the 3 QB full logs in /home1/chengkai/vd-tree/logs. Output also in /tmp/x40.txt
import glob, re, collections
pat = re.compile(r'(error|fail|conflict|nothing provides|not found|unable|cannot|can\'t|requires|no package|unresolv|traceback|exception|no space|denied)', re.I)
noise = re.compile(r'(warning: |\-Werror|error\.h|errors?\.(c|o|h)|_error\b|liberror|failsafe|failover|/fail|-fail|error_|_fail)', re.I)
for f in sorted(glob.glob('/home1/chengkai/vd-tree/logs/full-log*.txt')):
    L = open(f, errors='replace').read().split('\n')
    ids = collections.OrderedDict()
    for l in L[:4000]:
        for m in re.findall(r'(b\d{3}/\d{8}|RELEASE_\d{8}\.\d+|X24UL_[A-Za-z0-9_]+_QB\.txt|tizen-10\.[01]-base[-a-z]*-standard_\d{8}\.\d+|vdlinux/\.\.\.@\d+)', l): ids[m] = 1
    print('=' * 100); print('== %s  (%d lines)  ids: %s' % (f.rsplit('/', 1)[1], len(L), ' '.join(list(ids)[:12])))
    mic = [i for i, l in enumerate(L) if re.search(r'\bmic\b|Execute_mic|\.ks\b', l)]
    print('   first/last mic-related line: %s' % (str((mic[0] + 1, mic[-1] + 1)) if mic else 'none',))
    start = mic[0] if mic else 0
    seen = collections.Counter(); shown = 0
    for i in range(start, len(L)):
        l = L[i]
        if not pat.search(l) or noise.search(l): continue
        key = re.sub(r'\d+', '#', re.sub(r'^\S+\s+\S+\s+', '', l.strip()))[:160]
        seen[key] += 1
        if seen[key] > 1 or shown >= 25: continue
        shown += 1
        for j in range(max(start, i - 1), min(len(L), i + 3)):
            print('   %7d%s %s' % (j + 1, '>' if j == i else ':', L[j][:260]))
        print('   ' + '-' * 40)
    print('   distinct error-like messages after the first mic line: %d (top 15 by count):' % len(seen))
    for k, c in seen.most_common(15): print('   %5d x %s' % (c, k))
print('X40_DONE')
PY
