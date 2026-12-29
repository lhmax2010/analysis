[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && W=/tmp/x39 && rm -rf "${W:?}" && mkdir -p $W && cd $W && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - <<'PY'
# x39: which tizen.sh timeout does sdk-core have in each base? (OBS 1225.1 = A/B/C, bbs 1223.5 = GCC pair / Os-LLVMK). Read-only.
import gzip, os, re, subprocess, urllib.request
import xml.etree.ElementTree as ET
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=120).read()
C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'
R = {'obs1225': 'http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261225.1/repos/base/armv7l/packages/',
     'bbs1223': 'http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/repos/base/armv7l/packages/'}
for k, base in R.items():
    h = [x.find(M + 'location').get('href') for x in ET.fromstring(g(base + 'repodata/repomd.xml')).findall(M + 'data') if x.get('type') == 'primary'][0]
    raw = g(base + h); raw = gzip.decompress(raw) if h.endswith('.gz') else raw
    p = [p for p in ET.fromstring(raw).findall(C + 'package') if p.find(C + 'name').text == 'sdk-core'][0]
    loc = p.find(C + 'location').get('href'); open('%s.rpm' % k, 'wb').write(g(base + loc))
    os.makedirs(k); subprocess.run('cd %s && rpm2cpio ../%s.rpm | cpio -idmu --quiet 2>/dev/null' % (k, k), shell=True)
    q = subprocess.run(['rpm', '-qp', '--nosignature', '--qf', '%{NAME}-%{VERSION}-%{RELEASE}  built %{BUILDTIME:date}  host %{BUILDHOST}  disturl %{DISTURL}\n', '%s.rpm' % k],
                       capture_output=True, text=True).stdout.strip()
    t = os.path.join(k, 'usr/tizen-studio/tools/ide/bin/tizen.sh')
    L = open(t).read().split('\n') if os.path.exists(t) else []
    print('== %s: %s  (%s)' % (k, q, loc))
    print('   tizen.sh lines with TIMEOUT_CMD:'); [print('   %4d: %s' % (i + 1, l.strip())) for i, l in enumerate(L) if 'TIMEOUT_CMD' in l]
    cl = subprocess.run(['rpm', '-qp', '--nosignature', '--changelog', '%s.rpm' % k], capture_output=True, text=True).stdout.split('\n')[:6]
    print('   changelog head: ' + ' | '.join(x.strip() for x in cl if x.strip()))
a, b = 'obs1225/usr/tizen-studio', 'bbs1223/usr/tizen-studio'
d = subprocess.run(['diff', '-rq', a, b], capture_output=True, text=True).stdout.strip().split('\n')
d = [x for x in d if x]
print('== files that differ between the two sdk-core trees: %d' % len(d)); [print('   ' + x) for x in d[:25]]
print('== diff of tizen.sh:'); print(subprocess.run(['diff', 'bbs1223/usr/tizen-studio/tools/ide/bin/tizen.sh', 'obs1225/usr/tizen-studio/tools/ide/bin/tizen.sh'], capture_output=True, text=True).stdout[:1500] or '   (identical)')
print('X39_DONE')
PY
