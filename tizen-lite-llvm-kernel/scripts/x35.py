#!/usr/bin/env python3
# x35 (read-only, no sudo): kernel + kernel-module size table for the evaluation report (HQ: "+kernel module effect (size reduction rate)").
# Usage: python3 x35.py LABEL=REPO_URL [LABEL=REPO_URL ...] [lsmod=FILE]
#   REPO_URL = a product repo .../repos/product/armv7l/packages/ (release or QB output). The FIRST label is the baseline for the rates
#   (use the GCC O2 reference image). lsmod=FILE (optional): board `lsmod` output -> also the totals over the modules loaded on the board.
# Per .ko (PERF-image set: perf variant where a package has variants): file size, loaded size = linux-6.12 module layout (core text /
# rodata / ro_after_init / data incl. kallsyms copy without mapping symbols, each page-aligned = lsmod size; .init* freed). Kernel: perf
# uImage / zImage from tztv-kernel-perf. Rates = (variant - baseline) / baseline.
import os, re, io, sys, ssl, glob, gzip, struct, subprocess, collections, urllib.request, xml.etree.ElementTree as ET
args = [a for a in sys.argv[1:] if '=' in a]; REPOS = [(a.split('=', 1)[0], a.split('=', 1)[1].rstrip('/') + '/') for a in args if not a.startswith('lsmod=')]
LSMOD = next((a.split('=', 1)[1] for a in args if a.startswith('lsmod=')), None)
if len(REPOS) < 2: sys.exit('usage: x35.py BASE=url VARIANT=url [...] [lsmod=file]')
X = '/tmp/x35w'; os.makedirs(X, exist_ok=True)
op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ssl._create_unverified_context()))
get = lambda u, t=1800: op.open(u, timeout=t).read(); C = '{http://linux.duke.edu/metadata/common}'; MD = '{http://linux.duke.edu/metadata/repo}'; F = '{http://linux.duke.edu/metadata/filelists}'
def meta(base):
    loc = {d.get('type'): d.find(MD + 'location').get('href') for d in ET.fromstring(get(base + 'repodata/repomd.xml')).findall(MD + 'data')}
    href = {}; name = {}
    for ev, el in ET.iterparse(io.BytesIO(gzip.decompress(get(base + loc['primary']))), events=('end',)):
        if el.tag == C + 'package':
            if el.findtext(C + 'arch') in ('armv7l', 'noarch'): pid = el.findtext(C + 'checksum'); href[pid] = el.find(C + 'location').get('href'); name[pid] = el.findtext(C + 'name')
            el.clear()
    ko = set()
    for ev, el in ET.iterparse(io.BytesIO(gzip.decompress(get(base + loc['filelists']))), events=('end',)):
        if el.tag == F + 'package':
            if el.get('pkgid') in name and any(f.text and f.text.endswith('.ko') for f in el.findall(F + 'file')): ko.add(el.get('pkgid'))
            el.clear()
    return {name[p]: base + href[p] for p in ko if not re.search(r'debug', name[p])}, {name[p]: base + href[p] for p in name if name[p] == 'tztv-kernel-perf'}
