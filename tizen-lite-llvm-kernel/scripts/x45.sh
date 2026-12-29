[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && { C4=DEV-Toolchain-Tizen_Lite; P="p4 -c $C4"; $P login -s >/dev/null 2>&1 || { echo "STOP: p4 ticket expired: p4 -c $C4 login"; false; }; } && {
echo "== 1 shelve 14607530 (HQ asks to use it with the new base)"; $P describe -s -S 14607530 2>&1 | head -60
echo "== 2 llvm-22 CL 14598561 (new HQ base) and 14540048 (old)"; for c in 14598561 14540048; do echo "-- $c"; $P describe -s $c 2>&1 | head -25; done
echo "== 3 llvm / clang packages in the bases"; env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - <<'PY'
import gzip, urllib.request, xml.etree.ElementTree as ET
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=120).read()
C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'
for name, b in (('HQ neon 20261229.2', 'http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base-neon/standard/tizen-10.1-base-neon-standard_20261229.2/repos/base/armv7l/packages/'),
                ('HQ base 20261229.2', 'http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261229.2/repos/base/armv7l/packages/'),
                ('HQ base 20261223.5', 'http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/repos/base/armv7l/packages/'),
                ('our OBS 20261225.1', 'http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261225.1/repos/base/armv7l/packages/')):
    try:
        h = [x.find(M + 'location').get('href') for x in ET.fromstring(g(b + 'repodata/repomd.xml')).findall(M + 'data') if x.get('type') == 'primary'][0]
        raw = g(b + h); raw = gzip.decompress(raw) if h.endswith('.gz') else raw
        ps = ET.fromstring(raw).findall(C + 'package')
        sel = sorted({'%s-%s-%s' % (p.find(C + 'name').text, p.find(C + 'version').get('ver'), p.find(C + 'version').get('rel')) for p in ps
                      if p.find(C + 'name').text in ('clang', 'llvm', 'lld', 'llvm-mlgo-compiler', 'llvm-libs', 'clang-devel', 'sdk-core') or 'mlgo' in p.find(C + 'name').text})
        print('   %-20s %s' % (name, ', '.join(sel)))
    except Exception as e: print('   %-20s not readable: %s' % (name, e))
PY
echo X45_DONE; }
