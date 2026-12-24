#!/bin/bash
# x11 (read-only): x9 compared gcc-contrib with the wrong P4 path (platform/upstream). HQ 1223.5 builds VD_PKGS/gcc-contrib @14301745.
#  1 ours vs VD_PKGS/gcc-contrib @14301745 (file md5, spec diff)   2 our own OBS changes r5->r6 (12-21)   3 clang-contrib binaries + files
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; P="p4 -c DEV-Toolchain-Tizen_Lite"
O="env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY osc -A http://168.219.245.220:80"; PRJ=Tizen:10.0:Base:Dev:LLVM
V='//TIZEN/[MAIN]/[BASE2027_Prj]/[INT]/VD_PKGS/gcc-contrib'
$P login -s >/dev/null 2>&1 || { echo "STOP: p4 ticket expired"; exit 1; }
T=$(mktemp -d $ROOT/gbs/x11-XXXX); trap 'rm -rf "${T:?}"' EXIT; mkdir -p $T/hq $T/ours
echo "== 1 gcc-contrib: ours vs $V @14301745"
echo "   P4 latest: $($P changes -m3 -s submitted "$V/..." | cut -c1-110 | tr '\n' '|')"
$P fstat -Ol "$V/packaging/...@14301745" 2>/dev/null | awk 'BEGIN{RS=""} {f=""; a=""; m=""; n=split($0,L,"\n"); for(i=1;i<=n;i++){split(L[i],F," "); if(F[2]=="depotFile")f=F[3]; if(F[2]=="headAction")a=F[3]; if(F[2]=="digest")m=F[3]} if(f!="" && a!~/delete/){sub(/.*\/packaging\//,"",f); print tolower(m), f}}' | sort -k2 > $T/hq.md5
$O api "/source/$PRJ/gcc-contrib" 2>/dev/null | sed -n 's/.*name="\([^"]*\)" md5="\([0-9a-f]*\)".*/\2 \1/p' | sort -k2 > $T/ours.md5
echo "   HQ files $(wc -l < $T/hq.md5), ours $(wc -l < $T/ours.md5); differing:"
join -1 2 -2 2 -a1 -a2 -e MISSING -o 0,1.1,2.1 $T/hq.md5 $T/ours.md5 | awk '$2!=$3{printf "      %-34s HQ %-12.12s ours %-12.12s\n", $1, $2, $3}'
for f in $(join -1 2 -2 2 -o 0,1.1,2.1 $T/hq.md5 $T/ours.md5 | awk '$2!=$3{print $1}'); do
  $P print -q "$V/packaging/$f@14301745" > $T/hq/$f; $O cat $PRJ gcc-contrib $f > $T/ours/$f 2>/dev/null
  echo "   -- diff $f (HQ < / ours >):"; diff $T/hq/$f $T/ours/$f | grep -E '^[<>]' | head -40 | cut -c1-220 | sed 's/^/      /'; done
echo "== 2 our OBS gcc-contrib history and r5 -> r6 change"
$O log $PRJ gcc-contrib 2>&1 | head -30 | cut -c1-220 | sed 's/^/   /'
$O rdiff $PRJ gcc-contrib -r 5:6 2>&1 | head -60 | cut -c1-220 | sed 's/^/   /'
echo "== 3 clang-contrib binaries (ours 20261222.3)"
python3 - "$T" <<'PY'
import io, re, ssl, sys, gzip, urllib.request, xml.etree.ElementTree as ET
T = sys.argv[1]
op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ssl._create_unverified_context()))
g = lambda u, t=900: op.open(u, timeout=t).read()
C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'; RP = '{http://linux.duke.edu/metadata/rpm}'
b = 'http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261222.3/repos/base/armv7l/packages/'
h = [x.find(M + 'location').get('href') for x in ET.fromstring(g(b + 'repodata/repomd.xml')).findall(M + 'data') if x.get('type') == 'primary'][0]
for ev, el in ET.iterparse(io.BytesIO(gzip.decompress(g(b + h, 1800))), events=('end',)):
    if el.tag == C + 'package':
        if (el.find(C + 'format').findtext(RP + 'sourcerpm') or '').startswith('clang-contrib-'):
            n = el.findtext(C + 'name'); print('   binary %s.%s' % (n, el.findtext(C + 'arch')))
            open('%s/cc__%s.rpm' % (T, n), 'wb').write(g(b + el.find(C + 'location').get('href'), 1800))
        el.clear()
PY
for r in $T/cc__*.rpm; do [ -f "$r" ] || continue; echo "   $(basename $r .rpm): $(rpm -qlp --nosignature $r 2>/dev/null | tr '\n' ' ' | cut -c1-400)"
  echo "      requires: $(rpm -qp --requires --nosignature $r 2>/dev/null | grep -v rpmlib | tr '\n' ' ' | cut -c1-200)"; done
echo X11_DONE
