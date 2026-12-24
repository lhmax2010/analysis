#!/bin/bash
# x5 (read-only): why does a base with LLVM 22.1.8 still ship a clang 19 accel; can our OBS build on the X24UL base?
#  A  tizen-10.1-base-neon snapshots: clang/llvm/qemu-accel/clang-accel versions + which /emul clang the accel packs
#  B  BASE2027 P4: llvm*/clang*/qemu-accel* dirs, recent CLs, qemu-accel spec lines that pack clang
#  C  our OBS Tizen:10.0:Base:Dev:LLVM: repo paths, prjconf accel lines, our qemu-accel, other projects on this OBS
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
P="p4 -c DEV-Toolchain-Tizen_Lite"; O="env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY osc -A http://168.219.245.220:80"
$P login -s >/dev/null 2>&1 || { echo "STOP: p4 ticket expired"; exit 1; }
echo "== A neon base snapshots"
python3 - <<'PY'
import io, re, ssl, gzip, urllib.request, xml.etree.ElementTree as ET
op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ssl._create_unverified_context()))
g = lambda u, t=600: op.open(u, timeout=t).read()
TOP = 'http://repos.vd.sec.samsung.net/base/tizen-10.1-base-neon/standard/'
snaps = sorted(set(re.findall(r'tizen-10\.1-base-neon-standard_(\d{8}\.\d+)/', g(TOP).decode('latin1'))))
print('   snapshots (%d): ... %s' % (len(snaps), ' '.join(snaps[-12:])))
pick = sorted(set([s for s in snaps if s == '20261119.1'] + snaps[-3:]))
C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'; RP = '{http://linux.duke.edu/metadata/rpm}'; F = '{http://linux.duke.edu/metadata/filelists}'
for s in pick:
    sb = TOP + 'tizen-10.1-base-neon-standard_%s/' % s
    try: print('   -- %s  top: %s' % (s, ' '.join(sorted(set(re.findall(r'href="([^"?/][^"]*/)"', g(sb).decode('latin1')))))[:200]))
    except Exception as e: print('   -- %s  %s' % (s, e)); continue
    for arch in ('armv7l', 'x86_64'):
        b = sb + 'repos/base/%s/packages/' % arch
        try: md = ET.fromstring(g(b + 'repodata/repomd.xml'))
        except Exception as e: print('      %s: no repo (%s)' % (arch, str(e)[:60])); continue
        loc = {x.get('type'): x.find(M + 'location').get('href') for x in md.findall(M + 'data')}
        want = re.compile(r'^(clang|llvm|libllvm.*|lld|qemu-accel-.*|clang-accel-.*|llvm-mlgo-compiler)$'); found = []
        for ev, el in ET.iterparse(io.BytesIO(gzip.decompress(g(b + loc['primary'], 1800))), events=('end',)):
            if el.tag == C + 'package':
                n = el.findtext(C + 'name')
                if want.match(n):
                    v = el.find(C + 'version'); found.append('%s-%s-%s(src %s)' % (n, v.get('ver'), v.get('rel'), (el.find(C + 'format').findtext(RP + 'sourcerpm') or '').replace('.src.rpm', '')))
                el.clear()
        print('      %s: %s' % (arch, '  '.join(sorted(found))))
        if arch != 'armv7l': continue
        for ev, el in ET.iterparse(io.BytesIO(gzip.decompress(g(b + loc['filelists'], 1800))), events=('end',)):
            if el.tag == F + 'package':
                if re.match(r'^(clang|qemu)-accel-', el.get('name')):
                    fs = [f.text for f in el.findall(F + 'file') if f.text and re.search(r'/emul/.*/(clang-[0-9]+|libLLVM[^/]*|libclang-cpp[^/]*|ld\.lld|lld)$', f.text)]
                    print('      files %s: %s' % (el.get('name'), ' '.join(fs)[:300] or '(no clang/LLVM files)'))
                el.clear()
PY
echo "== B BASE2027 P4"
U='//TIZEN/[MAIN]/[BASE2027_Prj]/[INT]/platform/upstream'
for d in $($P dirs "$U/llvm*" "$U/clang*" "$U/qemu-accel*" "$U/lld*" 2>/dev/null); do
  echo "   $d  latest: $($P changes -m3 -s submitted "$d/..." | cut -c1-110 | tr '\n' '|')"; done
for s in $($P files "$U/qemu-accel/packaging/..." 2>/dev/null | sed 's/#.*//'); do echo "   -- ${s#$U/}"; done
S="$U/qemu-accel/packaging/qemu-accel-armv7l.spec"
echo "   qemu-accel-armv7l.spec: $($P print -q "$S" | wc -l) lines; clang/llvm/POSTIN lines:"
$P print -q "$S" | grep -n -i -E 'clang|llvm|lld|POSTIN|^%package|^Version|^Release|^Source|_libdir.*emul' | head -120 | cut -c1-170 | sed 's/^/      /'
echo "== C our OBS"
$O meta prj Tizen:10.0:Base:Dev:LLVM 2>&1 | grep -E '<repository|<path|<arch' | sed 's/^/   /' | head -20
echo "   prjconf accel/toolchain lines:"; $O meta prjconf Tizen:10.0:Base:Dev:LLVM 2>&1 | grep -n -i -E 'accel|Preinstall:.*(clang|llvm)|_toolchain |%gcc_version' | head -20 | sed 's/^/      /'
echo "   packages: $($O ls Tizen:10.0:Base:Dev:LLVM 2>&1 | wc -l); accel/llvm ones: $($O ls Tizen:10.0:Base:Dev:LLVM 2>&1 | grep -i -E 'accel|llvm|clang' | tr '\n' ' ')"
for f in $($O ls Tizen:10.0:Base:Dev:LLVM qemu-accel 2>/dev/null | grep -E 'armv7l.*\.spec$'); do echo "   our qemu-accel $f clang lines:"
  $O cat Tizen:10.0:Base:Dev:LLVM qemu-accel $f 2>&1 | grep -n -i -E 'clang|llvm|POSTIN|^Version|^Release' | head -60 | cut -c1-170 | sed 's/^/      /'; done
echo "   qemu-accel log (last 3): $($O log Tizen:10.0:Base:Dev:LLVM qemu-accel 2>&1 | grep -E '^r[0-9]+ ' | head -3 | tr '\n' '|')"
echo "   projects on this OBS matching neon/10.1/2027/X24: $($O ls / 2>&1 | grep -i -E 'neon|10\.1|2027|x24' | tr '\n' ' ' | cut -c1-400)"
echo X5_DONE
