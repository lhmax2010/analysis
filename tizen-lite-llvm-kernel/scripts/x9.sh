#!/bin/bash
# x9 (read-only): gap between HQ's -Os base (bbs tizen-10.1-base 20261223.5) and our OBS base (Tizen:10.0:Base:Dev:LLVM, snapshot 20261222.3)
#  1 source package versions (armv7l)          2 llvm: HQ llvm-22 @14540048 (in 1223.5) and @14598561 (new models) vs our OBS llvm
#  3 qemu-accel, gcc-contrib, clang-contrib     4 build.conf of 1223.5 vs our prjconf
# Full diffs are kept in $W; the report prints the key parts.
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; P="p4 -c DEV-Toolchain-Tizen_Lite"
O="env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY osc -A http://168.219.245.220:80"; PRJ=Tizen:10.0:Base:Dev:LLVM
U='//TIZEN/[MAIN]/[BASE2027_Prj]/[INT]/platform/upstream'
BB=http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/
W=$ROOT/gbs/x9-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p $W; echo "W $W"
$P login -s >/dev/null 2>&1 || { echo "STOP: p4 ticket expired"; exit 1; }
echo "== 1 source versions, bbs 20261223.5 vs ours 20261222.3 (armv7l)"
python3 - "$BB" $W <<'PY'
import io, re, ssl, sys, gzip, urllib.request, xml.etree.ElementTree as ET
op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ssl._create_unverified_context()))
g = lambda u, t=900: op.open(u, timeout=t).read()
C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'; RP = '{http://linux.duke.edu/metadata/rpm}'
def srcs(b):
    h = [x.find(M + 'location').get('href') for x in ET.fromstring(g(b + 'repodata/repomd.xml')).findall(M + 'data') if x.get('type') == 'primary'][0]; d = {}
    for ev, el in ET.iterparse(io.BytesIO(gzip.decompress(g(b + h, 1800))), events=('end',)):
        if el.tag == C + 'package':
            m = re.match(r'^(.+)-([^-]+)-([^-]+)\.src\.rpm$', el.find(C + 'format').findtext(RP + 'sourcerpm') or '')
            if m: d[m.group(1)] = m.group(2)
            el.clear()
    return d
H = srcs(sys.argv[1] + 'repos/base/armv7l/packages/')
A = srcs('http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261222.3/repos/base/armv7l/packages/')
diff = sorted(k for k in H if k in A and A[k] != H[k])
print('   HQ %d, ours %d, same version %d, different %d, only HQ %d, only ours %d' % (len(H), len(A), sum(A.get(k) == H[k] for k in H), len(diff), len([k for k in H if k not in A]), len([k for k in A if k not in H])))
print('   different (HQ|ours): ' + ' '.join('%s(%s|%s)' % (k, H[k], A[k]) for k in diff))
print('   only HQ: ' + ' '.join(sorted(k for k in H if k not in A)))
print('   only ours: ' + ' '.join(sorted(k for k in A if k not in H)))
open(sys.argv[2] + '/hq_build.conf', 'wb').write(g(sys.argv[1] + 'builddata/' + [f for f in re.findall(r'href="([^"?/]*build\.conf)"', g(sys.argv[1] + 'builddata/').decode('latin1'))][0]))
PY
# package dir in OBS vs P4 path: file list with md5, spec diff
cmp_pkg() { # $1 label  $2 obs package  $3 p4 dir@rev
  local d=$W/$1; mkdir -p $d/hq $d/ours
  $P fstat -Ol "$3" 2>/dev/null | awk 'BEGIN{RS=""} {f=""; a=""; m=""; n=split($0,L,"\n"); for(i=1;i<=n;i++){split(L[i],F," "); if(F[2]=="depotFile")f=F[3]; if(F[2]=="headAction")a=F[3]; if(F[2]=="digest")m=F[3]} if(f!="" && a!~/delete/){sub(/.*\/packaging\//,"",f); print tolower(m), f}}' | sort -k2 > $d/hq.md5
  $O api "/source/$PRJ/$2" 2>/dev/null | sed -n 's/.*name="\([^"]*\)" md5="\([0-9a-f]*\)".*/\2 \1/p' | sort -k2 > $d/ours.md5
  echo "   -- $1: HQ files $(wc -l < $d/hq.md5), ours $(wc -l < $d/ours.md5)"
  join -1 2 -2 2 -a1 -a2 -e MISSING -o 0,1.1,2.1 $d/hq.md5 $d/ours.md5 | awk '$2!=$3{printf "      %-48s HQ %-12.12s ours %-12.12s\n", $1, $2, $3}'
  for s in $(awk '{print $2}' $d/hq.md5 | grep '\.spec$'); do $P print -q "${3%/...*}/$s${3##*...}" > $d/hq/$s 2>/dev/null; $O cat $PRJ $2 $s > $d/ours/$s 2>/dev/null
    n=$(diff $d/hq/$s $d/ours/$s | grep -c '^[<>]'); echo "      spec $s: $n changed lines (full: diff $d/hq/$s $d/ours/$s)"; done
}
echo "== 2 llvm"
cmp_pkg llvm-hq1223 llvm "$U/llvm-22/packaging/...@14540048"
cmp_pkg llvm-hqnew llvm "$U/llvm-22/packaging/...@14598561"
echo "   key spec lines that differ, HQ @14598561 (<) vs ours (>):"
diff $W/llvm-hqnew/hq/llvm.spec $W/llvm-hqnew/ours/llvm.spec 2>/dev/null | grep -E '^[<>]' | grep -i -E 'Source|Patch|cmake|-D[A-Z_]+=|mlgo|tflite|tensorflow|model|LINKER|lld|BOLT|PGO|profdata|LTO|Release:|Version:|BuildRequires|%define|%global|_BUILD_|bootstrap|stage' | head -80 | cut -c1-200 | sed 's/^/      /'
echo "   P4 llvm-22 changes 14540048..14598561: $($P changes -s submitted "$U/llvm-22/...@14540049,@14598561" | cut -c1-120 | tr '\n' '|')"
echo "== 3 qemu-accel / gcc-contrib / clang-contrib"
cmp_pkg qemu-accel qemu-accel "$U/qemu-accel/packaging/...@13584803"
diff $W/qemu-accel/hq/qemu-accel-armv7l.spec $W/qemu-accel/ours/qemu-accel-armv7l.spec 2>/dev/null | head -20 | cut -c1-200 | sed 's/^/      /'
for p in gcc-contrib clang-contrib; do d=$($P dirs "$U/$p" 2>/dev/null); echo "   $p in BASE2027: ${d:-absent}"; [ -n "$d" ] && cmp_pkg $p $p "$U/$p/packaging/..."; done
diff $W/gcc-contrib/hq/gcc-contrib.spec $W/gcc-contrib/ours/gcc-contrib.spec 2>/dev/null | head -30 | cut -c1-200 | sed 's/^/      /'
echo "== 4 build.conf of 1223.5 vs our prjconf"
$O meta prjconf $PRJ > $W/ours.prjconf 2>/dev/null
echo "   lines: HQ $(wc -l < $W/hq_build.conf), ours $(wc -l < $W/ours.prjconf), changed lines $(diff $W/hq_build.conf $W/ours.prjconf | grep -c '^[<>]') (full: diff $W/hq_build.conf $W/ours.prjconf)"
diff $W/hq_build.conf $W/ours.prjconf | grep -E '^[<>]' | grep -i -E 'clang|llvm|accel|lld|optflags|-O[0-9sz]|toolchain|Preinstall|Required|Support|Substitute|cflags|gcc_version' | head -60 | cut -c1-200 | sed 's/^/      /'
echo X9_DONE
