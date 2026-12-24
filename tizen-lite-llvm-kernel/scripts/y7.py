#!/usr/bin/env python3
# y6 (GCC server; creates 2 NEW files, changes nothing else): the X24UL LLVM-kernel manifests on bbs 1223.5 =
#   X24UL_O2_bbs1223_QB.txt (fix set v2)   + our shelves -> X24UL_O2_LLVMK_bbs1223_QB.txt
#   X24UL_Os_QB.txt          (fix set v2)   + our shelves -> X24UL_Os_LLVMK_bbs1223_QB.txt
# 12-24 v2: sources = fix set 14600265 + 14600291 (vd_memps) + 14599143 (resourced); a shelve already in the fix set is not added twice.
# Our shelves: X24UL kernel 14600285 + 19 module/extra shelves (s103/s105b/s107). Checks per target: source md5 as announced, the package
# line of every shelved path exists with the CL our shelve was made on, no second shelve on the same path (one shelve per path in QB),
# depot lines unchanged. Extra shelves found later: EXTRA="path/...@CL,..." (same checks). Refuses to overwrite unless FORCE=1 (backup kept).
import os, re, sys, socket, hashlib
if socket.gethostname() != 'riscv-Alienware-Aurora-R16': sys.exit('STOP: not the GCC Native Server')
D = '/home1/chengkai/vd_tree/qb_manifest'
T2 = '//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/'; PA = '//TIZEN/[MP_T101_2027_PARTIAL]/[X24UL_1G_UHD_2027_MP_Prj]/[INT]/PRODUCT_2027/'
OURS = [  # depot dir, CL the shelve is based on, shelve CL
 (T2 + 'SYSARCH/Sysarch/bsp/vdlinux', 14571061, 14600285),
 (T2 + 'VDLINUX/VDLinux_Module/SZDrv_core', 14488042, 14600226), (PA + 'SYSARCH/Sysarch/bt/modules-bt', 14587772, 14600228),
 (T2 + 'SYSTEM/System-fw/dlog-tv', 14488042, 14600227), (T2 + 'SECURITY/Security/sim-module', 14577135, 14600278),
 (T2 + 'VDLINUX/CSP/smart-deadlock-module', 14488042, 14600229), (T2 + 'SECURITY/secureos/trustzone-drivers', 14488042, 14600230),
 (T2 + 'SYSPLATFORM/Sysplatform/peri-drivers/tztv-adnc', 14488042, 14600231), (PA + 'SYSPLATFORM/Sysplatform/peri-drivers/tztv-audio-amp', 14582110, 14600232),
 (T2 + 'SYSPLATFORM/Sysplatform/peri-drivers/tztv-ethernet-switch', 14488042, 14600279), (PA + 'SYSPLATFORM/Sysplatform/peri-drivers/tztv-frc-tcon', 14571799, 14600233),
 (PA + 'SYSPLATFORM/Sysplatform/peri-drivers/tztv-hdmi-sw', 14567395, 14600234), (T2 + 'SYSPLATFORM/Sysplatform/peri-drivers/tztv-jackident', 14517737, 14600235),
 (T2 + 'SYSPLATFORM/Sysplatform/peri-drivers/tztv-micom', 14573362, 14600237), (PA + 'SYSPLATFORM/Sysplatform/peri-drivers/tztv-tuner', 14575229, 14600239),
 (T2 + 'SYSARCH/Sysarch/wifi/wifi-driver-rtl8852du', 14572148, 14600240), (T2 + 'SYSARCH/Sysarch/wifi/wifi-drivers-MTK', 14557059, 14600293),
 (T2 + 'SYSARCH/Sysarch/wifi/wifi-drivers-RTK', 14488042, 14600243), (T2 + 'SYSPLATFORM/Sysplatform/peri-drivers/vd_kernel-interfaces', 14516213, 14600290),
 (T2 + 'VDLINUX/CSP/vd_memps', 14488042, 14600291)]
for e in [x for x in os.environ.get('EXTRA', '').split(',') if x.strip()]:
    m = re.match(r'^(//.+)/\.\.\.@(\d+)$', e.strip()); m or sys.exit('STOP: bad EXTRA item %r' % e); OURS.append((m.group(1), None, int(m.group(2))))
