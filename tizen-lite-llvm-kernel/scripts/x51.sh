[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && cat > /tmp/x51.sh <<'EOF'
#!/bin/bash
# x51 (read-only, ~4 min): facts for "our 14604996 vs HQ 14607530". The same selector cases on every clang the kernel can meet:
#   HQ bbs base 1223.5 (llvm@14540048, single model), HQ neon 1229.2 (llvm@14598561), our OBS 1225.1 (r21),
#   and HQ's llvm-mlgo-compiler 20.0.0 (/usr/bin/clang-mlgo, used by the VBS path of BUILD.hooks.sh).
set -u; G=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/gbs
T=$(mktemp -d $G/x51-XXXX); trap 'rm -rf "${T:?}"' EXIT; exec > >(tee /tmp/x51.txt) 2>&1
env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - $T <<'PY'
import gzip, os, re, sys, glob, struct, hashlib, subprocess, urllib.request, xml.etree.ElementTree as ET
T = sys.argv[1]
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u, t=1800: op.open(u, timeout=t).read()
C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'
def fetch(base, names, d):
    os.makedirs(d, exist_ok=True)
    h = [x.find(M + 'location').get('href') for x in ET.fromstring(g(base + 'repodata/repomd.xml')).findall(M + 'data') if x.get('type') == 'primary'][0]
    raw = g(base + h); got = {}
    for p in ET.fromstring(gzip.decompress(raw) if h.endswith('.gz') else raw).findall(C + 'package'):
        n = p.find(C + 'name').text
        if n in names and n not in got:
            u = p.find(C + 'location').get('href'); open('%s/%s.rpm' % (d, n), 'wb').write(g(base + u)); got[n] = os.path.basename(u)
            subprocess.run('cd %s && rpm2cpio %s.rpm | cpio -idmu --quiet 2>/dev/null' % (d, n), shell=True)
    return got
open(T + '/t.c', 'w').write('''struct d{int id,f,r;struct d*n;};static struct d*L;static int h(const char*s){int x=5381;while(*s)x=x*33+*s++;return x&1023;}
static int ok(const struct d*p){return p&&p->r>0&&!(p->f&4);}static int up(struct d*p,int v){if(!ok(p))return -22;p->f|=v;return 0;}
static int walk(int(*fn)(struct d*,int),int v){int n=0;for(struct d*p=L;p;p=p->n)n+=fn(p,v)==0;return n;}int api(int c,struct d*p,const char*s){switch(c){case 1:return up(p,c);
case 2:return walk(up,c);case 3:return h(s)+ok(p);default:return -25;}}''')
def text(o):
    b = open(o, 'rb').read(); so, = struct.unpack_from('<I', b, 0x20); es, n, si = struct.unpack_from('<HHH', b, 0x2e); S = [struct.unpack_from('<10I', b, so + i * es) for i in range(n)]
    t = [s for s in S if s[2] & 4 and s[5]]; return '%4d B md5 %s' % (sum(s[5] for s in t), hashlib.md5(b''.join(b[s[4]:s[4] + s[5]] for s in t)).hexdigest()[:10])
CASES = [('no MLGO', 't', ''), ('probe, no selector (HQ Kconfig)', 'p', '-mllvm -enable-ml-inliner=release'),
         ('probe, selector=custom (our Kconfig)', 'p', '-mllvm -enable-ml-inliner=release -mllvm -ml-inliner-model-selector=custom'),
         ('ML, no selector', 't', '-mllvm -enable-ml-inliner=release'),
         ('ML, custom (-mllvm=, HQ Makefile)', 't', '-mllvm=-enable-ml-inliner=release -mllvm=-ml-inliner-model-selector=custom'),
         ('ML, official', 't', '-mllvm -enable-ml-inliner=release -mllvm -ml-inliner-model-selector=official'),
         ('ML, bogus name', 't', '-mllvm -enable-ml-inliner=release -mllvm -ml-inliner-model-selector=nosuchmodel')]
def test(tag, run):
    r = run('--version'); print('-- %s: %s' % (tag, (r.stdout or r.stderr).strip().split('\n')[0][:120]))
    for lab, kind, extra in CASES:
        o = T + '/o.o'
        if os.path.exists(o): os.remove(o)
        if kind == 'p': a = '--target=arm-linux-gnueabi -Werror %s -S -x c /dev/null -o /dev/null' % extra
        else: a = '--target=arm-linux-gnueabi -march=armv7-a -marm -mfloat-abi=soft -O2 -ffreestanding -fno-builtin -c %s %s/t.c -o %s' % (extra, T, o)
        r = run(a); e = ' / '.join(x.strip() for x in r.stderr.strip().split('\n') if x.strip())[:170]
        print('   %-38s rc %d  %s %s' % (lab, r.returncode, text(o) if r.returncode == 0 and kind == 't' else '', '' if r.returncode == 0 else e))
B = {'HQ bbs 1223.5 (llvm@14540048)': 'http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/repos/base/armv7l/packages/',
     'HQ neon 1229.2 (llvm@14598561)': 'http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base-neon/standard/tizen-10.1-base-neon-standard_20261229.2/repos/base/armv7l/packages/',
     'our OBS 1225.1 (r21)': 'http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261225.1/repos/base/armv7l/packages/'}
loader = None
for i, (tag, base) in enumerate(B.items()):
    d = '%s/b%d' % (T, i)
    try: got = fetch(base, ('clang-accel-x86_64-armv7l', 'qemu-accel-x86_64-armv7l', 'llvm-mlgo-compiler'), d)
    except Exception as e: print('-- %s: not readable %s' % (tag, e)); continue
    ld = [p for p in sorted(glob.glob(d + '/emul/**/ld-linux-x86-64.so*', recursive=True)) if os.path.isfile(os.path.realpath(p))]
    libs = ':'.join(sorted(set(os.path.dirname(p) for p in glob.glob(d + '/emul/**/lib*.so*', recursive=True))))
    cl = [p for p in sorted(glob.glob(d + '/emul/usr/bin/clang-[0-9]*')) if os.path.isfile(p) and not os.path.islink(p)]
    if ld and cl: test(tag + ' accel clang', lambda a, ld=ld, libs=libs, cl=cl: subprocess.run('%s --library-path %s %s %s' % (ld[0], libs, cl[0], a), shell=True, capture_output=True, text=True))
    m = [p for p in glob.glob(d + '/usr/bin/clang-mlgo*') + glob.glob(d + '/**/bin/clang-[0-9]*', recursive=True) if '/emul/' not in p and os.path.isfile(os.path.realpath(p))]
    if 'llvm-mlgo-compiler' in got:
        fl = subprocess.run(['rpm', '-qlp', '--nosignature', d + '/llvm-mlgo-compiler.rpm'], capture_output=True, text=True).stdout.split('\n')
        print('-- %s llvm-mlgo-compiler (%s): %d files, e.g. %s' % (tag, got['llvm-mlgo-compiler'], len(fl), ' '.join(x for x in fl if '/bin/' in x)[:300]))
        ex = [p for p in m if 'ELF' in subprocess.run(['file', '-L', p], capture_output=True, text=True).stdout]
        for p in ex[:1]:
            ft = subprocess.run(['file', '-L', p], capture_output=True, text=True).stdout.strip()
            print('   %s: %s' % (p[len(d):], ft[:150]))
            if 'x86-64' in ft and ld: test(tag + ' clang-mlgo (x86)', lambda a, p=p: subprocess.run('%s --library-path %s %s %s' % (ld[0], libs, p, a), shell=True, capture_output=True, text=True))
            else: print('   (not an x86-64 binary here: run on the target only, not tested)')
PY
echo X51_DONE
EOF
chmod +x /tmp/x51.sh && sha256sum /tmp/x51.sh | cut -c1-12 && bash /tmp/x51.sh
