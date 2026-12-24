#!/usr/bin/env python3
# x19_fn.py <old.ko> <new.ko>: which functions differ (bytes + relocations relative to the function start)
import sys, struct
def load(p):
    b = open(p, 'rb').read(); shoff, = struct.unpack_from('<I', b, 0x20); es, num, sx = struct.unpack_from('<HHH', b, 0x2e)
    sh = [struct.unpack_from('<10I', b, shoff + i * es) for i in range(num)]
    nm = lambda o, base: b[base + o:b.index(b'\0', base + o)].decode('latin1'); names = [nm(s[0], sh[sx][4]) for s in sh]
    st = next(s for s in sh if s[1] == 2); sr = sh[st[6]]; syms = []
    for k in range(st[5] // 16):
        n0, val, size, inf, _, shn = struct.unpack_from('<IIIBBH', b, st[4] + k * 16)
        syms.append((nm(n0, sr[4]) if n0 else 'SEC:' + (names[shn] if shn < num else '?'), val, size, inf & 15, shn))
    rel = {}
    for s in sh:
        if s[1] == 9: rel[s[7]] = [(o, i & 0xff, syms[i >> 8][0]) for o, i in (struct.unpack_from('<II', b, s[4] + k * 8) for k in range(s[5] // 8))]
    fn = {}
    for n, v, size, t, shn in syms:
        if t == 2 and shn < num and sh[shn][2] & 4:
            s = sh[shn]; v &= ~1
            fn[n] = (b[s[4] + v:s[4] + v + size], tuple((o - v, ty, x) for o, ty, x in rel.get(shn, []) if v <= o < v + size), size)
    return fn
a, c = load(sys.argv[1]), load(sys.argv[2])
d = [n for n in sorted(set(a) | set(c)) if a.get(n, (None,))[:2] != c.get(n, (None,))[:2]]
print('   functions: old %d new %d; differing %d' % (len(a), len(c), len(d)))
for n in d[:25]: print('     %-50s old %s new %s%s' % (n, a[n][2] if n in a else '-', c[n][2] if n in c else '-', '  (same bytes, relocs differ)' if n in a and n in c and a[n][0] == c[n][0] else ''))
