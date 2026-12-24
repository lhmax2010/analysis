#!/usr/bin/env python3
# x21 (read-only): source context for every core-tv (utopia) site s108c reported, plus the macro / typedef definitions behind them.
import os, re, sys, glob, socket
if socket.gethostname() != 'risc-v-Alienware-Aurora-R16': sys.exit('STOP: not the LLVM Native Server')
ROOT = '/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel'; W = sorted(glob.glob(ROOT + '/gbs/s108c-*'))[-1]
M = W + '/src/mdp_core_mtk/X24UL/utopia3k/mxlib'; print('M', M)
FL = [os.path.join(a, f) for a, _, fs in os.walk(M) for f in fs if f.endswith(('.c', '.h'))]
LC = {}
def L(p):
    if p not in LC: LC[p] = open(p, encoding='latin-1').read().split('\n')
    return LC[p]
def show(rel, a, b, mark=()):
    p = os.path.join(M, rel)
    if not os.path.exists(p): print('   MISSING ' + rel); return
    ls = L(p); print('-- %s %d-%d' % (rel, a, b))
    for i in range(max(1, a), min(len(ls), b) + 1): print('  %s%6d| %s' % ('>' if i in mark else ' ', i, ls[i - 1].rstrip().replace('\t', '    ')[:180]))
def grep(rx, n=8, exts=('.c', '.h'), defs_only=False):
    out = 0; r = re.compile(rx)
    for p in FL:
        if not p.endswith(exts): continue
        for i, l in enumerate(L(p), 1):
            if r.search(l):
                print('   %s:%d: %s' % (p[len(M) + 1:], i, l.strip()[:170])); out += 1
                if out >= n: return
