#!/bin/bash
# x34 (read-only, no sudo): Multi-Select selector names, two independent ways.
#  1 offline: the selector fed to the model is MD5(name) as two uint64 (low = digest bytes 0-7, high = 8-15, little endian);
#    the combined policy compares it with constants of its sub-model names -> search those bytes (8-byte and 4-byte pieces) of many
#    candidate names in InlinerSizeModel.o of r20/HQ 14598561 and r21 (armv7l + x86_64 tarballs).
#  2 compile test with the x86 clang of clang-accel, run through the /emul loader that qemu-accel-x86_64-armv7l provides (x33: rc 127).
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
G=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/gbs; P="p4 -c DEV-Toolchain-Tizen_Lite"; L='//TIZEN/[MAIN]/[BASE2027_Prj]/[INT]/platform/upstream/llvm-22'
O="env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY osc -A http://168.219.245.220:80"; PRJ=Tizen:10.0:Base:Dev:LLVM
T=$(mktemp -d $G/x34-XXXX); trap 'rm -rf "${T:?}"' EXIT
exec > >(tee /tmp/x34.txt) 2>&1
for a in armv7l x86_64; do $O cat -r 21 $PRJ llvm mlgo_inliner_$a.tar.gz > $T/r21_$a.tgz 2>/dev/null; $P print -q "$L/packaging/mlgo_inliner_$a.tar.gz@14598561" > $T/r20_$a.tgz 2>/dev/null; done
for f in $T/*.tgz; do d=${f%.tgz}; mkdir -p $d; tar -C $d -xzf $f 2>/dev/null; done
echo "== 1 offline MD5 search in InlinerSizeModel.o"
python3 - $T <<'PY'
import sys, glob, hashlib, itertools, re
T = sys.argv[1]
objs = {p.split('/')[-2]: open(p, 'rb').read() for p in sorted(glob.glob(T + '/*/InlinerSizeModel.o'))}
w1 = ['official', 'custom', 'vd', 'sr', 'reference', 'ref', 'default', 'base', 'baseline', 'kernel', 'vd_kernel', 'new', 'old', 'orig', 'original',
      'trained', 'retrained', 'samsung', 'tizen', 'upstream', 'google', 'size', 'oz', 'policy', 'model', 'inliner', 'combined', 'full', 'full_kernel',
      'customized', 'vendor', 'sr_kernel', 'sr_custom', 'vd_official', 'vd_custom', 'a', 'b', 'first', 'second', 'primary', 'secondary', 'mlgo', 'release']
cands = set()
for w in w1:
    for v in (w, w.capitalize(), w.upper()):
        cands.add(v)
        for s in ('_policy', '-policy', '_model', '-model', '_inliner', 'Policy', 'Model', '_saved_policy', '/saved_policy', '_size'): cands.add(v + s)
        for i in range(4): cands.update({v + str(i), v + '_' + str(i), v + '-' + str(i)})
for i in range(10): cands.update({str(i), 'policy%d' % i, 'policy_%d' % i, 'model%d' % i, 'model_%d' % i, 'p%d' % i, 'm%d' % i})
for a, b in itertools.product(['official', 'custom', 'vd', 'sr', 'reference'], ['kernel', 'inliner', 'size', 'oz']): cands.update({a + '_' + b, a + '-' + b, a + b})
print('   candidates %d, objects %s' % (len(cands), ', '.join('%s %d B' % (k, len(v)) for k, v in objs.items())))
hits = []
for c in sorted(cands):
    dg = hashlib.md5(c.encode()).digest(); lo, hi = dg[:8], dg[8:]
    for k, o in objs.items():
        f8 = (lo in o, hi in o); f4 = sum(x in o for x in (lo[:4], lo[4:], hi[:4], hi[4:]))
        if any(f8) or f4 >= 3: hits.append((c, k, f8, f4))
for c, k, f8, f4 in hits: print('   HIT %-28s in %-12s low8 %s high8 %s  4-byte pieces %d/4' % (c, k, f8[0], f8[1], f4))
print('   names found: %s' % (' '.join(sorted(set(h[0] for h in hits))) or 'none'))
open(T + '/found.txt', 'w').write(' '.join(sorted(set(h[0] for h in hits))))
# also list 16-byte-aligned uint64 pairs that look like constants next to each other in .rodata-like areas: count only
PY
echo "== 2 compile test (clang-accel x86 clang + qemu-accel /emul loader)"
cat > $T/t.c <<'C'
struct dev { int id, flags, refs; unsigned long state; char name[16]; struct dev *next; };
static int g_dbg, g_cnt; static struct dev *g_list;
static inline int dev_ok(const struct dev *d) { return d && d->refs > 0 && !(d->flags & 4); }
static int dev_hash(const char *s) { int h = 5381; while (*s) h = h * 33 + *s++; return h & 1023; }
static void dev_log(const struct dev *d, int lvl) { if (g_dbg > lvl) g_cnt += d->id + dev_hash(d->name); }
static int dev_update(struct dev *d, unsigned long st) { if (!dev_ok(d)) return -22; d->state = st; dev_log(d, 2); return 0; }
static int dev_walk(int (*fn)(struct dev *, unsigned long), unsigned long st) { int n = 0; for (struct dev *d = g_list; d; d = d->next) n += fn(d, st) == 0; return n; }
static int dev_count_flags(int f) { int n = 0; for (struct dev *d = g_list; d; d = d->next) if (d->flags & f) { n++; dev_log(d, 1); } return n; }
int api_update_all(unsigned long st) { return dev_walk(dev_update, st); }
int api_flags(int a, int b) { return dev_count_flags(a) * 3 + dev_count_flags(b); }
int api_find(const char *n) { int h = dev_hash(n); for (struct dev *d = g_list; d; d = d->next) if (dev_hash(d->name) == h && dev_ok(d)) return d->id; return -2; }
int api_ioctl(int cmd, struct dev *d, unsigned long arg) { switch (cmd) { case 1: return dev_update(d, arg); case 2: return dev_ok(d); case 3: dev_log(d, 0); return 0;
  case 4: return api_find(d->name); case 5: return api_flags((int)arg, d->flags); case 6: return api_update_all(arg); default: return -25; } }
