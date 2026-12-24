#!/usr/bin/env python3
# s106b: new TEST-ONLY X24UL kernel shelve = shelve 14599434 (26 files) + OPTIMAL fixes for the 5 clang -Wformat-truncation errors
# found by x14 (make -k, X24UL debug config) in drivers/soc/mediatek/mtk-pm.c and drivers/cpufreq/mtktv-cpufreq.c (sysfs show functions).
# Fix (user decision 12-24: optimal fixes for X24UL): every "return snprintf(buf, N, FMT, ARGS);" inside a *_show() function of these two
# files becomes "return sysfs_emit(buf, FMT, ARGS);" (the kernel's API for sysfs show: PAGE_SIZE-bounded, returns the bytes written).
# Before, N was smaller than the text: the node returned the value + a NUL byte instead of the newline (and lengths counted it);
# now it returns the intended text with its newline. The 5 error lines must be among the converted ones, else STOP.
# Prints the diff. Nothing is submitted. Output stays on the server.
import os, re, sys, socket, subprocess, hashlib, difflib
if socket.gethostname() != 'risc-v-Alienware-Aurora-R16': sys.exit('STOP: not the LLVM Native Server')
ROOT = '/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel'; C4 = 'DEV-Toolchain-Tizen_Lite'; OLD = 14599434; XB = 14571061
VX = '//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSARCH/Sysarch/bsp/vdlinux'
FIX = {'linux-6.12/drivers/soc/mediatek/mtk-pm.c': [201, 220, 256], 'linux-6.12/drivers/cpufreq/mtktv-cpufreq.c': [1495, 1525]}
def p4(*a, ok=False):
    r = subprocess.run(['p4', '-c', C4] + list(a), capture_output=True)
    if r.returncode and not ok: sys.exit('STOP: p4 %s: %s' % (' '.join(a)[:200], r.stderr.decode('latin1')[:300]))
    return r.stdout
md5 = lambda b: hashlib.md5(b).hexdigest()
if subprocess.run(['p4', '-c', C4, 'login', '-s'], capture_output=True).returncode: sys.exit('STOP: p4 ticket expired')
if p4('opened', '-c', 'default', ok=True).strip() or p4('opened', VX + '/...', ok=True).strip(): sys.exit('STOP: opened files in %s' % C4)
old = re.findall(r'^\.\.\. (//[^#\n]+)#\d+ (\w+)', p4('describe', '-s', '-S', str(OLD)).decode('latin1'), re.M)
if len(old) != 26: sys.exit('STOP: %d files in %d (want 26)' % (len(old), OLD))
plan = [(f[len(VX) + 1:], a, p4('print', '-q', '%s@=%d' % (f, OLD))) for f, a in old]
if any(r in FIX for r, a, d in plan): sys.exit('STOP: a FIX file is already in %d' % OLD)
PAT = re.compile(r'^(\s*)return snprintf\(buf, (.+), ("(?:[^"\\]|\\.)*"), (.+)\);\s*$')
FN = re.compile(r'^[A-Za-z].*\b(\w+)\s*\([^;]*$')
for r, lines in FIX.items():
    src = p4('print', '-q', '%s/%s@%d' % (VX, r, XB)).decode('latin1'); L = src.split('\n'); done = []
    for i, l in enumerate(L):
        m = PAT.match(l)
        if not m: continue
        fn = next((FN.match(L[j]).group(1) for j in range(i - 1, max(-1, i - 60), -1) if FN.match(L[j])), '?')
        if not fn.endswith('_show'): print('   keep %s:%d (in %s, not a sysfs show)' % (r, i + 1, fn)); continue
        ind, size, fmt, args = m.groups(); L[i] = '%sreturn sysfs_emit(buf, %s, %s);' % (ind, fmt, args); done.append(i + 1)
    miss = [n for n in lines if n not in done]
    if miss: sys.exit('STOP: %s error lines %s not converted' % (r, miss))
    new = '\n'.join(L)
    print('== %s: %d show functions converted to sysfs_emit (error lines %s) diff:' % (r, len(done), lines))
    for l in list(difflib.unified_diff(src.split('\n'), new.split('\n'), lineterm='', n=0))[2:]: print('   ' + l)
    plan.append((r, 'edit', new.encode('latin1')))
desc = ('TEST-ONLY: X24UL vdlinux @%d: LLVM kernel (clang 22.1.8, LLD, MLGO), recommended set + MTK sysfs fixes\n\n'
        'Content of shelve %d (26 files: port of the KantSU2e LLVM-kernel recommended shelves, module unwind tables discarded, X24UL defconfigs\n'
        '+CONFIG_MLGO=y) plus 2 MediaTek files that only X24UL builds:\n'
        '- drivers/soc/mediatek/mtk-pm.c, drivers/cpufreq/mtktv-cpufreq.c: sysfs show functions used snprintf(buf, N, ...) with N smaller than\n'
        '  the formatted text (clang -Werror,-Wformat-truncation proves it). Real bug, also in the GCC build: the node returned the value\n'
        '  followed by a NUL byte instead of the newline, and the returned length counted that byte. Fixed with sysfs_emit(buf, FMT, ...),\n'
        '  the kernel API for sysfs show (PAGE_SIZE-bounded, returns the bytes written): the nodes now return the intended text and newline.\n'
        '  Readers that compare the raw bytes (value + NUL) would see a newline instead: check the users of these nodes.\n'
        'No warning is suppressed (no -Wno-*, no -Wno-error, no pragma).\n') % (XB, OLD)
open('/tmp/s106_desc.txt', 'w').write(desc)
cl = subprocess.run(['python3', ROOT + '/bin/p4cl.py', 'new', C4, '/tmp/s106_desc.txt'], capture_output=True, text=True).stdout.strip()
if not cl.isdigit(): sys.exit('STOP: CL creation')
for r, a, data in plan:
    xf = '%s/%s' % (VX, r); lp = re.search(rb'^\.\.\. path (.+)$', p4('-ztag', 'where', xf), re.M).group(1).decode()
    if a == 'add': os.makedirs(os.path.dirname(lp), exist_ok=True); open(lp, 'wb').write(data); p4('add', '-c', cl, xf); continue
    p4('sync', '-q', '%s@%d' % (xf, XB), ok=True); p4('edit', '-c', cl, xf); os.chmod(lp, os.stat(lp).st_mode | 0o200); open(lp, 'wb').write(data)
p4('shelve', '-c', cl); p4('revert', '-k', '-c', cl, '//...', ok=True)
bad = [r for r, a, data in plan if md5(p4('print', '-q', '%s/%s@=%s' % (VX, r, cl))) != md5(data)]
n = len(re.findall(r'^\.\.\. //', p4('describe', '-s', '-S', cl).decode('latin1'), re.M))
print('S106B shelve %s: %d files (26 + 2), content %s' % (cl, n, 'OK' if not bad else 'MISMATCH ' + ' '.join(bad)))
if bad or n != 28: sys.exit(1)
open('/tmp/s106b_cl', 'w').write(cl)
