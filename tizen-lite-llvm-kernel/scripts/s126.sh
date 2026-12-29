[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && cat > /tmp/s126.sh <<'EOF'
#!/bin/bash
# s126: sdk-core build-native timeout 1200 -> 7200 s in our OBS project Tizen:10.0:Base:Dev:LLVM (same change as HQ P4 CL 14487833,
# 0002-tizen.sh.patch). Step 1-3 read-only; step 4 commits ONLY if every gate passes. User approved the OBS write on 12-28 22:16 PST.
set -u; PRJ=Tizen:10.0:Base:Dev:LLVM; PK=sdk-core; OUT=/tmp/s126.txt
O() { env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY osc -A http://168.219.245.220:80 "$@"; }
die() { echo "S126_STOP: $*"; exit 1; }
exec > >(tee $OUT) 2>&1
W=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/s126_$(date +%Y%m%dT%H%M%S); mkdir -p $W || die "mkdir $W"; cd $W
echo "== 1 sdk-core rpm in the published OBS base 20261225.1: timeout lines in tizen.sh"
env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - <<'PY' || exit 1
import gzip, os, subprocess, sys, urllib.request, xml.etree.ElementTree as ET
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=120).read()
C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'
b = 'http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261225.1/repos/base/armv7l/packages/'
h = [x.find(M + 'location').get('href') for x in ET.fromstring(g(b + 'repodata/repomd.xml')).findall(M + 'data') if x.get('type') == 'primary'][0]
raw = g(b + h); raw = gzip.decompress(raw) if h.endswith('.gz') else raw
p = [p for p in ET.fromstring(raw).findall(C + 'package') if p.find(C + 'name').text == 'sdk-core'][0]
open('base.rpm', 'wb').write(g(b + p.find(C + 'location').get('href'))); os.makedirs('base', exist_ok=True)
subprocess.run('cd base && rpm2cpio ../base.rpm | cpio -idmu --quiet 2>/dev/null', shell=True)
print('   ' + subprocess.run(['rpm', '-qp', '--nosignature', '--qf', '%{NAME}-%{VERSION}-%{RELEASE} built %{BUILDTIME:date} disturl %{DISTURL}', 'base.rpm'], capture_output=True, text=True).stdout)
t = 'base/usr/tizen-studio/tools/ide/bin/tizen.sh'
if not os.path.exists(t): sys.exit('S126_STOP: tizen.sh not in the rpm')
L = [(i + 1, l.strip()) for i, l in enumerate(open(t).read().split('\n')) if 'TIMEOUT_CMD' in l]
[print('   %4d: %s' % x) for x in L]
open('base_timeout.txt', 'w').write('\n'.join(l for _, l in L))
PY
if grep -q 'TIMEOUT_CMD 7200' base_timeout.txt && ! grep -q 'TIMEOUT_CMD 1200' base_timeout.txt; then echo "S126_DONE: OBS base sdk-core already has 7200 s -> A/B/C need no change, nothing written"; exit 0; fi
grep -q 'TIMEOUT_CMD 1200' base_timeout.txt || die "base tizen.sh has neither 1200 nor 7200 (see above), nothing written"

echo "== 2 OBS package $PRJ/$PK (read-only)"
O ls "$PRJ" | grep -qx "$PK" || die "package $PK not in $PRJ"
O ls -v "$PRJ" "$PK" | sed 's/^/   /'
O ls "$PRJ" "$PK" | grep -qx _link && die "$PK is a _link package; tell the LLVM PM before writing"
echo "   packages that build-depend on $PK (armv7l):"
DEP=$(O whatdependson "$PRJ" "$PK" standard armv7l 2>/dev/null | sed -n '2,$p' | sed 's/^ *//' | grep -v '^$')
echo "$DEP" | sed 's/^/      /'; ND=$(echo "$DEP" | grep -c . ); echo "   count: $ND"
[ "$ND" -le 20 ] || die "$ND packages would rebuild; tell the LLVM PM before writing"

echo "== 3 checkout and edit (local only)"
O co "$PRJ" "$PK" >/dev/null || die "osc co"; cd "$PRJ/$PK"
PF=$(ls | grep -E '^0002-tizen\.sh\.patch$'); [ -n "$PF" ] || die "0002-tizen.sh.patch not in the package (files: $(ls | tr '\n' ' '))"
N=$(grep -cE '^\+.*TIMEOUT_CMD 1200' "$PF"); [ "$N" = 1 ] || die "expected 1 added line with 'TIMEOUT_CMD 1200' in $PF, found $N"
cp "$PF" /tmp/s126_patch_before; sed -i -E '/^\+.*TIMEOUT_CMD 1200/ s/TIMEOUT_CMD 1200/TIMEOUT_CMD 7200/' "$PF"
diff /tmp/s126_patch_before "$PF" | sed 's/^/   /'
C=$(diff /tmp/s126_patch_before "$PF" | grep -c '^[<>]'); [ "$C" = 2 ] || die "patch diff has $C changed lines, expected 1 removed + 1 added"
O status | sed 's/^/   status: /'; [ "$(O status | grep -c .)" = 1 ] || die "more than one file changed"

echo "== 4 commit to OBS"
O commit -m "sdk-core: tizen.sh build-native timeout 1200 -> 7200 s (same change as P4 CL 14487833, 0002-tizen.sh.patch); native-home fails at the 20 min limit on slow workers" || die "osc commit failed"
O ls -v "$PRJ" "$PK" | grep 0002 | sed 's/^/   /'; O log "$PRJ" "$PK" 2>/dev/null | head -6 | sed 's/^/   /'
sleep 60; O results "$PRJ" "$PK" | sed 's/^/   /'
echo "S126_DONE: committed. Workdir $W. Next: wait for $PK to build, then for the next base snapshot; check it with this script's step 1 on the new URL."
EOF
chmod +x /tmp/s126.sh && sha256sum /tmp/s126.sh | cut -c1-12 && bash /tmp/s126.sh; tail -n 3 /tmp/s126.txt