# expected source md5s: the -Os track announces them; O2_MD5= / OS_MD5= override the defaults below
JOBS = [('X24UL_O2_bbs1223_QB.txt', os.environ.get('O2_MD5', '991ad6b49b0d06a792cb99d124fc0500'), 'X24UL_O2_LLVMK_bbs1223_QB.txt', 'O2'),
        ('X24UL_Os_QB.txt', os.environ.get('OS_MD5', 'c72b5170e95f04d016fcf48870b19e60'), 'X24UL_Os_LLVMK_bbs1223_QB.txt', '-Os')]
fp = lambda t: hashlib.md5(''.join(l + '\n' for l in t.split('\n') if re.search(r'/...@', l)).encode()).hexdigest()
for src, want, dst, lev in JOBS:
    S, T = os.path.join(D, src), os.path.join(D, dst); s = open(S).read(); L = s.split('\n'); fm = hashlib.md5(s.encode()).hexdigest()
    print('== %s (md5 %s) -> %s' % (src, fm, dst))
    if fm != want: print('   STOP: md5 is not the announced %s, nothing written for this one' % want); continue
    if os.path.exists(T):
        if os.environ.get('FORCE') != '1': print('   STOP: %s exists, nothing written (FORCE=1 regenerates it, old file kept as .bak-y6-<time>)' % dst); continue
        import shutil, time; b = T + '.bak-y6-' + time.strftime('%Y%m%dT%H%M%S'); shutil.copy2(T, b); print('   old file backed up: %s' % os.path.basename(b))
    i0 = L.index('PACKAGE LIST:'); i1 = L.index('SHELVE LIST:'); i2 = next(i for i in range(i1, len(L)) if L[i].startswith('rpm Add & Delete'))
    pkg = {l.split('/...@')[0]: int(l.split('/...@')[1]) for l in L[i0 + 1:i1] if '/...@' in l}
    shl = [l.strip() for l in L[i1 + 1:i2] if '/...@' in l]; sdirs = {l.split('/...@')[0] for l in shl}
    bad = []; same = set()
    for d, base, cl in OURS:
        if d not in pkg: bad.append('no package line for %s' % d)
        elif base and pkg[d] != base: bad.append('%s is @%d in %s, our shelve %d is based on @%d' % (d.rsplit('/', 1)[1], pkg[d], src, cl, base))
        if d in sdirs:
            have = [x for x in shl if x.startswith(d + '/')]
            if have == ['%s/...@%d' % (d, cl)]: same.add(d)  # fix set already carries exactly our shelve (e.g. vd_memps 14600291)
            else: bad.append('%s already has a shelve in %s: %s' % (d.rsplit('/', 1)[1], src, have))
    if bad: print('   STOP:\n      ' + '\n      '.join(bad)); continue
    add = ['%s/...@%d' % (d, cl) for d, base, cl in OURS if d not in same]
    if same: print('   already in the fix set, not added again: %s' % ', '.join(x.rsplit('/', 1)[1] for x in sorted(same)))
    last = max([i for i in range(i1 + 1, i2) if '/...@' in L[i]] or [i1])
    N = L[:last + 1] + add + L[last + 1:]
    hdr = ['# LLVM kernel (%s): clang 22.1.8 + LLD + MLGO from the bbs 1223.5 base, our X24UL kernel shelve 14600285 (recommended set:' % lev,
           '#   no unwind tables in modules; MTK sysfs fixes) + %d module/extra shelves (KantSU2e recommended fixes ported, optimal fixes).' % (len(OURS) - 1),
           '#   Base for this file: %s md5 %s (fix set: 14600265 + 14600291 + 14599143).' % (src, fm)]
    j = next(i for i, l in enumerate(N) if not l.startswith('#')); N = N[:j] + hdr + N[j:]; n = '\n'.join(N)
    if fp(n) == fp(s): print('   STOP: shelve lines not detected by the fingerprint, nothing written'); continue
    open(T, 'w').write(n)
    print('   written: +%d shelve lines (SHELVE LIST now %d), depot lines %d -> %d, depot fingerprint %s, file md5 %s' % (
        len(add), len(shl) + len(add), sum(bool(re.search(r'/...@', l)) for l in L), sum(bool(re.search(r'/...@', l)) for l in N), fp(n), hashlib.md5(n.encode()).hexdigest()))
    print('   PACKAGE LIST unchanged: %s' % ('yes' if [l for l in L[i0:i1]] == [l for l in N[N.index('PACKAGE LIST:'):N.index('SHELVE LIST:')]] else 'NO'))
print('Y6_DONE')
