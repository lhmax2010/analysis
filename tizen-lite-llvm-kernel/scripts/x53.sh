[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && cat > /tmp/x53.sh <<'EOF'
#!/bin/bash
# x53 (read-only, ~3 min): a Kconfig probe that really runs the inliner model. Today's probes (ours and HQ's: cc-option = -O0 on
# /dev/null) pass on every clang because the model is never called (x51). Candidate probe: -O2 on a 3-line C file with a call, from
# stdin, exactly as Kconfig $(success,...) would run it. Tested on the single-model clang (bbs 1223.5) and the two combined-model
# clangs (neon 1229.2, OBS 1225.1).
set -u; G=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/gbs
T=$(mktemp -d $G/x53-XXXX); trap 'rm -rf "${T:?}"' EXIT; exec > >(tee /tmp/x53.txt) 2>&1
env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - $T <<'PY'
import gzip, os, sys, glob, subprocess, urllib.request, xml.etree.ElementTree as ET
T = sys.argv[1]
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u, t=1800: op.open(u, timeout=t).read()
C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'
def fetch(base, names, d):
    os.makedirs(d, exist_ok=True)
    h = [x.find(M + 'location').get('href') for x in ET.fromstring(g(base + 'repodata/repomd.xml')).findall(M + 'data') if x.get('type') == 'primary'][0]
    raw = g(base + h)
    for p in ET.fromstring(gzip.decompress(raw) if h.endswith('.gz') else raw).findall(C + 'package'):
        n = p.find(C + 'name').text
        if n in names and not os.path.exists('%s/%s.rpm' % (d, n)):
            open('%s/%s.rpm' % (d, n), 'wb').write(g(base + p.find(C + 'location').get('href')))
            subprocess.run('cd %s && rpm2cpio %s.rpm | cpio -idmu --quiet 2>/dev/null' % (d, n), shell=True)
SRC = 'int a(int);static int b(int x){return x*3+1;}int c(int y){return b(y)+a(y);}'
B = {'HQ bbs 1223.5 (single model)': 'http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/repos/base/armv7l/packages/',
     'HQ neon 1229.2 (combined)': 'http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base-neon/standard/tizen-10.1-base-neon-standard_20261229.2/repos/base/armv7l/packages/',
     'our OBS 1225.1 (combined r21)': 'http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261225.1/repos/base/armv7l/packages/'}
for i, (tag, base) in enumerate(B.items()):
    d = '%s/b%d' % (T, i); fetch(base, ('clang-accel-x86_64-armv7l', 'qemu-accel-x86_64-armv7l'), d)
    ld = [p for p in sorted(glob.glob(d + '/emul/**/ld-linux-x86-64.so*', recursive=True)) if os.path.isfile(os.path.realpath(p))]
    libs = ':'.join(sorted(set(os.path.dirname(p) for p in glob.glob(d + '/emul/**/lib*.so*', recursive=True))))
    cl = [p for p in sorted(glob.glob(d + '/emul/usr/bin/clang-[0-9]*')) if os.path.isfile(p) and not os.path.islink(p)]
    cc = '%s --library-path %s %s' % (ld[0], libs, cl[0])
    print('-- %s' % tag)
    for lab, sel in (('no selector', ''), ('selector=custom', '-mllvm -ml-inliner-model-selector=custom'), ('selector=official', '-mllvm -ml-inliner-model-selector=official')):
        for mode, extra in (('cc-option today (-O0, /dev/null)', '-S -x c /dev/null -o /dev/null'), ('new probe (-O2, code on stdin)', '-O2 -x c - -c -o /dev/null')):
            cmd = "printf '%s\\n' | %s --target=arm-linux-gnueabi -Werror -mllvm -enable-ml-inliner=release %s %s" % (SRC, cc, sel, extra)
            r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            print('   %-18s %-34s rc %d %s' % (lab, mode, r.returncode, (r.stderr.strip().split('\n') or [''])[0][:120] if r.returncode else ''))
PY
echo X53_DONE
EOF
chmod +x /tmp/x53.sh && sha256sum /tmp/x53.sh | cut -c1-12 && bash /tmp/x53.sh
