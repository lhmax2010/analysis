#!/usr/bin/env python3
# y2 (GCC server, creates ONE new file, changes nothing else): GCC reference manifest for the X24UL LLVM-kernel pair =
# X24UL_O2_QB.txt with ONLY the Base URL changed from neon 20261119.1 to HQ bbs tizen-10.1-base-standard_20261223.5.
import os, re, sys, socket, hashlib, difflib
if socket.gethostname() != 'riscv-Alienware-Aurora-R16': sys.exit('STOP: not the GCC Native Server')
D = '/home1/chengkai/vd_tree/qb_manifest'; SRC = os.path.join(D, 'X24UL_O2_QB.txt'); DST = os.path.join(D, 'X24UL_O2_bbs1223_QB.txt')
NEW = 'http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/'
if os.path.exists(DST): sys.exit('STOP: %s exists, NOTHING WRITTEN' % DST)
s = open(SRC).read(); L = s.split('\n')
fp = lambda t: hashlib.md5(''.join(l + '\n' for l in t.split('\n') if re.search(r'/...@', l)).encode()).hexdigest()
if fp(s) != 'e6c6346071b986237e8c6c6503c205d6': sys.exit('STOP: X24UL_O2_QB.txt depot fingerprint %s != e6c63460... (file changed?), NOTHING WRITTEN' % fp(s))
hdr = [i for i, l in enumerate(L) if l.strip().lower().startswith('base url')]
if len(hdr) != 1: sys.exit('STOP: %d "Base URL" headers, NOTHING WRITTEN' % len(hdr))
i = hdr[0]; j = next((k for k in range(i, min(i + 4, len(L))) if re.search(r'https?://', L[k])), None)
if j is None or 'tizen-10.1-base-neon' not in L[j]: sys.exit('STOP: base URL line not found or not neon: %r, NOTHING WRITTEN' % (L[j] if j is not None else None))
old = L[j]; L[j] = re.sub(r'https?://\S+', NEW, old); n = '\n'.join(L)
for k, l in enumerate(L[:12]):
    if l.startswith('#') and ('neon' in l or 'base' in l.lower()): print('   note: header comment line %d still says: %s' % (k + 1, l[:160]))
if fp(n) != fp(s): sys.exit('STOP: depot lines changed, NOTHING WRITTEN')
open(DST, 'w').write(n)
print('== %s created from %s' % (os.path.basename(DST), os.path.basename(SRC)))
print('   diff:'); [print('      ' + d) for d in difflib.unified_diff(s.split('\n'), n.split('\n'), lineterm='', n=0) if not d.startswith(('---', '+++'))]
print('   depot fingerprint (grep "/...@" | md5sum): %s (unchanged)   file md5 %s   depot lines %d' % (fp(n), hashlib.md5(n.encode()).hexdigest(), sum(bool(re.search(r'/...@', l)) for l in L)))
print('Y2_DONE')