def elf(p):
    d = open(p, 'rb').read()
    if d[:4] != b'\x7fELF' or d[4] != 1: return None
    so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    nm = lambda b, o: d[b + o:d.index(b'\0', b + o)].decode('latin1')
    secs = [dict(name=nm(S[si][4], s[0]), type=s[1], flags=s[2], size=s[5], align=s[8], link=s[6], off=s[4]) for s in S]; syms = []
    for s in secs:
        if s['type'] == 2:
            st = secs[s['link']]['off']
            for i in range(s['size'] // 16):
                a, v, sz, info, oth, shn = struct.unpack_from('<IIIBBH', d, s['off'] + i * 16); syms.append((nm(st, a) if a else '', shn))
    return secs, syms
def runtime(e):
    secs, syms = e; off = collections.Counter()
    for s in secs:
        if not s['flags'] & 2 or not s['size'] or s['name'] == '.data..percpu' or s['name'].startswith('.init'): continue
        t = 'text' if s['flags'] & 4 else ('roai' if s['name'] in ('.data..ro_after_init', '__jump_table') else ('data' if s['flags'] & 1 else 'rodata'))
        al = max(s['align'], 1); off[t] = (off[t] + al - 1) // al * al + s['size']
    n = 1; b = 1
    for name, shn in syms[1:]:
        if not name or shn == 0 or shn >= len(secs): continue
        s = secs[shn]
        if s['flags'] & 2 and s['flags'] & 4 and not s['name'].startswith('.init') and not (name[0] == '$' or name.startswith('.L') or name.startswith('L0')): n += 1; b += len(name) + 1
    off['data'] = (off['data'] + 3) // 4 * 4 + n * 17 + b
    return dict(text=off['text'], rodata=off['rodata'] + off['roai'], data=off['data'], loaded=sum((v + 4095) // 4096 * 4096 for v in off.values() if v))
R = {}
for lab, base in REPOS:
    pk, kp = meta(base); R[lab] = {}; print('== %s: %d module packages, kernel %s' % (lab, len(pk), 'yes' if kp else 'NO'))
    for n, u in list(pk.items()) + list(kp.items()):
        d = '%s/%s/%s' % (X, lab, n)
        if not os.path.isdir(d):
            os.makedirs(d); open(d + '/p.rpm', 'wb').write(get(u)); subprocess.run('cd %s && rpm2cpio p.rpm | cpio -idmu --quiet 2>/dev/null; rm -f p.rpm' % d, shell=True)
        for p in glob.glob(d + '/**/*.ko', recursive=True):
            e = elf(p)
            if e: R[lab][(n, os.path.relpath(p, d))] = dict(runtime(e), file=os.path.getsize(p))
        for f in ('uImage', 'zImage'):
            for p in glob.glob(d + '/perf/' + f): R[lab][('KERNEL', f)] = dict(file=os.path.getsize(p))
labs = [l for l, _ in REPOS]; B = labs[0]
def perfset(keys):  # PERF image: perf variant if a package family has one, else the single package (debug/release variants dropped)
    out = []
    for n, p in keys:
        if n == 'KERNEL': continue
        if re.search(r'-(rel|release|debug|lic-rel)$', n) or '/debug/' in p or '/release/' in p: continue
        out.append((n, p))
    return out
common = [k for k in perfset(R[B]) if all(k in R[l] for l in labs)]
print('== kernel image (perf)'); 
for f in ('uImage', 'zImage'):
    v = [R[l].get(('KERNEL', f), {}).get('file') for l in labs]
    if all(v): print('   %-7s %s' % (f, '  '.join('%s %d (%+.2f%%)' % (l, x, 100.0 * (x - v[0]) / v[0]) for l, x in zip(labs, v))))
loaded = None
if LSMOD and os.path.exists(LSMOD):
    loaded = set(l.split()[0].replace('-', '_') for l in open(LSMOD) if l.strip() and not l.startswith('Module'))
    print('   lsmod: %d modules loaded on the board' % len(loaded))
def tot(keys, lab, m): return sum(R[lab][k][m] for k in keys)
for title, keys in (('all PERF-set .ko present in every image (%d)' % len(common), common),
                    ('loaded on the board (lsmod)', [k for k in common if loaded and os.path.basename(k[1])[:-3].replace('-', '_') in loaded]) if loaded else (None, None)):
    if not keys: continue
    print('== external modules: %s' % title)
    for m, lab in (('file', '.ko file size'), ('text', 'loaded text'), ('rodata', 'loaded rodata'), ('data', 'loaded data+kallsyms'), ('loaded', 'LOADED (page-aligned = lsmod)')):
        v = [tot(keys, l, m) for l in labs]; print('   %-30s %s' % (lab, '  '.join('%s %d (%+.2f%%)' % (l, x, 100.0 * (x - v[0]) / v[0] if v[0] else 0) for l, x in zip(labs, v))))
print('== per module (PERF set): loaded bytes, rate vs %s' % B)
print('   %-48s %s' % ('package:module', '  '.join('%14s' % l for l in labs)))
for k in sorted(common, key=lambda k: -R[B][k]['loaded']):
    v = [R[l][k]['loaded'] for l in labs]
    print('   %-48s %s' % ((k[0] + ':' + os.path.basename(k[1]))[:48], '  '.join('%7d %+6.1f%%' % (x, 100.0 * (x - v[0]) / v[0] if v[0] else 0) for x in v)))
missing = {l: len([k for k in perfset(R[B]) if k not in R[l]]) for l in labs[1:]}
print('   .ko of %s missing in other images: %s' % (B, missing))
print('X35_DONE')
