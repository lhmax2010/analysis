[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && { P="p4 -c DEV-Toolchain-Tizen_Lite"; $P login -s >/dev/null 2>&1 || { echo "STOP: p4 ticket expired"; false; }; } && cat > /tmp/x49.sh <<'EOF'
#!/bin/bash
# x49 (read-only, ~3 min, can run next to s128): (1) BUILD.hooks.sh context of HQ 14607530 vs ours; (2) is MLGO really ON in HQ's QB
# b957 kernel (14607530 + neon 1229.2)? (3) does the HQ 1229.2 clang need a selector (compile test, as x34); (4) ssc-service origin.
set -u; P="p4 -c DEV-Toolchain-Tizen_Lite"; G=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/gbs
T=$(mktemp -d $G/x49-XXXX); trap 'rm -rf "${T:?}"' EXIT; exec > >(tee /tmp/x49.txt) 2>&1; cd $T
VX='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSARCH/Sysarch/bsp/vdlinux'
echo "== 1 BUILD.hooks.sh (lines 80-115): HQ 14607530 | ours 14604996"
$P print -q "$VX/BUILD.hooks.sh@=14607530" > hq.sh; $P print -q "$VX/BUILD.hooks.sh@=14604996" > our.sh
sed -n '80,115p' hq.sh | cat -n | sed 's/^/   HQ /'; echo "   -- where the hooks are used:"; $P grep -n -e 'BUILD.hooks' "$VX/...@=14604996" 2>/dev/null | head -5 | cut -c1-200 | sed 's/^/   /'
grep -n -E 'hooks|ml-inliner|mlgo' "$($P -ztag where "$VX/packaging/tztv-kernel.spec" | sed -n 's/^\.\.\. path //p' | head -1)" 2>/dev/null | head -5 | sed 's/^/   spec(local): /'
$P print -q "$VX/packaging/tztv-kernel.spec@=14604996" | grep -n -E 'hooks|ml-inliner|mlgo|LLVM=1' | head -8 | sed 's/^/   spec: /'
env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - $T <<'PY'
import gzip, io, os, re, sys, glob, struct, hashlib, subprocess, urllib.request, xml.etree.ElementTree as ET
T = sys.argv[1]
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u, t=1800: op.open(u, timeout=t).read()
C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'
def prim(base):
    h = [x.find(M + 'location').get('href') for x in ET.fromstring(g(base + 'repodata/repomd.xml')).findall(M + 'data') if x.get('type') == 'primary'][0]
    raw = g(base + h); return ET.fromstring(gzip.decompress(raw) if h.endswith('.gz') else raw)
def fetch(base, names, d):
    os.makedirs(d, exist_ok=True); got = {}
    for p in prim(base).findall(C + 'package'):
        n = p.find(C + 'name').text
        if n in names and n not in got:
            u = p.find(C + 'location').get('href'); open('%s/%s.rpm' % (d, n), 'wb').write(g(base + u)); got[n] = u
            subprocess.run('cd %s && rpm2cpio %s.rpm | cpio -idmu --quiet 2>/dev/null' % (d, n), shell=True)
    return got
print('== 2 HQ QB b957 (14607530 + neon 1229.2): kernel .config')
B957 = 'http://repos.vd.sec.samsung.net/priv/168.219.236.135:81/PRV/builds/b957/19779957/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261229.11/repos/product/armv7l/packages/'
try:
    got = fetch(B957, ('tztv-kernel-devel',), T + '/b957'); print('   rpm: %s' % list(got.values()))
    for v in ('perf', 'release', 'debug'):
        c = glob.glob(T + '/b957/usr/include/kernel_header/%s/.config' % v)
        if not c: print('   %s: no .config' % v); continue
        L = [l.strip() for l in open(c[0]) if re.match(r'(CONFIG_MLGO|# CONFIG_MLGO|CONFIG_LD_IS_LLD|CONFIG_CC_VERSION_TEXT|CONFIG_LD_VERSION|CONFIG_CC_OPTIMIZE)', l)]
        print('   %s: %s' % (v, ' | '.join(L)))
    mk = glob.glob(T + '/b957/usr/include/kernel_header/perf/Makefile')
    if mk: print('   perf Makefile: ' + ' | '.join('%d:%s' % (i + 1, l.strip()) for i, l in enumerate(open(mk[0])) if 'ml-inliner' in l or 'mlgo' in l.lower())[:400])
except Exception as e: print('   not readable: %s' % e)
print('== 3 HQ neon 1229.2 clang: does it need the selector?')
NEON = 'http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base-neon/standard/tizen-10.1-base-neon-standard_20261229.2/repos/base/armv7l/packages/'
open(T + '/t.c', 'w').write('''struct d{int id,f,r;struct d*n;};static struct d*L;static int h(const char*s){int x=5381;while(*s)x=x*33+*s++;return x&1023;}
static int ok(const struct d*p){return p&&p->r>0&&!(p->f&4);}static int up(struct d*p,int v){if(!ok(p))return -22;p->f|=v;return 0;}
static int walk(int(*fn)(struct d*,int),int v){int n=0;for(struct d*p=L;p;p=p->n)n+=fn(p,v)==0;return n;}int api(int c,struct d*p,const char*s){switch(c){case 1:return up(p,c);
case 2:return walk(up,c);case 3:return h(s)+ok(p);default:return -25;}}''')
open(T + '/e.c', 'w').write('')
try:
    d = T + '/acc'; got = fetch(NEON, ('clang-accel-x86_64-armv7l', 'qemu-accel-x86_64-armv7l'), d); print('   rpms: %s' % [os.path.basename(u) for u in got.values()])
    cl = [p for p in sorted(glob.glob(d + '/emul/usr/bin/clang-[0-9]*')) if os.path.isfile(p) and not os.path.islink(p)]
    ld = [p for p in sorted(glob.glob(d + '/emul/**/ld-linux-x86-64.so*', recursive=True)) if os.path.isfile(os.path.realpath(p))]
    libs = ':'.join(sorted(set(os.path.dirname(p) for p in glob.glob(d + '/emul/**/lib*.so*', recursive=True))))
    run = lambda a: subprocess.run('%s --library-path %s %s %s' % (ld[0], libs, cl[0], a), shell=True, capture_output=True, text=True)
    def text(o):
        b = open(o, 'rb').read(); so, = struct.unpack_from('<I', b, 0x20); es, n, si = struct.unpack_from('<HHH', b, 0x2e); S = [struct.unpack_from('<10I', b, so + i * es) for i in range(n)]
        t = [s for s in S if s[2] & 4 and s[5]]; return '%5d B md5 %s' % (sum(s[5] for s in t), hashlib.md5(b''.join(b[s[4]:s[4] + s[5]] for s in t)).hexdigest()[:10])
    k = '--target=arm-linux-gnueabi -march=armv7-a -marm -mfloat-abi=soft -O2 -ffreestanding -fno-builtin -c'
    for lab, src, extra in (('no MLGO', 't.c', ''), ('Kconfig probe of 14607530 (no selector)', 'e.c', '-mllvm -enable-ml-inliner=release'),
                            ('ML inliner, no selector', 't.c', '-mllvm -enable-ml-inliner=release'), ('selector custom', 't.c', '-mllvm -enable-ml-inliner=release -mllvm -ml-inliner-model-selector=custom'),
                            ('selector official', 't.c', '-mllvm -enable-ml-inliner=release -mllvm -ml-inliner-model-selector=official'),
                            ('selector via -mllvm= (HQ style)', 't.c', '-mllvm=-enable-ml-inliner=release -mllvm=-ml-inliner-model-selector=custom'),
                            ('selector bogus', 't.c', '-mllvm -enable-ml-inliner=release -mllvm -ml-inliner-model-selector=nosuchmodel')):
        o = T + '/o.o'
        if os.path.exists(o): os.remove(o)
        r = run('%s %s/%s %s -o %s' % (k, T, src, extra, o)); e = [x for x in r.stderr.strip().split('\n') if x][-1:] or ['']
        print('   %-42s rc %d  %s %s' % (lab, r.returncode, text(o) if r.returncode == 0 and src == 't.c' else '', '' if r.returncode == 0 else e[0][:140]))
except Exception as e: print('   compile test not possible: %s' % e)
print('== 4 ssc-service: the rpm in product 1218.8 (last one that had it)')
P1218 = 'http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261218.8/repos/product/armv7l/packages/'
try:
    got = fetch(P1218, ('ssc-service',), T + '/ssc')
    q = subprocess.run(['rpm', '-qp', '--nosignature', '--qf', 'name %{NAME}-%{VERSION}-%{RELEASE}\nsource %{SOURCERPM}\nvcs %{VCS}\nurl %{URL}\ndisturl %{DISTURL}\nsummary %{SUMMARY}\n', T + '/ssc/ssc-service.rpm'], capture_output=True, text=True)
    print('   ' + q.stdout.strip().replace('\n', '\n   '))
    fl = subprocess.run(['rpm', '-qlp', '--nosignature', T + '/ssc/ssc-service.rpm'], capture_output=True, text=True).stdout.split('\n')
    print('   files: %s' % ' '.join(fl[:12]))
except Exception as e: print('   not readable: %s' % e)
PY
IC='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSTEM/Tools/image-configurations'
echo "== 5 image-configurations: where the .ks package list comes from"
$P files "$IC/...@14488042" 2>/dev/null | sed 's/#.*//; s|.*/image-configurations/||' | head -30 | tr '\n' ' ' | sed 's/^/   files: /'; echo
$P print -q "$IC/packaging/image-configurations.spec@14488042" 2>/dev/null | grep -n -E 'Source|BuildRequires|\.ks|xml|yaml|group|kickstart|python|%build' | head -25 | sed 's/^/   spec: /'
echo X49_DONE
EOF
chmod +x /tmp/x49.sh && sha256sum /tmp/x49.sh | cut -c1-12 && bash /tmp/x49.sh
