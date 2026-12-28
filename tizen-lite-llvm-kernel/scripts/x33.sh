#!/bin/bash
# x33 (read-only, no sudo): Multi-Select selector names (MANIFEST-inliner.json of the inliner tarballs) and a working compile test of the
# x86 clang from clang-accel (run through its own /emul loader; x32 got rc 127) for bbs 1223.5 and OBS 1225.1: no selector / each name,
# also the kernel Kconfig probe (cc-option on an empty file). Output /tmp/x33.txt
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
G=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/gbs; P="p4 -c DEV-Toolchain-Tizen_Lite"; L='//TIZEN/[MAIN]/[BASE2027_Prj]/[INT]/platform/upstream/llvm-22'
O="env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY osc -A http://168.219.245.220:80"; PRJ=Tizen:10.0:Base:Dev:LLVM
T=$(mktemp -d $G/x33-XXXX); trap 'rm -rf "${T:?}"' EXIT
exec > >(tee /tmp/x33.txt) 2>&1
echo "== 1 MANIFEST-inliner.json"
$O cat -r 21 $PRJ llvm mlgo_inliner_armv7l.tar.gz > $T/i21.tgz 2>/dev/null; $P print -q "$L/packaging/mlgo_inliner_armv7l.tar.gz@14598561" > $T/i20.tgz 2>/dev/null
$P print -q "$L/packaging/mlgo_inliner_armv7l.tar.gz@14540048" > $T/i48.tgz 2>/dev/null
for t in i48 i20 i21; do mkdir -p $T/$t; tar -C $T/$t -xzf $T/$t.tgz 2>/dev/null; echo "-- $t ($(md5sum < $T/$t.tgz | cut -c1-12))"; cat $T/$t/MANIFEST-inliner.json 2>/dev/null | head -c 1200; echo
  grep -n -i -E 'selector' $T/$t/InlinerSizeModel.h 2>/dev/null | head -6 | cut -c1-160 | sed 's/^/   h: /'; done
$O cat -r 21 $PRJ llvm mlgo_regalloc_armv7l.tar.gz > $T/r.tgz 2>/dev/null; mkdir -p $T/r; tar -C $T/r -xzf $T/r.tgz 2>/dev/null
echo "-- regalloc (r21): $(ls $T/r | tr '\n' ' ')"; cat $T/r/MANIFEST*.json 2>/dev/null | head -c 600; echo; echo "   regalloc selector inputs: $(grep -c -i selector $T/r/*.h 2>/dev/null)"
NAMES=$(python3 - $T/i21/MANIFEST-inliner.json $T/i20/MANIFEST-inliner.json <<'PY'
import sys, json, re
out = []
for p in sys.argv[1:]:
    try: s = open(p).read()
    except Exception: continue
    try:
        def walk(x, k=''):
            if isinstance(x, dict):
                for kk, v in x.items(): walk(v, kk); (re.search('select|model|name|variant', kk, re.I) and isinstance(v, dict)) and out.extend(v.keys())
            elif isinstance(x, list):
                for v in x: walk(v, k)
            elif isinstance(x, str) and re.search('select|name|variant|model', k, re.I) and re.match(r'^[A-Za-z][\w.-]{1,30}$', x): out.append(x)
        walk(json.loads(s))
    except Exception: pass
    out += re.findall(r'"([A-Za-z][\w.-]{1,30})"\s*:\s*"?(?:official|custom)', s)
print(' '.join(dict.fromkeys(out + ['official', 'custom', 'Official', 'Custom', 'reference', 'sr', 'vd', 'base', 'kernel', 'default'])))
PY
)
echo "   names to test: $NAMES"
echo "== 2 compile test (x86 clang of clang-accel via its /emul loader)"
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
python3 - $T "$NAMES" <<'PY'
import io, re, os, ssl, sys, gzip, glob, struct, hashlib, subprocess, urllib.request, xml.etree.ElementTree as ET
T, NAMES = sys.argv[1], sys.argv[2].split()
op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ssl._create_unverified_context()))
g = lambda u, t=1800: op.open(u, timeout=t).read(); C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'
BASES = [('bbs1223.5', 'http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/'),
         ('obs1225.1', 'http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261225.1/')]