def defn(name, n=3): grep(r'^\s*#\s*define\s+%s\b|^\s*typedef\b.*\b%s\b|\b%s\s*\)\s*\(' % (name, name, name), n)
print('== 1 SEMOpen'); show('utopia_core/utopia_driver_id_private.h', 80, 125, (106,)); show('utopia_core/utopia_driver_id.h', 15, 40, (29,))
grep(r'\bSEMOpen\b', 12); grep(r'SEM_Open_DUMMY|_Open_DUMMY\b', 6)
print('== 2 macros behind -Wcompound-token-split-by-macro'); show('api/dmx/apiDMX.c', 580, 600, (588, 589, 591, 592, 597))
show('drv/xc/pqu_pattern.c', 38, 60, (56, 57)); grep(r'\bPATTERN_(ENTER|EXIT)\(\)', 3)
show('hal/MT5873/vbi/halVBI.c', 120, 160, (133, 134, 143, 148, 153)); defn('VBI_WRITE_BYTE'); defn('VBI_WRITE_WORD'); defn('RIU_to_CODA')
print('== 3 cast-function-type-strict'); show('drv/avd/AVD.c', 292, 301, (299,)); defn('FUtopiaOpen'); defn('FUtopiaClose'); defn('FUtopiaIOctl')
grep(r'^\s*(MS_U32|static\s+MS_U32)\s+AVD(Open|Close|Ioctl)\s*\(', 6); grep(r'UtopiaModuleSetupFunctionPtr\s*\(', 6, exts=('.h',))
grep(r'UtopiaModuleSetupFunctionPtr\(pUtopiaModule', 3)
defn('InterruptCb'); grep(r'MsOS_AttachInterrupt\s*\(', 3, exts=('.h',))
grep(r'^\s*(static\s+)?\w+\s+(_MDrv_PCMCIA_Isr|Hal_DMS_SubMVOP_ISR)\s*\(', 4)
show('drv/pcmcia/drvPCMCIA.c', 898, 902, (901,)); show('drv/tsp3/osalTSP_linux_kernel.c', 138, 150, (148,))
show('api/xc/apiXC_EX.c', 4790, 4800, (4798,)); show('api/xc/apiXC_EX.c', 5508, 5520, (5518,)); defn('pExFunc'); defn('SC_InterruptCb')
grep(r'\binput_source_to_input_port\b.*;', 4, exts=('.h',)); grep(r'\bpIntCb\b.*;', 4, exts=('.h',))
show('drv/vbi/mdrvVBI.c', 150, 157, (155,)); defn('IOCTL_VBI_GETINFO'); grep(r'\bMDrv_VBI_GetInfo\s*\(', 4)
show('hal/MT5873/dms/halDMS.c', 7974, 7980, (7978,))
print('== 4 self-assign / uninit / unused-but-set / tautological / vla / misc')
show('drv/pq/drvPQ.c', 5228, 5238, (5235,)); show('hal/MT5873/ace/mhal_demura.c', 1414, 1424, (1420,))
show('drv/xc/mdrv_sc_display.c', 5168, 5186, (5179, 5180, 5181, 5182, 5183)); show('hal/MT5873/xc/mhal_sc.c', 17880, 17892, (17888,))
show('drv/xc/mdrv_sc_display.c', 17842, 17856, (17851,)); show('drv/xc/mdrv_sc_display.c', 20080, 20092, (20088,)); show('drv/xc/mdrv_sc_display.c', 21742, 21754, (21750,))
show('drv/xc/mdrv_sc_display.c', 20225, 20238, (20236,)); grep(r'\breg_num\b', 10)
show('drv/xc/mvideo.c', 30010, 30062, (30054,)); show('hal/MT5873/pnl/mtk_dp_hal.c', 3195, 3230, (3217,))
show('hal/MT5873/xc/mhal_frc.c', 1667, 1700, (1667,)); show('hal/MT5873/xc/mhal_sc.c', 3538, 3556, (3544, 3546))
show('hal/MT5873/xc/mhal_sc.c', 13524, 13536, (13530,)); grep(r'\bMApi_XC_(SetDSInfo|SetSWDRInputData|SetFrameInfo|ACE_GetACEInfo)\s*\(', 10, exts=('.h',))
show('hal/MT5873/dms/halDMS.c', 1969, 1977, (1973,)); show('hal/MT5873/dms/halDMS.c', 16287, 16293, (16291,))
show('drv/dms/iniparser/src/internal/iniparser_internal.h', 125, 150, (146,)); grep(r'\bfread\s*\(', 8)
show('api/pnl/apiPNL.c', 2730, 2746, (2744,)); show('api/pnl/apiPNL.c', 5650, 5672, (5669,)); show('drv/pnl/mtk_dp_drv.c', 7895, 7915, (7913,))
for f, l in (('utopia_core/linux_kernel/utopia.c', 624), ('api/gop/apiGOP.c', 5498), ('api/gop/apiGOP.c', 7018), ('drv/mvop/drvMVOP.c', 11651), ('drv/mvop/drvMVOP.c', 11729), ('drv/mvop/drvMVOP.c', 11922)):
    fn = re.search(r'(\w+)\s*\(\s*\)', L(os.path.join(M, f))[l - 1]).group(1); print('-- %s:%d %s()' % (f, l, fn)); grep(r'\b%s\s*\(\s*(void)?\s*\)\s*;' % fn, 3, exts=('.h',))
print('== 5 parentheses-equality lines'); grep(r'if\s*\(\s*\(\s*(pattern_info|d|pu32FrameRate|RES_DMS\.bRefreshWin|RES_DMS\.stFrameBufferInfo\[u32CurReadPointer\]\.bValid)\s*==\s*\w+\s*\)\s*\)', 10)
print('== 6 utopia kdrv warning flags'); B = W + '/src/mdp_core_mtk/X24UL/utopia3k/projects/build'
for p in glob.glob(B + '/Makefile') + glob.glob(B + '/Kbuild') + glob.glob(M + '/*.mk'):
    for i, l in enumerate(open(p, encoding='latin-1'), 1):
        if re.search(r'(EXTRA_CFLAGS|ccflags-y|KBUILD_CFLAGS)\s*[:+]?=.*-W|-w\b', l): print('   %s:%d: %s' % (p[len(W) + 1:], i, l.strip()[:170]))
print('X21_DONE')
