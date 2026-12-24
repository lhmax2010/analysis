#!/bin/bash
# x4 (read-only): how does clang-accel work, and can the X24UL QB get a clang-accel that runs clang 22?
#  1 neon base clang-accel-x86_64-armv7l (llvm 19): files, scripts, which clang it packs
#  2 base A (our OBS 20261221.2, llvm 22) clang-accel-x86_64-armv7l: same, for comparison
#  3 BASE2027 qemu-accel @13584803 spec: BuildRequires / what it packs; llvm-22 spec: %package names
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; P="p4 -c DEV-Toolchain-Tizen_Lite"
T=$(mktemp -d $ROOT/gbs/x4-XXXX); trap 'rm -rf "${T:?}"' EXIT
python3 - "$T" <<'PY'
import io, re, ssl, sys, gzip, subprocess, urllib.request, xml.etree.ElementTree as ET
T = sys.argv[1]
R = {'neon': 'http://repos.vd.sec.samsung.net/base/tizen-10.1-base-neon/standard/tizen-10.1-base-neon-standard_20261119.1/repos/base/armv7l/packages/',
     'baseA': 'http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261221.2/repos/base/armv7l/packages/'}
C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'
op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ssl._create_unverified_context()))
for k, b in R.items():
    h = [x.find(M + 'location').get('href') for x in ET.fromstring(op.open(b + 'repodata/repomd.xml', timeout=300).read()).findall(M + 'data') if x.get('type') == 'primary'][0]
    loc = None
    for ev, el in ET.iterparse(io.BytesIO(gzip.decompress(op.open(b + h, timeout=1800).read())), events=('end',)):
        if el.tag == C + 'package':
            if el.findtext(C + 'name') == 'clang-accel-x86_64-armv7l': loc = el.find(C + 'location').get('href')
            el.clear()
    print('== %s clang-accel-x86_64-armv7l: %s' % (k, loc))
    if not loc: continue
    r = '%s/%s.rpm' % (T, k); open(r, 'wb').write(op.open(b + loc, timeout=1800).read())
    q = lambda *a: subprocess.run(['rpm', '-qp', '--nosignature'] + list(a) + [r], capture_output=True, text=True).stdout
    print('   Requires: %s' % ' '.join(q('--requires').split())[:300])
    print('   scripts: %s' % q('--scripts').replace('\n', ' | ')[:600])
    fl = q('-l').split(); print('   files (%d): %s' % (len(fl), ' '.join(fl[:25])[:900]))
    d = '%s/x_%s' % (T, k); subprocess.run('mkdir -p %s && cd %s && rpm2cpio %s | cpio -idmu --quiet 2>/dev/null' % (d, d, r), shell=True)
    for f in [x for x in fl if re.search(r'/clang(-[0-9]+)?$', x)][:2]:
        s = subprocess.run("strings -n 8 %s%s 2>/dev/null | grep -m2 -E 'clang version|LLVM version'" % (d, f), shell=True, capture_output=True, text=True).stdout.strip()
        print('   %s -> %s' % (f, s.replace('\n', ' | ')[:200]))
PY
echo "== 3a BASE2027 qemu-accel spec @13584803"
QA='//TIZEN/[MAIN]/[BASE2027_Prj]/[INT]/platform/upstream/qemu-accel'
for s in $($P files "$QA/packaging/*.spec" 2>/dev/null | sed 's/#.*//' | head -3); do echo "   -- ${s#$QA/}"
  $P print -q "$s" | grep -n -E '^Name|BuildRequires|clang|llvm|%package|ExclusiveArch|build_hostarch' | head -25 | cut -c1-160 | sed 's/^/      /'; done
echo "== 3b llvm-22 spec @14598561: packages"
$P print -q '//TIZEN/[MAIN]/[BASE2027_Prj]/[INT]/platform/upstream/llvm-22/packaging/llvm.spec@14598561' | grep -n -E '^%package|^Name|ExclusiveArch|accel' | head -30 | cut -c1-140 | sed 's/^/   /'
echo X4_DONE