def text(o):
    d = open(o, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    t = [s for s in S if s[2] & 4 and s[5]]; return '%5d B md5 %s' % (sum(s[5] for s in t), hashlib.md5(b''.join(d[s[4]:s[4] + s[5]] for s in t)).hexdigest()[:10])
for tag, b in BASES:
    pk = b + 'repos/base/armv7l/packages/'
    h = [x.find(M + 'location').get('href') for x in ET.fromstring(g(pk + 'repodata/repomd.xml')).findall(M + 'data') if x.get('type') == 'primary'][0]; u = None
    for ev, el in ET.iterparse(io.BytesIO(gzip.decompress(g(pk + h))), events=('end',)):
        if el.tag == C + 'package':
            if el.findtext(C + 'name') == 'clang-accel-x86_64-armv7l': u = el.find(C + 'location').get('href')
            el.clear()
    d = '%s/acc_%s' % (T, tag); os.makedirs(d); open(d + '/a.rpm', 'wb').write(g(pk + u)); subprocess.run('cd %s && rpm2cpio a.rpm | cpio -idmu --quiet 2>/dev/null' % d, shell=True)
    cl = [p for p in sorted(glob.glob(d + '/emul/usr/bin/clang-[0-9]*')) if os.path.isfile(p) and not os.path.islink(p)] or sorted(glob.glob(d + '/emul/usr/bin/clang*'))
    ld = sorted(glob.glob(d + '/emul/**/ld-linux-x86-64.so*', recursive=True))
    libs = ':'.join(sorted(set(os.path.dirname(p) for p in glob.glob(d + '/emul/**/*.so*', recursive=True))))
    print('-- %s: clang %s, loader %s' % (tag, cl[0][len(d):] if cl else '-', ld[0][len(d):] if ld else '-'))
    print('   file: %s' % subprocess.run(['file', '-b', os.path.realpath(cl[0])], capture_output=True, text=True).stdout.strip()[:160])
    base = (ld[0] + ' --library-path ' + libs + ' ') if ld else ('LD_LIBRARY_PATH=' + libs + ' ')
    run = lambda a: subprocess.run(base + cl[0] + ' ' + a, shell=True, capture_output=True, text=True)
    r = run('--version'); print('   --version rc %d: %s' % (r.returncode, (r.stdout or r.stderr).split('\n')[0][:150]))
    opts = [x.strip()[:150] for x in run('-mllvm -help-hidden -c -o /dev/null --target=arm-linux-gnueabi -x c %s/empty.c' % T).stdout.split('\n') if re.search(r'ml-inliner|model-selector|regalloc-enable-advisor', x)]
    for x in opts: print('   opt: ' + x)
    k = '--target=arm-linux-gnueabi -march=armv7-a -marm -mfloat-abi=soft -O2 -ffreestanding -fno-builtin -c'
    for lab, src, extra in [('no MLGO', 't.c', ''), ('Kconfig probe, no selector (empty.c)', 'empty.c', '-mllvm -enable-ml-inliner=release'), ('ML inliner, no selector', 't.c', '-mllvm -enable-ml-inliner=release')] + \
            [('selector=%s' % n, 't.c', '-mllvm -enable-ml-inliner=release -mllvm -ml-inliner-model-selector=%s' % n) for n in NAMES] + \
            [('Kconfig probe selector=%s (empty.c)' % n, 'empty.c', '-mllvm -enable-ml-inliner=release -mllvm -ml-inliner-model-selector=%s' % n) for n in NAMES[:2]] + \
            [('regalloc advisor', 't.c', '-mllvm -regalloc-enable-advisor=release')]:
        o = '%s/o.o' % T
        if os.path.exists(o): os.remove(o)
        r = run('%s %s/%s %s -o %s' % (k, T, src, extra, o)); e = [x for x in r.stderr.strip().split('\n') if x][-1:] or ['']
        print('   %-44s rc %d  %s %s' % (lab, r.returncode, text(o) if r.returncode == 0 and src == 't.c' else '', '' if r.returncode == 0 else e[0][:150]))
PY
echo X33_DONE
