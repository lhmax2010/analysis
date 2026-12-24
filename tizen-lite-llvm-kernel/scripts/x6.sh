#!/bin/bash
# x6 (read-only): which base has LLVM 22.1.8 with a clang-19 accel; what the base build manifests list;
#                 how far our OBS base is from the X24UL neon base; the Neon projects on our OBS
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
O="env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY osc -A http://168.219.245.220:80"
python3 - <<'PY'
import io, re, ssl, gzip, urllib.request, xml.etree.ElementTree as ET
op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ssl._create_unverified_context()))
def g(u, t=600):
    try: return op.open(u, timeout=t).read()
    except Exception as e: return None
C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'; RP = '{http://linux.duke.edu/metadata/rpm}'; F = '{http://linux.duke.edu/metadata/filelists}'
def md(b):
    x = g(b + 'repodata/repomd.xml'); return None if x is None else {d.get('type'): d.find(M + 'location').get('href') for d in ET.fromstring(x).findall(M + 'data')}
def prim(b, loc):
    for ev, el in ET.iterparse(io.BytesIO(gzip.decompress(g(b + loc['primary'], 1800))), events=('end',)):
        if el.tag == C + 'package':
            v = el.find(C + 'version'); yield el.findtext(C + 'name'), v.get('ver'), v.get('rel'), (el.find(C + 'format').findtext(RP + 'sourcerpm') or ''); el.clear()
W = re.compile(r'^(clang|llvm|qemu-accel-.*|clang-accel-.*|llvm-mlgo-compiler)$')
def tool(sb):
    for arch in ('armv7l', 'x86_64'):
        b = sb + 'repos/base/%s/packages/' % arch; loc = md(b)
        if not loc: print('      %s: no repo' % arch); continue
        print('      %s: %s' % (arch, '  '.join(sorted('%s-%s-%s' % (n, v, r) for n, v, r, s in prim(b, loc) if W.match(n)))))
        if arch == 'armv7l':
            for ev, el in ET.iterparse(io.BytesIO(gzip.decompress(g(b + loc['filelists'], 1800))), events=('end',)):
                if el.tag == F + 'package':
                    if re.match(r'^clang-accel-', el.get('name')):
                        print('      files %s: %s' % (el.get('name'), ' '.join(f.text for f in el.findall(F + 'file') if f.text and re.search(r'/emul/usr/bin/clang-[0-9]+$', f.text))))
                    el.clear()
def builddata(sb):
    t = g(sb + 'builddata/')
    if t is None: print('      builddata: none'); return
    fs = sorted(set(re.findall(r'href="([^"?/][^"]*)"', t.decode('latin1')))); print('      builddata: %s' % ' '.join(fs)[:300])
    for f in fs:
        if f.endswith('/') or not re.search(r'manifest|\.xml$|\.txt$|\.csv$|\.json$|packages', f, re.I): continue
        x = g(sb + 'builddata/' + f, 300)
        if x is None: continue
        if f.endswith('.gz'): x = gzip.decompress(x)
        hits = [l.strip()[:200] for l in x.decode('latin1').splitlines() if re.search(r'upstream/(llvm|qemu-accel|clang)|"(llvm|llvm-22|qemu-accel)"|name="(llvm|llvm-22|qemu-accel)"|\b(llvm-22|qemu-accel)\b', l)]
        print('      %s: %d lines; llvm/qemu-accel: %s' % (f, x.count(b'\n'), ' || '.join(hits[:6]) or '-'))
TOPS = {'10.1-base': 'http://repos.vd.sec.samsung.net/base/tizen-10.1-base/standard/', 'neon': 'http://repos.vd.sec.samsung.net/base/tizen-10.1-base-neon/standard/'}
for k, top in TOPS.items():
    t = g(top)
    if t is None: print('== %s: no index at %s' % (k, top)); continue
    pre = top.rstrip('/').split('/')[-2] + '-standard_'
    snaps = sorted(set(re.findall(re.escape(pre) + r'(\d{8}\.\d+)/', t.decode('latin1'))))
    print('== %s snapshots (%d): ... %s' % (k, len(snaps), ' '.join(snaps[-8:])))
    for s in (snaps[-3:] if k == '10.1-base' else snaps[-1:]):
        sb = top + pre + s + '/'; print('   -- %s' % s); tool(sb); builddata(sb)
print('== source versions: neon 20261119.1 (X24UL base) vs our OBS base, armv7l')
def srcs(b):
    loc = md(b)
    if not loc: return None
    d = {}
    for n, v, r, s in prim(b, loc):
        m = re.match(r'^(.+)-([^-]+)-([^-]+)\.src\.rpm$', s)
        if m: d[m.group(1)] = m.group(2)
    return d
N = srcs('http://repos.vd.sec.samsung.net/base/tizen-10.1-base-neon/standard/tizen-10.1-base-neon-standard_20261119.1/repos/base/armv7l/packages/')
for snap in ('20261222.3', '20261221.2'):
    A = srcs('http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_%s/repos/base/armv7l/packages/' % snap)
    if A: break
print('   our snapshot %s; neon sources %d, ours %d' % (snap, len(N), len(A)))
same = sorted(k for k in N if A.get(k) == N[k]); diff = sorted(k for k in N if k in A and A[k] != N[k])
print('   same version %d, different version %d, only neon %d, only ours %d' % (len(same), len(diff), len([k for k in N if k not in A]), len([k for k in A if k not in N])))
print('   different: ' + ' '.join('%s(%s|%s)' % (k, N[k], A[k]) for k in diff)[:2500])
print('   only neon: ' + ' '.join(sorted(k for k in N if k not in A))[:1200])
print('   only ours: ' + ' '.join(sorted(k for k in A if k not in N))[:1200])
PY
echo "== Neon projects on our OBS"
for p in Tizen:10.0:Base:Neon Tizen:10.0:Base:Neon:Clone Tizen:10.0:Base:Neon:build TIZEN:9.0:Base:Neon; do
  echo "   -- $p: $($O meta prj $p 2>&1 | grep -E '<title|userid=|<path|<repository' | sed 's/^ *//' | tr '\n' ' ' | cut -c1-400)"
  echo "      packages: $($O ls $p 2>&1 | wc -l); llvm Version: $($O cat $p llvm llvm.spec 2>/dev/null | grep -m1 '^Version') ; last change of llvm: $($O log $p llvm 2>&1 | grep -m1 -E '^r[0-9]+ ')"
  echo "      prjconf neon/fpu/opt lines: $($O meta prjconf $p 2>&1 | grep -i -E 'neon|mfpu|mfloat|march|mcpu|^%?optflags' | head -6 | tr '\n' '|' | cut -c1-500)"; done
echo "   -- ours Tizen:10.0:Base:Dev:LLVM prjconf neon/fpu/opt lines: $($O meta prjconf Tizen:10.0:Base:Dev:LLVM 2>&1 | grep -i -E 'neon|mfpu|mfloat|march|mcpu|^%?optflags' | head -6 | tr '\n' '|' | cut -c1-500)"
echo X6_DONE
