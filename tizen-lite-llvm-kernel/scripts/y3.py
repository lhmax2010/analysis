#!/usr/bin/env python3
# y3 (read-only, GCC server): X24UL 1223.7 source packages that ship .ko, with their depot path@CL from X24UL_O2_QB.txt
# (match by package dir name; otherwise by the rpm VCS tag). Output table is pasted into s103 on the LLVM server.
import io, re, os, sys, ssl, gzip, socket, subprocess, tempfile, urllib.request, xml.etree.ElementTree as ET
if socket.gethostname() != 'riscv-Alienware-Aurora-R16': sys.exit('STOP: not the GCC Native Server')
M = '/home1/chengkai/vd_tree/qb_manifest/X24UL_O2_QB.txt'
B = 'http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/repos/product/armv7l/packages/'
op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ssl._create_unverified_context()))
g = lambda u, t=1800: op.open(u, timeout=t).read()
C = '{http://linux.duke.edu/metadata/common}'; MD = '{http://linux.duke.edu/metadata/repo}'; RP = '{http://linux.duke.edu/metadata/rpm}'; F = '{http://linux.duke.edu/metadata/filelists}'
loc = {d.get('type'): d.find(MD + 'location').get('href') for d in ET.fromstring(g(B + 'repodata/repomd.xml')).findall(MD + 'data')}
src = {}; href = {}
for ev, el in ET.iterparse(io.BytesIO(gzip.decompress(g(B + loc['primary']))), events=('end',)):
    if el.tag == C + 'package':
        pid = el.findtext(C + 'checksum'); s = el.find(C + 'format').findtext(RP + 'sourcerpm') or ''
        m = re.match(r'^(.+)-[^-]+-[^-]+\.src\.rpm$', s); src[pid] = m.group(1) if m else s; href[pid] = el.find(C + 'location').get('href'); el.clear()
ko = {}
for ev, el in ET.iterparse(io.BytesIO(gzip.decompress(g(B + loc['filelists']))), events=('end',)):
    if el.tag == F + 'package':
        n = sum(1 for f in el.findall(F + 'file') if f.text and f.text.endswith('.ko'))
        if n: s = src.get(el.get('pkgid'), '?'); ko.setdefault(s, [0, el.get('pkgid')]); ko[s][0] += n
        el.clear()
lines = [l.strip() for l in open(M) if re.match(r'^//.*/\.\.\.@\d+', l.strip())]
bydir = {}
for l in lines: bydir.setdefault(l.split('/...@')[0].rsplit('/', 1)[1], []).append(l)
print('== %d source packages with .ko in X24UL 1223.7 (src | .ko count | depot path@CL | how matched)' % len(ko))
for s in sorted(ko):
    n, pid = ko[s]; hit = bydir.get(s, []); how = 'dir'
    if len(hit) != 1:
        with tempfile.TemporaryDirectory() as t:
            p = os.path.join(t, 'x.rpm'); open(p, 'wb').write(g(B + href[pid]))
            v = subprocess.run(['rpm', '-qp', '--nosignature', '--qf', '%{VCS}', p], capture_output=True, text=True).stdout.strip()
        dp = re.sub(r'#.*$', '', v); hit = [l for l in lines if l.split('/...@')[0] == dp.rstrip('/')]; how = 'vcs %s' % v[:60]
    print('%s\t%d\t%s\t%s' % (s, n, ' | '.join(hit) if hit else 'NOT FOUND', how))
print('Y3_DONE')
