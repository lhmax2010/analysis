#!/usr/bin/env python3
# x22 (read-only): the last core-tv contexts (function-pointer types, ISRs, includes, whitespace) before the fix script.
import os, re, sys, glob, socket
if socket.gethostname() != 'risc-v-Alienware-Aurora-R16': sys.exit('STOP: not the LLVM Native Server')
ROOT = '/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel'; W = sorted(glob.glob(ROOT + '/gbs/s108c-*'))[-1]
M = W + '/src/mdp_core_mtk/X24UL/utopia3k/mxlib'
FL = [os.path.join(a, f) for a, _, fs in os.walk(M) for f in fs if f.endswith(('.c', '.h'))]
LC = {}
def L(p):
    if p not in LC: LC[p] = open(p, encoding='latin-1').read().split('\n')
    return LC[p]
def show(rel, a, b, raw=False):
    p = os.path.join(M, rel); ls = L(p); print('-- %s %d-%d' % (rel, a, b))
    for i in range(max(1, a), min(len(ls), b) + 1):
        t = ls[i - 1].rstrip(); t = t.replace('\t', '^I') if raw else t.replace('\t', '    '); print('  %6d| %s' % (i, t[:200]))
def grep(rx, n=8, exts=('.c', '.h'), only=None):
    out = 0; r = re.compile(rx)
    for p in FL:
        if not p.endswith(exts) or (only and only not in p): continue
        for i, l in enumerate(L(p), 1):
            if r.search(l): print('   %s:%d: %s' % (p[len(M) + 1:], i, l.strip()[:190])); out += 1
            if out >= n: return
def body(rel, name, n=40):
    p = os.path.join(M, rel); ls = L(p)
    for i, l in enumerate(ls, 1):
        if re.match(r'^\s*(static\s+)?[\w\s\*]+\b%s\s*\(' % name, l) and not l.rstrip().endswith(';'): show(rel, i, i + n); return
    print('   no definition of %s in %s' % (name, rel))
print('== A AVD'); show('include/MsTypes.h', 608, 618); body('drv/avd/AVD.c', 'AVDOpen', 45); body('drv/avd/AVD.c', 'AVDIoctl', 12); grep(r'\bAVD(Open|Ioctl|Close)\s*\(', 12)
print('== B ISRs'); grep(r'OSAL_TSP_IsrType', 6); grep(r'\b(_MDrv_PCMCIA_Isr|Hal_DMS_SubMVOP_ISR)\b', 10); grep(r'OSAL_TSP_IntAttach\s*\(', 6)
print('== C apiXC_EX'); show('api/xc/apiXC_EX.c', 4755, 4790); show('api/xc/apiXC_EX.c', 5530, 5572); grep(r'typedef .*\b(SC_EX_InterruptCb|SC_InterruptCb)\b', 4)
grep(r'^\s*typedef\s+enum.*\b(XC_EX_INPUT_SOURCE_TYPE|INPUT_SOURCE_TYPE_t)\b|}\s*(XC_EX_INPUT_SOURCE_TYPE|INPUT_SOURCE_TYPE_t|SC_EX_INT_SRC|SC_INT_SRC)\s*;', 6)
grep(r'\binput_source_to_input_port\b', 12); grep(r'\bpIntCb\b', 12, only='api/xc')
print('== D VBI'); grep(r'fpVBIGetInfo', 8); grep(r'\bIOCTL_VBI_GETINFO\b', 6)
print('== E SEM / private header include'); grep(r'utopia_driver_id_private\.h', 6); grep(r'\bSEM_Open_DUMMY\b', 4); show('utopia_core/utopia_driver_id.h', 100, 112)
print('== F halVBI RIU_WRITE_* / VBI_WRITE_* uses'); grep(r'\b(RIU_WRITE_BYTE|RIU_WRITE_2BYTE|VBI_WRITE_BYTE|VBI_WRITE_WORD|W1BYTE)\s*\(', 30, only='vbi/halVBI.c')
print('== G whitespace'); show('drv/xc/mdrv_sc_display.c', 17828, 17853, True); show('drv/xc/mdrv_sc_display.c', 20076, 20089, True); show('drv/xc/mdrv_sc_display.c', 21738, 21751, True)
print('== H misc'); show('hal/MT5873/xc/mhal_frc.c', 1700, 1725); grep(r'_GOP_RegisterAllCBFunc\s*\(', 4); grep(r'^\s*(int|unsigned|MS_U\d+|u\d+)\s+.*\bdiv\b.*;', 4, only='mtk_dp_hal.c')
grep(r'\bPATTERN_(ENTER|EXIT)\(\)\s*;', 4, only='hal_hwreg_pq_display_pattern.c'); grep(r'^\s*(if|else)\b.*PATTERN_(ENTER|EXIT)', 4)
grep(r'\bfread\s*\(', 6, only='iniparser'); grep(r'include\s+"iniparser_internal\.h"', 6)
B = W + '/src/mdp_core_mtk/X24UL/utopia3k/projects/build/Makefile'; print('   build Makefile:2242 = ' + open(B, encoding='latin-1').read().split('\n')[2241][:600])
print('X22_DONE')
