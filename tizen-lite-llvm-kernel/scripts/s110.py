#!/usr/bin/env python3
# s110 (P4 shelve update only, no sudo, no build): vd_memps for X24UL on bbs 1223.5 (LLVM 22 only).
# The bundled packaging/bpftool needs libLLVM.so.19.1, which neither the X24UL tree nor bbs 1223.5 provides -> Error 127 at
# "bpftool gen skeleton". Change in our shelve 14600291 (same CL, CMakeLists.txt only): before building irq_storm, run
# "bpftool version" (with the same LD_LIBRARY_PATH the skeleton step uses); if it cannot run, skip irq_storm exactly like the
# existing "bpftool not found" / "libbpf not found" paths of this CMakeLists (no irq_storm binaries, no bpftool.service).
# Where bpftool runs (neon base / KantSU2e tree with its libs) nothing changes. Nothing is submitted.
import os, re, sys, socket, subprocess, hashlib
if socket.gethostname() != 'risc-v-Alienware-Aurora-R16': sys.exit('STOP: not the LLVM Native Server')
C4 = 'DEV-Toolchain-Tizen_Lite'; ROOT = '/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel'
DD = '//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/VDLINUX/CSP/vd_memps'; F = DD + '/bpftools/irq_storm/CMakeLists.txt'
SH, BASE = '14600291', 14488042
def p4(*a, ok=False, inp=None):
    r = subprocess.run(['p4', '-c', C4] + list(a), capture_output=True, input=inp)
    if r.returncode and not ok: sys.exit('STOP: p4 %s: %s' % (' '.join(a)[:150], r.stderr.decode('latin1')[:300]))
    return r.stdout
if subprocess.run(['p4', '-c', C4, 'login', '-s'], capture_output=True).returncode: sys.exit('STOP: p4 ticket expired: p4 -c %s login' % C4)
files = re.findall(r'^\.\.\. (//[^#\n]+)#', p4('describe', '-s', '-S', SH).decode('latin1'), re.M)
if files != [F]: sys.exit('STOP: shelve %s holds %s' % (SH, files))
if p4('opened', DD + '/...', ok=True).strip(): sys.exit('STOP: files under vd_memps already opened in %s' % C4)
cur = p4('print', '-q', '%s@=%s' % (F, SH)).decode(); L = cur.split('\n')
if 'BPFTOOL_RC' in cur: sys.exit('STOP: shelve %s already has the run check' % SH)
i = [k for k, l in enumerate(L) if 'execute_process(COMMAND chmod +x ${BPFTOOL_BIN})' in l]
if len(i) != 1 or L[i[0] + 1].strip() != 'endif()': sys.exit('STOP: anchor (chmod +x ... / endif()) not found exactly once')
ins = ['',
 '# The bundled bpftool is a prebuilt 32-bit ARM binary linked against libLLVM.so.19.1. A build root without that library',
 '# (e.g. tizen-10.1-base 1223.5, LLVM 22 only) cannot start it ("bpftool gen skeleton" -> Error 127). Check that it runs',
 '# (same LD_LIBRARY_PATH as the skeleton step below) and otherwise skip irq_storm like the "bpftool/libbpf not found" cases.',
 '# Permanent fix for the owner: a bpftool that does not need libLLVM ("gen skeleton" does not use LLVM).',
 'execute_process(COMMAND ${CMAKE_COMMAND} -E env LD_LIBRARY_PATH=${CMAKE_SOURCE_DIR}/bpftrace_v26/32_bit/lib ${BPFTOOL_BIN} version',
 '                RESULT_VARIABLE BPFTOOL_RC OUTPUT_QUIET ERROR_QUIET)',
 'if(NOT BPFTOOL_RC EQUAL 0)',
 '    message(STATUS "bpftool ${BPFTOOL_BIN} cannot run here (rc ${BPFTOOL_RC}, needs libLLVM.so.19.1) - skipping irq_storm build")',
 '    return()',
 'endif()']
new = '\n'.join(L[:i[0] + 2] + ins + L[i[0] + 2:])
open('/tmp/s110_view.tsv', 'w').write('vd_memps_x24ul\t%s\n' % DD)
if subprocess.run(['python3', ROOT + '/bin/p4cl.py', 'view', C4, '/tmp/s110_view.tsv'], capture_output=True).returncode: sys.exit('STOP: client view')
lp = re.search(rb'^\.\.\. path (.+)$', p4('-ztag', 'where', F), re.M)
if not lp: sys.exit('STOP: %s is not in the client view of %s' % (F, C4))
lp = lp.group(1).decode()
p4('sync', '-q', '%s@%d' % (F, BASE), ok=True); p4('edit', '-c', SH, F)
os.chmod(lp, os.stat(lp).st_mode | 0o200); open(lp, 'w').write(new)
p4('shelve', '-r', '-c', SH); p4('revert', '-k', '-c', SH, '//...', ok=True)
spec = p4('change', '-o', SH).decode('latin1')
note = '\tUPDATE 12-24 (X24UL on tizen-10.1-base 1223.5): bundled bpftool needs libLLVM.so.19.1 which X24UL vd_memps does not ship;\n' \
       '\tCMakeLists now checks that bpftool runs and otherwise skips irq_storm (like the existing bpftool/libbpf-not-found paths).\n' \
       '\tEffect on bbs 1223.5: no /usr/bin/irq_storm, no irq_storm.bpf.o, no bpftool.service. Owner fix: bpftool without libLLVM.\n'
spec = re.sub(r'(\nDescription:\n(?:\t.*\n)*)', lambda m: m.group(1) + '\t\n' + note, spec, count=1)
r = subprocess.run(['p4', '-c', C4, 'change', '-i'], input=spec.encode('latin1'), capture_output=True)
got = p4('print', '-q', '%s@=%s' % (F, SH))
print('shelve %s %s: %s; md5 %s; description %s' % (SH, F.split('/')[-1], 'OK' if got.decode() == new else 'MISMATCH',
      hashlib.md5(got).hexdigest(), 'updated' if not r.returncode else 'NOT updated (%s)' % r.stderr.decode()[:100]))
d = subprocess.run(['p4', '-c', C4, 'describe', '-du', '-S', SH], capture_output=True, text=True).stdout
print('\n'.join(l for l in d.split('\n')[d.split('\n').index('Differences ...') if 'Differences ...' in d.split('\n') else 0:][:60]))
print('S110_DONE')