C
: > $T/empty.c
python3 - $T "$(cat $T/found.txt)" <<'PY'
import io, re, os, ssl, sys, gzip, glob, struct, hashlib, subprocess, urllib.request, xml.etree.ElementTree as ET
T, found = sys.argv[1], sys.argv[2].split()
NAMES = list(dict.fromkeys(found + ['official', 'custom', 'Official', 'Custom', 'policy0', 'policy1', 'vd', 'sr', 'reference', 'default']))
op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ssl._create_unverified_context()))
g = lambda u, t=1800: op.open(u, timeout=t).read(); C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'
BASES = [('bbs1223.5', 'http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/'),
         ('obs1225.1', 'http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261225.1/')]
def text(o):
    d = open(o, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    t = [s for s in S if s[2] & 4 and s[5]]; return '%5d B md5 %s' % (sum(s[5] for s in t), hashlib.md5(b''.join(d[s[4]:s[4] + s[5]] for s in t)).hexdigest()[:10])
for tag, b in BASES:
    pk = b + 'repos/base/armv7l/packages/'
    h = [x.find(M + 'location').get('href') for x in ET.fromstring(g(pk + 'repodata/repomd.xml')).findall(M + 'data') if x.get('type') == 'primary'][0]; want = {}
    for ev, el in ET.iterparse(io.BytesIO(gzip.decompress(g(pk + h))), events=('end',)):
        if el.tag == C + 'package':
            n = el.findtext(C + 'name')
            if n in ('clang-accel-x86_64-armv7l', 'qemu-accel-x86_64-armv7l'): want[n] = el.find(C + 'location').get('href')
            el.clear()
    d = '%s/acc_%s' % (T, tag); os.makedirs(d)
    for n, u in sorted(want.items()):
        open(d + '/' + n + '.rpm', 'wb').write(g(pk + u)); subprocess.run('cd %s && rpm2cpio %s.rpm | cpio -idmu --quiet 2>/dev/null' % (d, n), shell=True)
    cl = [p for p in sorted(glob.glob(d + '/emul/usr/bin/clang-[0-9]*')) if os.path.isfile(p) and not os.path.islink(p)]
    ld = [p for p in sorted(glob.glob(d + '/emul/**/ld-linux-x86-64.so*', recursive=True)) if os.path.isfile(os.path.realpath(p))]
    libs = ':'.join(sorted(set(os.path.dirname(p) for p in glob.glob(d + '/emul/**/lib*.so*', recursive=True))))
    print('-- %s: packages %s; clang %s; loader %s' % (tag, ' '.join(os.path.basename(u) for u in want.values()), cl[0][len(d):] if cl else '-', ld[0][len(d):] if ld else '-'))
    if not cl or not ld: continue
    run = lambda a: subprocess.run('%s --library-path %s %s %s' % (ld[0], libs, cl[0], a), shell=True, capture_output=True, text=True)
    r = run('--version'); print('   --version rc %d: %s' % (r.returncode, (r.stdout or r.stderr).strip().split('\n')[0][:150]))
    for x in run('-mllvm -help-hidden -c -o /dev/null --target=arm-linux-gnueabi -x c %s/empty.c' % T).stdout.split('\n'):
        if re.search(r'ml-inliner|model-selector|regalloc-enable-advisor', x): print('   opt: ' + x.strip()[:150])
    k = '--target=arm-linux-gnueabi -march=armv7-a -marm -mfloat-abi=soft -O2 -ffreestanding -fno-builtin -c'
    tests = [('no MLGO', 't.c', ''), ('Kconfig probe, no selector', 'empty.c', '-mllvm -enable-ml-inliner=release'), ('ML inliner, no selector', 't.c', '-mllvm -enable-ml-inliner=release')]
    tests += [('selector=%s' % n, 't.c', '-mllvm -enable-ml-inliner=release -mllvm -ml-inliner-model-selector=%s' % n) for n in NAMES]
    tests += [('Kconfig probe selector=%s' % n, 'empty.c', '-mllvm -enable-ml-inliner=release -mllvm -ml-inliner-model-selector=%s' % n) for n in NAMES[:3]]
    tests += [('regalloc advisor', 't.c', '-mllvm -regalloc-enable-advisor=release')]
    for lab, src, extra in tests:
        o = T + '/o.o'
        if os.path.exists(o): os.remove(o)
        r = run('%s %s/%s %s -o %s' % (k, T, src, extra, o)); e = [x for x in r.stderr.strip().split('\n') if x][-1:] or ['']
        print('   %-38s rc %d  %s %s' % (lab, r.returncode, text(o) if r.returncode == 0 and src == 't.c' else '', '' if r.returncode == 0 else e[0][:160]))
PY
echo X34_DONE
