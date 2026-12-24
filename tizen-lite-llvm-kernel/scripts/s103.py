#!/usr/bin/env python3
# s103: TEST-ONLY shelves of the KantSU2e clang module fixes, ported to the X24UL module packages (one shelve CL per package).
# For each X24UL package that has a KantSU2e fix shelve: every shelved file -> compare KantSU2e base (#rev of the shelve) with the
# X24UL file @CL of X24UL_O2_QB.txt: identical -> our content; different -> 3-way merge (git merge-file), 0 conflicts required;
# file absent on X24UL -> added. A package with any conflict is NOT shelved (reported). revert -k after each shelve.
# Packages without a KantSU2e shelve are listed for the local GBS (s104). Nothing is submitted.
import os, re, sys, socket, subprocess, hashlib, time
if socket.gethostname() != 'risc-v-Alienware-Aurora-R16': sys.exit('STOP: not the LLVM Native Server')
ROOT = '/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel'; C4 = 'DEV-Toolchain-Tizen_Lite'
W = '%s/gbs/s103-%s' % (ROOT, time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())); os.makedirs(W)
LOG = open(W + '/report.txt', 'w')
def out(s=''): print(s); LOG.write(s + '\n'); LOG.flush()
def p4(*a, inp=None, ok=False):
    r = subprocess.run(['p4', '-c', C4] + list(a), capture_output=True, input=inp)
    if r.returncode and not ok: out('STOP: p4 %s: %s' % (' '.join(a)[:200], r.stderr.decode('latin1')[:300])); sys.exit(1)
    return r.stdout
T2 = '//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/'; PA = '//TIZEN/[MP_T101_2027_PARTIAL]/[X24UL_1G_UHD_2027_MP_Prj]/[INT]/PRODUCT_2027/'
X = {  # X24UL package dir -> (depot dir, CL)  (from y3 / X24UL_O2_QB.txt)
 'trustzone-drivers': (T2 + 'SECURITY/secureos/trustzone-drivers', 14488042), 'sim-module': (T2 + 'SECURITY/Security/sim-module', 14577135),
 'modules-bt': (PA + 'SYSARCH/Sysarch/bt/modules-bt', 14587772), 'wifi-driver-rtl8852du': (T2 + 'SYSARCH/Sysarch/wifi/wifi-driver-rtl8852du', 14572148),
 'wifi-drivers-MTK': (T2 + 'SYSARCH/Sysarch/wifi/wifi-drivers-MTK', 14557059), 'wifi-drivers-RTK': (T2 + 'SYSARCH/Sysarch/wifi/wifi-drivers-RTK', 14488042),
 'tztv-adnc': (T2 + 'SYSPLATFORM/Sysplatform/peri-drivers/tztv-adnc', 14488042), 'tztv-audio-amp': (PA + 'SYSPLATFORM/Sysplatform/peri-drivers/tztv-audio-amp', 14582110),
 'tztv-ethernet-switch': (T2 + 'SYSPLATFORM/Sysplatform/peri-drivers/tztv-ethernet-switch', 14488042), 'tztv-frc-tcon': (PA + 'SYSPLATFORM/Sysplatform/peri-drivers/tztv-frc-tcon', 14571799),
 'tztv-hdmi-sw': (PA + 'SYSPLATFORM/Sysplatform/peri-drivers/tztv-hdmi-sw', 14567395), 'tztv-jackident': (T2 + 'SYSPLATFORM/Sysplatform/peri-drivers/tztv-jackident', 14517737),
 'tztv-micom': (T2 + 'SYSPLATFORM/Sysplatform/peri-drivers/tztv-micom', 14573362), 'tztv-tuner': (PA + 'SYSPLATFORM/Sysplatform/peri-drivers/tztv-tuner', 14575229),
 'dlog-tv': (T2 + 'SYSTEM/System-fw/dlog-tv', 14488042), 'smart-deadlock-module': (T2 + 'VDLINUX/CSP/smart-deadlock-module', 14488042),
 'SZDrv_core': (T2 + 'VDLINUX/VDLinux_Module/SZDrv_core', 14488042)}
K = {'trustzone-drivers': 14585296, 'sim-module': 14585293, 'modules-bt': 14585279, 'wifi-driver-rtl8852du': 14585309, 'wifi-drivers-MTK': 14585310,
     'wifi-drivers-RTK': 14585311, 'tztv-adnc': 14585297, 'tztv-audio-amp': 14585298, 'tztv-ethernet-switch': 14585299, 'tztv-frc-tcon': 14585301,
     'tztv-hdmi-sw': 14585302, 'tztv-jackident': 14585303, 'tztv-micom': 14585304, 'tztv-tuner': 14596646, 'dlog-tv': 14585277,
     'smart-deadlock-module': 14585294, 'SZDrv_core': 14585295}
NOFIX = ['EngineeringMode-driver', 'SZDrv', 'exfat', 'feature-config-driver', 'lwipc-modules', 'performeter', 'pms_prd', 'tee-test (tee_test_suite)',
         'tztv-bootmode', 'tztv-eeprom', 'tztv-kfactory', 'tztv-proidiom', 'tztv-system', 'wifi-drivers-LIC'] + ['tztv-media-mtk/%s' % m for m in
         ('mdp_alsa_mtk mdp_cec_mtk mdp_codec_mtk mdp_core_mtk mdp_demod_mtk mdp_drm_mtk mdp_extin_mtk mdp_gpu_mtk mdp_hdcp_mtk ms_klog_mtk '
          'mdp_logo_mtk mdp_mem_mtk mdp_misc_mtk mdp_pq_mtk mdp_tsd_mtk').split()]
