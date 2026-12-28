#!/usr/bin/env python3
# x38 (read-only, no sudo): why ld.lld and GNU ld differ (s121 builds, same source/compiler/MLGO), to make ld.lld at least as good:
#  1 kernel compression type; per-section raw / compressed size (perf vmlinux, lld vs bfd); flat image (objcopy -O binary equivalent)
#    compressed with the kernel's algorithm -> explains the zImage gap
#  2 merged strings: __ksymtab_strings and .rodata string content - distinct strings, duplicates, tail-mergeable bytes, order
#  3 in-tree modules: per-section totals lld vs bfd (which sections make GNU ld modules +38 KB)
import os, sys, glob, struct, subprocess, collections, shutil, zlib
try:
    import lzma
except ImportError:
    lzma = None
ROOT = '/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/gbs'; W21 = sorted(glob.glob(ROOT + '/s121-*'))[-1]; W19 = sorted(glob.glob(ROOT + '/s119-*'))[-1]
print('s121 %s' % W21)
def elf(p):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    nm = lambda o: d[S[si][4] + o:d.index(b'\0', S[si][4] + o)].decode('latin1')
    return d, [dict(name=nm(s[0]), type=s[1], flags=s[2], addr=s[3], off=s[4], size=s[5], align=s[8], entsize=s[9]) for s in S]
cfg = open(W19 + '/custom/x/usr/include/kernel_header/perf/.config').read()
comp = [l for l in cfg.split('\n') if l.startswith('CONFIG_KERNEL_') and l.endswith('=y') and any(k in l for k in ('GZIP', 'LZO', 'LZ4', 'XZ', 'LZMA', 'ZSTD', 'BZIP2'))]
print('== 1 kernel compression: %s' % comp)
tool = None
for c, cmd in (('LZO', ['lzop', '-9', '-c']), ('LZ4', ['lz4', '-l', '-9', '-c']), ('ZSTD', ['zstd', '-19', '-c']), ('BZIP2', ['bzip2', '-9', '-c'])):
    if comp and c in comp[0] and shutil.which(cmd[0]): tool = cmd
def csize(b):
    out = {'gzip9': len(zlib.compress(b, 9))}
    if lzma: out['xz'] = len(lzma.compress(b, preset=6))
    elif shutil.which('xz'): out['xz'] = len(subprocess.run(['xz', '-6', '-c'], input=b, capture_output=True).stdout)
    if tool: out[tool[0]] = len(subprocess.run(tool, input=b, capture_output=True).stdout)
    return out
V = {}
for side in ('lld', 'bfd'):
    p = sorted(glob.glob('%s/%s/vm/*perf*vmlinux' % (W21, side)))[0]; V[side] = elf(p)
rows = []
for side in ('lld', 'bfd'):
    d, S = V[side]; secs = [s for s in S if s['flags'] & 2 and s['type'] == 1 and s['size']]
    lo = min(s['addr'] for s in secs); hi = max(s['addr'] + s['size'] for s in secs); img = bytearray(hi - lo)
    for s in secs: img[s['addr'] - lo:s['addr'] - lo + s['size']] = d[s['off']:s['off'] + s['size']]
    V[side] = (d, S, bytes(img)); print('   %s flat image (PROGBITS, gaps zero-filled) %d B -> %s' % (side, len(img), csize(bytes(img))))
print('-- per section: raw (lld / bfd) and gzip-9 compressed (lld / bfd), sections >= 16 KB or differing')
L = {s['name']: s for s in V['lld'][1] if s['flags'] & 2 and s['type'] == 1}; B = {s['name']: s for s in V['bfd'][1] if s['flags'] & 2 and s['type'] == 1}
tot = collections.Counter()
for n in sorted(set(L) | set(B), key=lambda n: -L.get(n, B.get(n))['size']):
    a = L.get(n); b = B.get(n)
    ra = V['lld'][0][a['off']:a['off'] + a['size']] if a else b''; rb = V['bfd'][0][b['off']:b['off'] + b['size']] if b else b''
    ca, cb = len(zlib.compress(ra, 9)), len(zlib.compress(rb, 9)); tot['ca'] += ca; tot['cb'] += cb
    if len(ra) >= 16384 or len(ra) != len(rb) or ca != cb:
        print('   %-24s raw %10d %10d  same bytes %-5s  gz %9d %9d (%+d)' % (n[:24], len(ra), len(rb), ra == rb, ca, cb, cb - ca))
print('   sum of per-section gzip: lld %d  bfd %d  (%+d)' % (tot['ca'], tot['cb'], tot['cb'] - tot['ca']))
print('== 2 merged strings')
for n in ('__ksymtab_strings', '.rodata'):
    for side in ('lld', 'bfd'):
        d, S, img = V[side]; s = [x for x in S if x['name'] == n][0]; blob = d[s['off']:s['off'] + s['size']]
        if n == '__ksymtab_strings': strs = [x for x in blob.split(b'\0') if x]
        else:
            import re; strs = [m.group(0) for m in re.finditer(rb'[\x09\x0a\x20-\x7e\x01-\x07]{4,}(?=\x00)', blob)]
        dist = set(strs); dup = len(strs) - len(dist)
        rv = sorted(x[::-1] for x in dist); tail = [rv[i] for i in range(len(rv) - 1) if rv[i + 1].startswith(rv[i])]
        print('   %-18s %s: strings %d, distinct %d, duplicates %d, proper-suffix strings %d (%d B incl. NUL)%s' % (n, side, len(strs), len(dist), dup, len(tail), sum(len(x) + 1 for x in tail),
              ('  first: ' + ' | '.join(x.decode('latin1')[:24] for x in strs[:6])) if n == '__ksymtab_strings' else ''))
print('== 3 in-tree modules (perf): per-section totals lld vs bfd')
T = {}
for side in ('lld', 'bfd'):
    c = collections.Counter(); n = 0
    for p in glob.glob('%s/%s/x/**/*.ko' % (W21, side), recursive=True):
        d, S = elf(p); n += 1
        for s in S:
            if s['flags'] & 2 and s['size']:
                k = s['name'] if not s['name'].startswith(('.text.', '.rodata.', '.data.', '.bss.')) or s['name'].startswith(('.rodata.str', '.rodata.cst')) else s['name'].split('.')[1] and '.' + s['name'].split('.')[1] + '.*'
                c[k] += s['size']
    T[side] = c; print('   %s: %d .ko' % (side, n))
for k in sorted(set(T['lld']) | set(T['bfd']), key=lambda k: -abs(T['bfd'][k] - T['lld'][k]))[:20]:
    if T['bfd'][k] != T['lld'][k]: print('   %-28s lld %10d  bfd %10d  %+d' % (k[:28], T['lld'][k], T['bfd'][k], T['bfd'][k] - T['lld'][k]))
print('X38_DONE')
