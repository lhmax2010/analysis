[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - <<'PY'
# u1 (no sudo, ~2 min, run AFTER s134b printed S134B_DONE): stage the packages for the board check on a USB stick:
# the fixed core-tv rpms from s134b (perf/release/debug) + the LLVM kernel rpms of the A image (QB 38405241, b101).
import glob, gzip, hashlib, os, re, shutil, sys, time, urllib.request, xml.etree.ElementTree as ET
G = '/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/gbs'; A = 'http://repos.vd.sec.samsung.net/priv/168.219.236.62:81/PRV/builds/b101/19784101/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.6/'
runs = sorted(glob.glob(G + '/s134b-*'))
if not runs or 'S134B_DONE' not in open(runs[-1] + '/report.txt', errors='replace').read(): sys.exit('STOP: s134b has not printed S134B_DONE')
W = runs[-1]; cl = open(W + '/c.cl').read().strip(); D = '/home1/chengkai/vd-tree/usb_s134b_%s' % cl
if os.path.exists(D): sys.exit('STOP: %s exists' % D)
os.makedirs(D + '/core-tv-fixed'); os.makedirs(D + '/llvm-kernel-A')
for r in glob.glob(W + '/GBS-ROOT/local/repos/*/armv7l/RPMS/tztv-media-mtk-core-tv*.rpm'): shutil.copy(r, D + '/core-tv-fixed/')
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); g = lambda u: op.open(u, timeout=600).read()
M = '{http://linux.duke.edu/metadata/repo}'; C = '{http://linux.duke.edu/metadata/common}'; pb = A + 'repos/product/armv7l/packages/'
md = ET.fromstring(g(pb + 'repodata/repomd.xml')); loc = {x.get('type'): x.find(M + 'location').get('href') for x in md.findall(M + 'data')}
raw = g(pb + loc['primary']); pr = ET.fromstring(gzip.decompress(raw) if loc['primary'].endswith('.gz') else raw)
for p in pr.findall(C + 'package'):
    n = p.find(C + 'name').text
    if re.match(r'^tztv-kernel(-perf|-release|-debug)?$', n) and p.find(C + 'arch').text == 'armv7l':
        h = p.find(C + 'location').get('href'); open(D + '/llvm-kernel-A/' + os.path.basename(h), 'wb').write(g(pb + h))
lines = []
for f in sorted(glob.glob(D + '/*/*.rpm')):
    lines.append('%s  %s  %d' % (hashlib.md5(open(f, 'rb').read()).hexdigest(), os.path.relpath(f, D), os.path.getsize(f)))
open(D + '/MD5SUMS.txt', 'w').write('\n'.join(lines) + '\n')
open(D + '/README.txt', 'w').write('Board check of mdp_core_mtk shelve %s (utpa2k fix):\n1 flash the MODS image (QB 38405505, b253), enable root\n2 install llvm-kernel-A/* (LLVM kernel of QB 38405241) the same way as HQ\'s 12-27 kernel overlay, and core-tv-fixed/*perf*.rpm (and the others for completeness)\n3 reboot; check /proc/version (clang 22.1.8, LLD 22.1.8), dmesg: "utpa2k mod ld" and no Oops / "Unable to handle kernel", lsmod, Home UI + audio\n' % cl)
print('staged in %s (shelve %s):' % (D, cl)); [print('   ' + l) for l in lines]; print('U1_DONE')
PY
