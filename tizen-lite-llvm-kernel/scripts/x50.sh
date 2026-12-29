[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && { P="p4 -c DEV-Toolchain-Tizen_Lite"; $P login -s >/dev/null 2>&1 || { echo "STOP: p4 ticket expired"; false; }; } && cat > /tmp/x50.sh <<'EOF'
#!/bin/bash
# x50 (read-only, ~3 min): (1) why HQ b957 has CONFIG_MLGO_INLINER=y although its Kconfig probe has no selector: full stderr of the
# probe with the neon 1229.2 clang (Kconfig style), and b957 vs our A/B kernel sizes; (2) ssc-service: where the .ks package list gets
# it (package-groups / meta-* in the A QB log) and the history of SSC-service and of those files.
set -u; P="p4 -c DEV-Toolchain-Tizen_Lite"; G=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/gbs; LOG='/home1/chengkai/vd-tree/logs/full-log (16).txt'
T=$(mktemp -d $G/x50-XXXX); trap 'rm -rf "${T:?}"' EXIT; exec > >(tee /tmp/x50.txt) 2>&1; cd $T
env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - $T <<'PY'
import gzip, os, re, sys, glob, subprocess, urllib.request, xml.etree.ElementTree as ET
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
            u = p.find(C + 'location').get('href'); open('%s/%s.rpm' % (d, n), 'wb').write(g(base + u)); got[n] = u
            subprocess.run('cd %s && rpm2cpio %s.rpm | cpio -idmu --quiet 2>/dev/null' % (d, n), shell=True)
    return got
print('== 1a neon 1229.2 clang: Kconfig-style probes, full stderr')
NEON = 'http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base-neon/standard/tizen-10.1-base-neon-standard_20261229.2/repos/base/armv7l/packages/'
d = T + '/acc'; fetch(NEON, ('clang-accel-x86_64-armv7l', 'qemu-accel-x86_64-armv7l'), d)
cl = [p for p in sorted(glob.glob(d + '/emul/usr/bin/clang-[0-9]*')) if os.path.isfile(p) and not os.path.islink(p)]
ld = [p for p in sorted(glob.glob(d + '/emul/**/ld-linux-x86-64.so*', recursive=True)) if os.path.isfile(os.path.realpath(p))]
libs = ':'.join(sorted(set(os.path.dirname(p) for p in glob.glob(d + '/emul/**/lib*.so*', recursive=True))))
run = lambda a: subprocess.run('%s --library-path %s %s %s' % (ld[0], libs, cl[0], a), shell=True, capture_output=True, text=True)
for lab, a in (('kernel cc-option style, no selector', '--target=arm-linux-gnueabi -Werror -mllvm -enable-ml-inliner=release -S -x c /dev/null -o /dev/null'),
               ('same with -c', '--target=arm-linux-gnueabi -Werror -mllvm -enable-ml-inliner=release -c -x c /dev/null -o /dev/null'),
               ('-mllvm= style, no selector', '--target=arm-linux-gnueabi -Werror -mllvm=-enable-ml-inliner=release -S -x c /dev/null -o /dev/null'),
               ('with selector=custom', '--target=arm-linux-gnueabi -Werror -mllvm -enable-ml-inliner=release -mllvm -ml-inliner-model-selector=custom -S -x c /dev/null -o /dev/null')):
    r = run(a); print('   %-38s rc %d  %s' % (lab, r.returncode, ' / '.join(x.strip() for x in r.stderr.strip().split('\n') if x.strip())[:300]))
print('== 1b kernel sizes: b957 (HQ 14607530 + neon 1229.2) vs our A / B (OBS 1225.1)')
B957 = 'http://repos.vd.sec.samsung.net/priv/168.219.236.135:81/PRV/builds/b957/19779957/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261229.11/repos/product/armv7l/packages/'
try:
    got = fetch(B957, ('tztv-kernel-perf',), T + '/b957'); print('   rpm %s' % list(got.values()))
    for p in sorted(glob.glob(T + '/b957/**/*Image', recursive=True)): print('   b957 %s %d' % (p.split('/b957/')[1], os.path.getsize(p)))
except Exception as e: print('   b957 perf rpm not readable: %s' % e)
print('   ours (s119/s121, perf): A Custom uImage 13455616 zImage 6418920 | B Official uImage 13670272 zImage 6537736')
PY
echo "== 2a ssc-service: package path, history, and in the A QB manifest?"
SP='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PLATFORM/CONNECTIVITY/ExternalSpeaker/SSC-service'
$P changes -m 5 -l "$SP/..." 2>&1 | grep -v '^\s*$' | cut -c1-180 | head -20 | sed 's/^/   /'
echo "   in the A QB log (manifest/sync lines): $(grep -c 'ExternalSpeaker/SSC-service' "$LOG")"; grep -m3 'ExternalSpeaker' "$LOG" | cut -c1-200 | sed 's/^/   /'
echo "== 2b where the .ks gets ssc-service: package-groups / meta-* paths in the A QB log, and p4 grep there"
for k in package-groups '/meta-' 'kickstarter' 'version-'; do grep -oE "//TIZEN/[^ ,'\"]*${k}[^ ,'\"]*/\.\.\.@[0-9]+" "$LOG" | sort -u | head -6; done | sort -u > paths.txt; sed 's/^/   path: /' paths.txt
while read -r p; do r=$($P grep -i -n -e 'ssc' "$p" 2>/dev/null | cut -c1-220 | head -8); [ -n "$r" ] && { echo "-- ssc in ${p%%/...@*}:"; echo "$r" | sed 's/^/   /'; }; done < paths.txt
echo X50_DONE
EOF
chmod +x /tmp/x50.sh && sha256sum /tmp/x50.sh | cut -c1-12 && bash /tmp/x50.sh
