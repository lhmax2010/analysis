#!/usr/bin/env python3
# s108_cmp.py <old RPMS dir> <new RPMS dir> <tmp>: per package, compare every .ko: executable sections (bytes) + their relocations
# (offset, type, symbol name). "same" = the machine code is identical; data sections (strings, build dates) are not compared.
import os, sys, glob, struct, subprocess, shutil
O, N, T = sys.argv[1:4]
def name(r): return subprocess.run(['rpm', '-qp', '--qf', '%{NAME}', r], capture_output=True, text=True).stdout.strip()
def ex(r, d):
    os.makedirs(d, exist_ok=True); subprocess.run('cd "%s" && rpm2cpio "%s" | cpio -idmu --quiet 2>/dev/null' % (d, r), shell=True)
    return {os.path.relpath(os.path.join(a, f), d): os.path.join(a, f) for a, _, fs in os.walk(d) for f in fs if f.endswith('.ko')}
def elf(p):
    b = open(p, 'rb').read()
    if b[:4] != b'\x7fELF' or b[4] != 1: return None
    shoff, = struct.unpack_from('<I', b, 0x20); es, num, sx = struct.unpack_from('<HHH', b, 0x2e)
    sh = [struct.unpack_from('<10I', b, shoff + i * es) for i in range(num)]
    nm = lambda o, base: b[base + o:b.index(b'\0', base + o)].decode('latin1')
    names = [nm(s[0], sh[sx][4]) for s in sh]; out = {}
    for i, s in enumerate(sh):
        if s[1] == 1 and s[2] & 4: out[names[i]] = b[s[4]:s[4] + s[5]]
        if s[1] == 9 and s[7] < num and sh[s[7]][1] == 1 and sh[s[7]][2] & 4:
            st, sr = sh[s[6]], sh[sh[s[6]][6]]; rel = []
            for k in range(s[5] // 8):
                off, info = struct.unpack_from('<II', b, s[4] + k * 8)
                n0, _, _, inf, _, shn = struct.unpack_from('<IIIBBH', b, st[4] + (info >> 8) * 16)
                rel.append((off, info & 0xff, nm(n0, sr[4]) if n0 else 'SEC:' + (names[shn] if shn < num else '?')))
            out[names[i]] = tuple(rel)
    return out
old = {}
for r in glob.glob(O + '/*.armv7l.rpm'): old[name(r)] = r
for r in sorted(glob.glob(N + '/*.armv7l.rpm')):
    n = name(r)
    if n.startswith('tztv-kernel') or 'debuginfo' in n or 'debugsource' in n: continue
    kn = ex(r, '%s/n/%s' % (T, n))
    if not kn: continue
    if n not in old: print('   %-44s ko %3d  NO s104 BASELINE (s104 failed)' % (n, len(kn))); continue
    ko = ex(old[n], '%s/o/%s' % (T, n)); same = 0; diff = []
    for rel, p in sorted(kn.items()):
        if rel not in ko: diff.append(rel + ' (new)'); continue
        a, c = elf(ko[rel]), elf(p)
        if a == c: same += 1
        else: diff.append('%s: %s' % (os.path.basename(rel), ','.join(sorted(k for k in set(a) | set(c) if a.get(k) != c.get(k)))[:120]))
    print('   %-44s ko %3d  same code %3d  %s' % (n, len(kn), same, ('DIFF ' + ' | '.join(diff[:4])) if diff else ''))
shutil.rmtree(T, ignore_errors=True)