if subprocess.run(['p4', '-c', C4, 'login', '-s'], capture_output=True).returncode: sys.exit('STOP: p4 ticket expired: p4 -c %s login' % C4)
if p4('opened', '-c', 'default', ok=True).strip(): sys.exit('STOP: default changelist of %s has opened files' % C4)
md5 = lambda b: hashlib.md5(b).hexdigest()
out('W ' + W); res = []
for pkg in sorted(K):
    xd, xcl = X[pkg]; kcl = K[pkg]; d = '%s/%s' % (W, pkg); os.makedirs(d + '/new')
    desc = p4('describe', '-s', '-S', str(kcl)).decode('latin1')
    files = re.findall(r'^\.\.\. (//[^#\n]+)#(\d+) (\w+)', desc, re.M)
    reason = '\n'.join(l.strip() for l in desc.split('\n\n', 2)[1].splitlines() if l.strip())[:1500] if '\n\n' in desc else ''
    plan = []; conflicts = []
    for f, rev, act in files:
        if '/%s/' % pkg not in f: conflicts.append('%s: path does not contain /%s/' % (f, pkg)); continue
        r = f.split('/%s/' % pkg, 1)[1]; xf = '%s/%s' % (xd, r)
        ours = p4('print', '-q', '%s@=%d' % (f, kcl)); theirs = p4('print', '-q', '%s@%d' % (xf, xcl), ok=True)
        xexists = bool(p4('files', '%s@%d' % (xf, xcl), ok=True).strip()) and b'no such file' not in theirs
        if act == 'add':
            if not xexists: plan.append((r, 'add', ours)); continue
            if theirs == ours: continue
            conflicts.append('%s: added in KantSU2e shelve but exists (different) on X24UL' % r); continue
        if act != 'edit': conflicts.append('%s: action %s' % (r, act)); continue
        if not xexists: conflicts.append('%s: absent on X24UL' % r); continue
        base = p4('print', '-q', '%s#%s' % (f, rev))
        if md5(base) == md5(theirs): plan.append((r, 'copy', ours)); continue
        for n, b in (('o', ours), ('b', base), ('t', theirs)): open('%s/%s' % (d, n), 'wb').write(b)
        m = subprocess.run(['git', 'merge-file', '-p', d + '/o', d + '/b', d + '/t'], capture_output=True)
        if m.returncode: conflicts.append('%s: merge %d conflict(s)' % (r, m.returncode)); continue
        plan.append((r, 'merge', m.stdout))
    line = '%-22s KantSU2e %d (%d files) -> X24UL @%d: %s' % (pkg, kcl, len(files), xcl, ' '.join('%s:%d' % (k, sum(1 for p in plan if p[1] == k)) for k in ('copy', 'merge', 'add')))
    if conflicts: out('   SKIP ' + line + '\n        ' + '\n        '.join(conflicts)); res.append((pkg, 'conflict', None)); continue
    if not plan: out('   NONE ' + line + ' (X24UL already has the content)'); res.append((pkg, 'none', None)); continue
    open(d + '/view.tsv', 'w').write('%s_x24ul\t%s\n' % (pkg, xd))
    if subprocess.run(['python3', ROOT + '/bin/p4cl.py', 'view', C4, d + '/view.tsv'], capture_output=True).returncode: out('STOP: view %s' % pkg); sys.exit(1)
    if p4('opened', xd + '/...', ok=True).strip(): out('   SKIP %s: files already opened in %s' % (pkg, C4)); res.append((pkg, 'opened', None)); continue
    open(d + '/desc.txt', 'w').write('TEST-ONLY: X24UL %s @%d: clang (LLVM kernel) build fixes, port of KantSU2e shelve %d\n\n'
        'Same fixes as KantSU2e %d, applied to the X24UL source (%s). No warning is suppressed (no -Wno-*, no -Wno-error, no pragma).\n\n'
        'KantSU2e description:\n%s\n' % (pkg, xcl, kcl, kcl, ', '.join('%s %s' % (k, r) for r, k, _ in plan), reason))
    cl = subprocess.run(['python3', ROOT + '/bin/p4cl.py', 'new', C4, d + '/desc.txt'], capture_output=True, text=True).stdout.strip()
    if not cl.isdigit(): out('STOP: CL creation for %s' % pkg); sys.exit(1)
    for r, k, data in plan:
        xf = '%s/%s' % (xd, r); lp = re.search(rb'^\.\.\. path (.+)$', p4('-ztag', 'where', xf), re.M).group(1).decode()
        if k == 'add': os.makedirs(os.path.dirname(lp), exist_ok=True); open(lp, 'wb').write(data); p4('add', '-c', cl, xf)
        else: p4('sync', '-q', '%s@%d' % (xf, xcl), ok=True); p4('edit', '-c', cl, xf); os.chmod(lp, os.stat(lp).st_mode | 0o200); open(lp, 'wb').write(data)
    p4('shelve', '-c', cl); p4('revert', '-k', '-c', cl, '//...', ok=True)
    bad = [r for r, k, data in plan if md5(p4('print', '-q', '%s/%s@=%s' % (xd, r, cl))) != md5(data)]
    out('   OK   %s -> shelve %s%s' % (line, cl, ('  MISMATCH ' + ' '.join(bad)) if bad else ''))
    res.append((pkg, 'shelved' if not bad else 'mismatch', cl))
out('== summary'); [out('   %-22s %-9s %s %s' % (p, s, c or '-', '%s/...@%d' % X[p])) for p, s, c in res]
out('== no KantSU2e fix (local GBS in s104 decides): ' + ' '.join(NOFIX))
out('S103_DONE')
