#!/usr/bin/env python3
# x20_fn.py <old.ko> <new.ko>: per differing function, is the difference only layout? ARM-mode words are compared after masking
# B/BL/BLX immediates (branch distances change when code before them moves) and words carrying a relocation (REL addend in place;
# the relocation type+symbol is compared instead). Prints REAL for functions that still differ, with the relocation symbols added/removed.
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
        if s[1] == 9: rel[s[7]] = {o: (i & 0xff, syms[i >> 8][0]) for o, i in (struct.unpack_from('<II', b, s[4] + k * 8) for k in range(s[5] // 8))}
    fn = {}
    for n, v, size, t, shn in syms:
        if t == 2 and shn < num and sh[shn][2] & 4:
            s = sh[shn]; th = v & 1; v &= ~1; code = b[s[4] + v:s[4] + v + size]; r = rel.get(shn, {})
            words = []; rs = []
            for o in range(0, size - size % 4, 4):
                w, = struct.unpack_from('<I', code, o)
                if v + o in r: rs.append(r[v + o]); words.append(('R',) + r[v + o]); continue
                if not th and (w >> 25) & 7 == 5: w &= 0xff000000
                words.append(w)
            fn[n] = (code, tuple(words), size, th, sorted(set(x[1] for x in rs)))
    return fn
a, c = load(sys.argv[1]), load(sys.argv[2])
d = [n for n in sorted(set(a) | set(c)) if (a.get(n) or (None,))[0] != (c.get(n) or (None,))[0]]
real = [n for n in d if n not in a or n not in c or a[n][1] != c[n][1]]
print('   differing functions %d: layout-only %d, REAL %d' % (len(d), len(d) - len(real), len(real)))
for n in real:
    if n not in a or n not in c: print('     REAL %-45s %s' % (n, 'new' if n not in a else 'removed')); continue
    print('     REAL %-45s size %d -> %d%s  calls/refs +%s -%s' % (n, a[n][2], c[n][2], ' thumb' if c[n][3] else '',
          sorted(set(c[n][4]) - set(a[n][4]))[:6], sorted(set(a[n][4]) - set(c[n][4]))[:6]))
