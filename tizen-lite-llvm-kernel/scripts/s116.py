#!/usr/bin/env python3
# s116: TEST-ONLY shelve of the -Os LLVM kernel (s114 tree: shelve 14600285 files + -Os defconfigs), only after s114 KOS_OK and s115
# MODS_OK; prints the GCC-server command that writes X24UL_Os_LLVMKOs_bbs1223_QB.txt (Os-LLVMK with the kernel shelve replaced).
import os, sys, glob, socket, subprocess, hashlib
if socket.gethostname() != 'risc-v-Alienware-Aurora-R16': sys.exit('STOP: not the LLVM Native Server')
ROOT = '/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel'; C4 = 'DEV-Toolchain-Tizen_Lite'; SH = 14600285; XB = 14571061
VX = '//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSARCH/Sysarch/bsp/vdlinux'
K = sorted(glob.glob(ROOT + '/gbs/s114-*'))[-1]; M = sorted(glob.glob(ROOT + '/gbs/s115-*'))[-1]
if not os.path.exists(K + '/KOS_OK'): sys.exit('STOP: no KOS_OK in ' + K)
if not os.path.exists(M + '/MODS_OK') or os.path.getmtime(M) < os.path.getmtime(K): sys.exit('STOP: no MODS_OK from an s115 run after ' + K)
T = K + '/src/vdlinux'
if os.path.exists(K + '/SHELVED'): sys.exit('SKIP: already shelved in CL ' + open(K + '/SHELVED').read().strip())
def p4(*a, ok=False):
    r = subprocess.run(['p4', '-c', C4] + list(a), capture_output=True)
    if r.returncode and not ok: sys.exit('STOP: p4 %s: %s' % (' '.join(a)[:150], r.stderr.decode('latin1')[:300]))
    return r.stdout
if subprocess.run(['git', '-C', T, 'log', '-1', '--format=%s'], capture_output=True, text=True).stdout.strip() != '-Os defconfigs': sys.exit('STOP: tree HEAD')
z = p4('-ztag', 'describe', '-S', '-s', str(SH)).decode('latin1').split('\n'); rec = {}
for x in z:
    for key in ('depotFile', 'action'):
        if x.startswith('... ' + key):
            k, v = x[4:].split(' ', 1); rec.setdefault(int(k[len(key):]), {})[key] = v.strip()
fs = [rec[i] for i in sorted(rec)]
if any(not f['depotFile'].startswith(VX + '/') for f in fs) or any(f['action'] not in ('edit', 'add') for f in fs): sys.exit('STOP: unexpected file/action in %d' % SH)
if p4('opened', VX + '/...', ok=True).strip(): sys.exit('STOP: files under vdlinux already opened')
open('/tmp/s116_view.tsv', 'w').write('vdlinux_x24ul\t%s\n' % VX)
if subprocess.run(['python3', ROOT + '/bin/p4cl.py', 'view', C4, '/tmp/s116_view.tsv'], capture_output=True).returncode: sys.exit('STOP: client view')
open('/tmp/s116_desc.txt', 'w').write('TEST-ONLY: X24UL vdlinux @%d: LLVM kernel -Os\n\nTEST-ONLY s114/s115/s116 (12-25): content of shelve %d (our recommended X24UL LLVM '
 'kernel: KantSU2e LLVM-kernel recommended set, module unwind tables discarded, MLGO, MTK sysfs fixes) plus CONFIG_CC_OPTIMIZE_FOR_SIZE=y in the '
 'X24UL defconfigs (debug/perf/release). Nothing else changed. Kernel built locally (s114) and all 48 X24UL module packages built against it (s115).\n' % (XB, SH))
c = subprocess.run(['python3', ROOT + '/bin/p4cl.py', 'new', C4, '/tmp/s116_desc.txt'], capture_output=True, text=True).stdout.strip()
if not c.isdigit(): sys.exit('STOP: CL creation')
for f in fs:
    dp = f['depotFile']; rel = dp[len(VX) + 1:]; src = os.path.join(T, rel)
    lp = subprocess.run(['p4', '-c', C4, '-ztag', 'where', dp], capture_output=True, text=True).stdout
    lp = [x[len('... path '):] for x in lp.split('\n') if x.startswith('... path ')][0]
    if f['action'] == 'edit':
        p4('sync', '-q', '%s@%d' % (dp, XB), ok=True); p4('edit', '-c', c, dp); os.chmod(lp, os.stat(lp).st_mode | 0o200)
        open(lp, 'wb').write(open(src, 'rb').read())
    else:
        os.makedirs(os.path.dirname(lp), exist_ok=True); open(lp, 'wb').write(open(src, 'rb').read()); p4('add', '-c', c, dp)
p4('shelve', '-c', c); p4('revert', '-k', '-c', c, '//...', ok=True)
bad = [f['depotFile'] for f in fs if hashlib.md5(p4('print', '-q', '%s@=%s' % (f['depotFile'], c))).hexdigest() != hashlib.md5(open(os.path.join(T, f['depotFile'][len(VX) + 1:]), 'rb').read()).hexdigest()]
print('   shelve %s: %d files %s' % (c, len(fs), 'OK' if not bad else 'MISMATCH ' + ' '.join(bad[:5])))
if bad: sys.exit(1)
open(K + '/SHELVED', 'w').write(c + '\n')
Q = '/home1/chengkai/vd_tree/qb_manifest'
print('== GCC server command (writes X24UL_Os_LLVMKOs_bbs1223_QB.txt; then submit it)')
print('''[ "$(hostname)" = riscv-Alienware-Aurora-R16 ] || { echo "STOP: not the GCC server"; false; } && cd %s && S=X24UL_Os_LLVMK_bbs1223_QB.txt && N=X24UL_Os_LLVMKOs_bbs1223_QB.txt && [ ! -e $N ] && [ "$(grep -c 'vdlinux/...@%d$' $S)" = 1 ] && sed 's/vdlinux\\/\\.\\.\\.@%d$/vdlinux\\/...@%s/; s/kernel shelve %d/kernel shelve %s (-Os = %d + CONFIG_CC_OPTIMIZE_FOR_SIZE)/' $S > $N && echo "depot lines changed: $(diff <(grep '/\\.\\.\\.@' $S) <(grep '/\\.\\.\\.@' $N) | grep -c '^[<>]') (expect 2)" && diff <(grep '/\\.\\.\\.@' $S) <(grep '/\\.\\.\\.@' $N) | grep '^[<>]' && echo "$N: depot $(grep -c '/\\.\\.\\.@' $N)  md5(depot) $(grep '/\\.\\.\\.@' $N | md5sum | cut -c1-32)  md5(file) $(md5sum < $N | cut -c1-32)"''' % (Q, SH, SH, c, SH, c, SH))
print('S116_DONE')
