[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && cat > /tmp/x47.sh <<'EOF'
#!/bin/bash
# x47 (read-only, no sudo): (A) the new OBS MLGO model "VD_KERNEL_DEV": which llvm revision / snapshot has it, its exact selector
# name (MD5 search in InlinerSizeModel.o, as x34) and a compile test with that snapshot's x86 clang (accel) for official/custom/new;
# (B) ssc-service root cause: image-configurations CL history and .ks content, product snapshots and their image-configurations rpm.
set -u
G=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/gbs; P="p4 -c DEV-Toolchain-Tizen_Lite"; PRJ=Tizen:10.0:Base:Dev:LLVM
O() { env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY osc -A http://168.219.245.220:80 "$@"; }
T=$(mktemp -d $G/x47-XXXX); trap 'rm -rf "${T:?}"' EXIT; exec > >(tee /tmp/x47.txt) 2>&1
$P login -s >/dev/null 2>&1 || { echo "STOP: p4 ticket expired: p4 -c DEV-Toolchain-Tizen_Lite login"; exit 1; }
echo "== A1 OBS llvm package: last revisions and model files"
O log $PRJ llvm 2>/dev/null | head -40 | sed 's/^/   /'
O ls -v $PRJ llvm 2>/dev/null | grep -E 'mlgo|verify' | sed 's/^/   now: /'
REV=$(O log $PRJ llvm 2>/dev/null | grep -m1 -oE '^r[0-9]+' | tr -d r); echo "   latest llvm revision r$REV"
for a in armv7l x86_64; do O cat -r $REV $PRJ llvm mlgo_inliner_$a.tar.gz > $T/new_$a.tgz 2>/dev/null; O cat -r 21 $PRJ llvm mlgo_inliner_$a.tar.gz > $T/r21_$a.tgz 2>/dev/null; done
for f in $T/*.tgz; do d=${f%.tgz}; mkdir -p $d; tar -C $d -xzf $f 2>/dev/null; echo "   $(basename $f): md5 $(md5sum < $f | cut -c1-12)  files: $(cd $d && find . -type f | sort | head -8 | tr '\n' ' ')"; done
echo "== A2 published OBS snapshots (newest 6) and their clang"
env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - <<'PY' | tee $T/snaps.txt
import gzip, re, urllib.request, xml.etree.ElementTree as ET
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=120).read()
C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'
R = 'http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/'
s = sorted(set(re.findall(r'tizen-10\.0-base-dev-llvm-standard_(\d{8}\.\d+)/', g(R).decode('utf-8', 'replace'))), key=lambda x: (x.split('.')[0], int(x.split('.')[1])))
for v in s[-6:]:
    b = R + 'tizen-10.0-base-dev-llvm-standard_%s/repos/base/armv7l/packages/' % v
    try:
        h = [x.find(M + 'location').get('href') for x in ET.fromstring(g(b + 'repodata/repomd.xml')).findall(M + 'data') if x.get('type') == 'primary'][0]
        raw = g(b + h); raw = gzip.decompress(raw) if h.endswith('.gz') else raw
        cl = ['%s-%s' % (p.find(C + 'version').get('ver'), p.find(C + 'version').get('rel')) for p in ET.fromstring(raw).findall(C + 'package') if p.find(C + 'name').text == 'clang']
        print('   SNAP %s clang %s' % (v, cl))
    except Exception as e: print('   SNAP %s not readable: %s' % (v, e))
PY
LAST=$(grep -oE 'SNAP [0-9]{8}\.[0-9]+' $T/snaps.txt | tail -1 | cut -d' ' -f2); echo "   newest snapshot: $LAST"
echo "== A3 selector names (MD5 search in InlinerSizeModel.o) + compile test with the newest snapshot's clang"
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
env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - $T "$LAST" <<'PY'
import io, re, os, sys, gzip, glob, struct, hashlib, itertools, subprocess, urllib.request, xml.etree.ElementTree as ET
T, LAST = sys.argv[1:3]
objs = {p.split('/')[-2]: open(p, 'rb').read() for p in sorted(glob.glob(T + '/*/InlinerSizeModel.o'))}
base = ['official', 'custom', 'vd_kernel_dev', 'vd_kernel', 'kernel_dev', 'vd_dev', 'kernel', 'vd', 'dev', 'vdkerneldev', 'vd-kernel-dev', 'vd_kernel_dev_model', 'vd_kernel_v2', 'kernel_v2', 'vd_kernel_new', 'custom_v2', 'custom2']
cands = set()
for w in base:
    for v in (w, w.upper(), w.capitalize(), w.title(), w.replace('_', ''), w.upper().replace('_', '')): cands.add(v)
hits = {}
for c in sorted(cands):
    dg = hashlib.md5(c.encode()).digest(); lo, hi = dg[:8], dg[8:]
    for k, o in objs.items():
        if lo in o or hi in o: hits.setdefault(c, []).append(k)
print('   objects: ' + ', '.join('%s %d B' % (k, len(v)) for k, v in objs.items()))
for c, ks in sorted(hits.items()): print('   NAME %-20s found in %s' % (c, ' '.join(ks)))
found = sorted(hits); open(T + '/found.txt', 'w').write(' '.join(found))
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u, t=1800: op.open(u, timeout=t).read()
C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'
pk = 'http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_%s/repos/base/armv7l/packages/' % LAST
h = [x.find(M + 'location').get('href') for x in ET.fromstring(g(pk + 'repodata/repomd.xml')).findall(M + 'data') if x.get('type') == 'primary'][0]; want = {}
for ev, el in ET.iterparse(io.BytesIO(gzip.decompress(g(pk + h))), events=('end',)):
    if el.tag == C + 'package':
        n = el.findtext(C + 'name')
        if n in ('clang-accel-x86_64-armv7l', 'qemu-accel-x86_64-armv7l'): want[n] = el.find(C + 'location').get('href')
        el.clear()
d = T + '/acc'; os.makedirs(d)
for n, u in sorted(want.items()):
    open(d + '/' + n + '.rpm', 'wb').write(g(pk + u)); subprocess.run('cd %s && rpm2cpio %s.rpm | cpio -idmu --quiet 2>/dev/null' % (d, n), shell=True)
cl = [p for p in sorted(glob.glob(d + '/emul/usr/bin/clang-[0-9]*')) if os.path.isfile(p) and not os.path.islink(p)]
ld = [p for p in sorted(glob.glob(d + '/emul/**/ld-linux-x86-64.so*', recursive=True)) if os.path.isfile(os.path.realpath(p))]
libs = ':'.join(sorted(set(os.path.dirname(p) for p in glob.glob(d + '/emul/**/lib*.so*', recursive=True))))
print('-- snapshot %s: %s; clang %s' % (LAST, ' '.join(os.path.basename(u) for u in want.values()), cl[0][len(d):] if cl else '-'))
def text(o):
    b = open(o, 'rb').read(); so, = struct.unpack_from('<I', b, 0x20); es, n, si = struct.unpack_from('<HHH', b, 0x2e); S = [struct.unpack_from('<10I', b, so + i * es) for i in range(n)]
    t = [s for s in S if s[2] & 4 and s[5]]; return '%5d B md5 %s' % (sum(s[5] for s in t), hashlib.md5(b''.join(b[s[4]:s[4] + s[5]] for s in t)).hexdigest()[:10])
if cl and ld:
    run = lambda a: subprocess.run('%s --library-path %s %s %s' % (ld[0], libs, cl[0], a), shell=True, capture_output=True, text=True)
    print('   ' + (run('--version').stdout.strip().split('\n') or [''])[0][:150])
    k = '--target=arm-linux-gnueabi -march=armv7-a -marm -mfloat-abi=soft -O2 -ffreestanding -fno-builtin -c'
    names = list(dict.fromkeys(found + ['official', 'custom', 'VD_KERNEL_DEV', 'vd_kernel_dev', 'nosuchmodel']))
    tests = [('no MLGO', 't.c', ''), ('ML inliner, no selector', 't.c', '-mllvm -enable-ml-inliner=release')]
    tests += [('selector=%s' % n, 't.c', '-mllvm -enable-ml-inliner=release -mllvm -ml-inliner-model-selector=%s' % n) for n in names]
    tests += [('Kconfig probe selector=%s' % n, 'empty.c', '-mllvm -enable-ml-inliner=release -mllvm -ml-inliner-model-selector=%s' % n) for n in names]
    for lab, src, extra in tests:
        o = T + '/o.o'
        if os.path.exists(o): os.remove(o)
        r = run('%s %s/%s %s -o %s' % (k, T, src, extra, o)); e = [x for x in r.stderr.strip().split('\n') if x][-1:] or ['']
        print('   %-40s rc %d  %s %s' % (lab, r.returncode, text(o) if r.returncode == 0 and src == 't.c' else '', '' if r.returncode == 0 else e[0][:150]))
PY
echo "== B1 image-configurations: CL history and ssc-service in the .ks sources"
IC='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSTEM/Tools/image-configurations'
$P changes -m 8 -l "$IC/..." 2>&1 | grep -vE '^\s*$' | head -40 | cut -c1-200 | sed 's/^/   /'
for r in 14488042 head; do at=$([ $r = head ] && echo '#head' || echo "@$r")
  echo "-- ssc lines at $r:"; $P grep -i -n -e 'ssc' "$IC/...$at" 2>&1 | head -12 | cut -c1-200 | sed 's/^/   /'; done
echo "== B2 product snapshots: image-configurations rpm and ssc-service in the PERF .ks"
env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - <<'PY'
import re, urllib.request
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=120).read().decode('utf-8', 'replace')
P = 'http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/'
rel = sorted(set(re.findall(r'TIZEN-26-Tizen-Lite-X24UL-RELEASE_(\d{8}\.\d+)/', g(P))))
for r in rel[-5:]:
    b = P + 'TIZEN-26-Tizen-Lite-X24UL-RELEASE_%s/' % r; out = []
    try: out.append('ic rpm %s' % sorted(set(re.findall(r'(image-configurations-[^"<>/]*?\.rpm)', g(b + 'repos/product/armv7l/packages/noarch/')))))
    except Exception as e: out.append('noarch: %s' % e)
    try:
        ks = sorted(set(re.findall(r'href="(T-X24ULJAKUC-0101-PERF\.ks)"', g(b + 'builddata/image-configs/'))))
        t = g(b + 'builddata/image-configs/' + ks[0]).split('\n') if ks else []
        out.append('PERF.ks ssc lines %s' % ([l.strip() for l in t if 'ssc' in l.lower()] or 'none'))
    except Exception as e: out.append('ks: %s' % e)
    print('   %s: %s' % (r, ' | '.join(out)))
PY
echo X47_DONE
EOF
chmod +x /tmp/x47.sh && sha256sum /tmp/x47.sh | cut -c1-12 && bash /tmp/x47.sh
