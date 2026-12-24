#!/usr/bin/env python3
# s106: new TEST-ONLY X24UL kernel shelve = shelve 14599434 (26 files) + like-for-like fixes for the 5 clang -Wformat-truncation
# errors found by x14 (make -k, X24UL debug config): drivers/soc/mediatek/mtk-pm.c 201/220/256, drivers/cpufreq/mtktv-cpufreq.c 1495/1525.
# Fix (GCC-identical behaviour): each "return snprintf(buf, N, FMT, ARGS);" becomes
#   { char tmp[64]; int n = snprintf(tmp, sizeof(tmp), FMT, ARGS); strscpy(buf, tmp, N); return n; }
# buf receives exactly the same bytes (first N-1 chars + NUL) and the same return value as before, so the sysfs output is unchanged;
# only the compile-time-proven truncation of a too-small destination is gone. (The direct fix, sysfs_emit(), is a separate proposal.)
# Every target line must match the pattern, else STOP. Prints the diff. Nothing is submitted. Output stays on the server.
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
for r, lines in FIX.items():
    src = p4('print', '-q', '%s/%s@%d' % (VX, r, XB)).decode('latin1'); L = src.split('\n')
    for n in lines:
        m = PAT.match(L[n - 1])
        if not m: sys.exit('STOP: %s:%d does not match the pattern: %s' % (r, n, L[n - 1].strip()))
        ind, size, fmt, args = m.groups()
        L[n - 1] = ('%s{ /* GCC-identical output: same bytes and return value as snprintf(buf, %s, ...); avoids the provable truncation */\n'
                    '%s\tchar tmp[64];\n%s\tint n = snprintf(tmp, sizeof(tmp), %s, %s);\n%s\tstrscpy(buf, tmp, %s);\n%s\treturn n;\n%s}') % (
                    ind, size, ind, ind, fmt, args, ind, size, ind, ind)
    new = '\n'.join(L)
    print('== %s (%d fixes) diff:' % (r, len(lines)))
    for l in list(difflib.unified_diff(src.split('\n'), new.split('\n'), lineterm='', n=0))[2:]: print('   ' + l)
    plan.append((r, 'edit', new.encode('latin1')))
desc = ('TEST-ONLY: X24UL vdlinux @%d: LLVM kernel (clang 22.1.8, LLD, MLGO), recommended set + MTK clang build fixes\n\n'
        'Content of shelve %d (26 files: port of the KantSU2e LLVM-kernel shelves, module unwind tables discarded, X24UL defconfigs +CONFIG_MLGO=y)\n'
        'plus 2 MediaTek files that only X24UL builds, fixed for clang -Werror,-Wformat-truncation (5 sysfs show functions):\n'
        '- drivers/soc/mediatek/mtk-pm.c: boot_reason, wakeup_reason/id, wakeup source show\n- drivers/cpufreq/mtktv-cpufreq.c: 2 show functions\n'
        'snprintf(buf, N, ...) with N smaller than the formatted text: clang proves the truncation. The fix formats into a 64-byte local\n'
        'buffer and copies N-1 bytes + NUL with strscpy(), returning the same length as before: the sysfs bytes are identical to the GCC build.\n'
        'Note for review (real bug, also in the GCC build): these nodes return a NUL byte instead of the trailing newline and a length that\n'
        'counts it; the direct fix is sysfs_emit(buf, FMT, ...), proposed separately. No warning is suppressed.\n') % (XB, OLD)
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
print('S106 shelve %s: %d files (26 + 2), content %s' % (cl, n, 'OK' if not bad else 'MISMATCH ' + ' '.join(bad)))
if bad or n != 28: sys.exit(1)
open('/tmp/s106_cl', 'w').write(cl)
