#!/bin/bash
# x8 (read-only): (1) run the clang in the clang-accel of bbs 20261223.5 and of our OBS 20261222.3 with the /emul loader
#   (x7 could not exec it: ELF interpreter is inside the accel set); strings; rpm build info
# (2) which accel rpms the bases took WITHOUT building them (rpm_without_git.txt)
# (3) -O level of base packages (rpm OPTFLAGS tag of 8 sampled packages) in neon 20261119.1 (X24UL O2 base), bbs 20261223.5, ours
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; T=$(mktemp -d $ROOT/gbs/x8-XXXX); trap 'rm -rf "${T:?}"' EXIT
python3 - "$T" <<'PY'
import io, re, ssl, sys, gzip, urllib.request, xml.etree.ElementTree as ET
T = sys.argv[1]
op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ssl._create_unverified_context()))
g = lambda u, t=900: op.open(u, timeout=t).read()
C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'
R = {'neon': 'http://repos.vd.sec.samsung.net/base/tizen-10.1-base-neon/standard/tizen-10.1-base-neon-standard_20261119.1/',
     'bbs': 'http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/',
     'ours': 'http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261222.3/'}
ACC = ('clang-accel-x86_64-armv7l', 'qemu-accel-x86_64-armv7l')
SAMPLE = ('zlib', 'libxml2', 'expat', 'libffi', 'pcre2', 'sqlite', 'openssl3', 'glib2', 'libpng', 'dbus')
for k, r in R.items():
    b = r + 'repos/base/armv7l/packages/'
    h = [x.find(M + 'location').get('href') for x in ET.fromstring(g(b + 'repodata/repomd.xml')).findall(M + 'data') if x.get('type') == 'primary'][0]
    for ev, el in ET.iterparse(io.BytesIO(gzip.decompress(g(b + h, 1800))), events=('end',)):
        if el.tag == C + 'package':
            n = el.findtext(C + 'name'); a = el.findtext(C + 'arch')
            if (n in ACC and k != 'neon') or (n in SAMPLE and a == 'armv7l'):
                open('%s/%s__%s.rpm' % (T, k, n), 'wb').write(g(b + el.find(C + 'location').get('href'), 1800))
            el.clear()
    if k == 'ours': continue
    try:
        L = g(r + 'builddata/manifest/rpm_without_git.txt', 300).decode('latin1').splitlines()
        print('== 2 %s rpm_without_git.txt (%d lines), accel/clang/llvm lines: %s' % (k, len(L), ' '.join(l.strip() for l in L if re.search(r'accel|clang|llvm', l))))
    except Exception as e: print('== 2 %s rpm_without_git: %s' % (k, e))
PY
q() { rpm -qp --nosignature --qf "$2" "$1" 2>/dev/null; }
for k in bbs ours; do x=$T/x_$k; mkdir -p $x
  for a in clang-accel-x86_64-armv7l qemu-accel-x86_64-armv7l; do r=$T/${k}__$a.rpm; [ -f $r ] || { echo "   $k: $a missing"; continue; }
    echo "   $k $a: $(q $r '%{VERSION}-%{RELEASE} built %{BUILDTIME:date} on %{BUILDHOST} src %{SOURCERPM}')"; (cd $x && rpm2cpio $r | cpio -idmu --quiet 2>/dev/null); done
  c=$(ls $x/emul/usr/bin/clang-[0-9]* 2>/dev/null | head -1); [ -n "$c" ] || { echo "== 1 $k: no clang-NN in accel"; continue; }
  it=$(readelf -l $c 2>/dev/null | sed -n 's/.*interpreter: \(.*\)]/\1/p'); L=$x/emul/lib64:$x/emul/usr/lib64:$x/emul/lib:$x/emul/usr/lib
  echo "== 1 $k $(basename $c): interpreter $it  (in accel set: $( [ -e "$x$it" ] && echo yes || echo no))"
  if [ -e "$x$it" ]; then v=$("$x$it" --library-path $L $c --version 2>&1 | head -2 | tr '\n' ' '); else v=$(/lib64/ld-linux-x86-64.so.2 --library-path $L $c --version 2>&1 | head -2 | tr '\n' ' '); fi
  echo "   --version: $v"
  echo "   strings version-like: $(strings -n 6 $c | grep -m6 -E '^(22|21|20|19)\.[0-9]+\.[0-9]+(git)?$|LLVM version [0-9.]+' | tr '\n' ' ')"
done
echo "== 3 OPTFLAGS of sampled base packages (armv7l binary rpm header)"
for r in $(ls $T/*__*.rpm | grep -v accel | sort); do b=$(basename $r .rpm); printf '   %-5s %-9s %s\n' ${b%%__*} ${b#*__} "$(q $r '%{OPTFLAGS}' | grep -o -E -- '-O[0-9sz]|-Og' | sort | uniq -c | tr -s ' ' | tr '\n' ' ')"; done
echo X8_DONE
