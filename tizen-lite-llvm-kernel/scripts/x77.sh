[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - "$(ls -1dt /home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/gbs/s134b-* | head -1)" "$(ls -1dt /tmp/x74.* | head -1)" "$(command -v llvm-objdump)" <<'PY'
# x77 (read-only, ~3 min): last 3 open items from s134c.
#  A _MsOS_Event_Open is address-taken (.proc_open/.open) -> it cannot simply be inlined: where did it go in clang (struct dropped? #if?)
#  B MHal_GOP_SetCSCInfo: _stHalCSCTbl/_bHalCSCSelect ARE read (l.2036-2050, 2198-2209, 2232-) -> are those readers present in clang?
#  C Util_LoadSboxVpHfrMode (hdmi_switch_api, no source here): which variable is .LANCHOR0+0x104, does anything read it, does clang keep it
import glob, os, re, struct, subprocess, sys
W, X74, OD = sys.argv[1:4]; T = W + '/src/mdp_core_mtk'; KO = 'lib/modules/linux/kernel/soc/perf/utpa2k.ko'; GK, CK = W + '/mods_perf/' + KO, W + '/x/' + KO
def syms(p):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    shs = S[si][4]; sn = lambda i: d[shs + S[i][0]:d.index(b'\0', shs + S[i][0])].decode() if 0 < i < n else str(i)
    st = [i for i, s in enumerate(S) if s[1] == 2][0]; strt = S[S[st][6]][4]; out = []
    for k in range(S[st][5] // 16):
        a, v, z, info, o, sh = struct.unpack_from('<IIIBBH', d, S[st][4] + k * 16); nm = d[strt + a:d.index(b'\0', strt + a)].decode('latin1')
        if nm and sh: out.append((nm, 'LGW'[info >> 4] if info >> 4 < 3 else '?', ['NOTYPE', 'OBJ', 'FUNC', 'SEC'][info & 15] if info & 15 < 4 else '?', sn(sh), v, z))
    return out
def ifstack(L, ln):
    st = []
    for i in range(0, ln - 1):
        t = L[i].strip()
        if re.match(r'#\s*if', t): st.append('%d: %s' % (i + 1, t[:120]))
        elif re.match(r'#\s*endif', t) and st: st.pop()
        elif re.match(r'#\s*(else|elif)', t) and st: st[-1] += '  [now in %d: %s]' % (i + 1, t[:60])
    return st
def encl(L, ln):
    for i in range(ln - 1, -1, -1):
        m = re.match(r'^[A-Za-z_][\w \*]*?\b(\w+)\s*\(', L[i])
        if m and not L[i].rstrip().endswith(';') and m.group(1) not in ('if', 'for', 'while', 'switch', 'return'): return m.group(1), i + 1
    return None, 0
SG, SC = syms(GK), syms(CK)
def have(S, name): return [s for s in S if s[0] == name]
print('== A _MsOS_Event_Open')
f = T + '/X24UL/utopia3k/mxlib/msos/linux_kernel_V2/MsOS_linux_kernel.c'; L = open(f, errors='replace').read().split('\n')
print('   #if around l.2917: %s' % (ifstack(L, 2917) or 'none'))
for i in range(2905, min(len(L), 2965)): print('   %5d %s' % (i + 1, L[i][:150]))
objs = set(re.findall(r'^\s*(?:static\s+)?(?:const\s+)?struct\s+\w+\s+(\w+)\s*=', '\n'.join(L[2925:2965]), re.M))
for o in sorted(objs):
    hits = [(i + 1, x.strip()) for i, x in enumerate(L) if re.search(r'\b%s\b' % o, x)]
    print('   struct %s: GCC %s / clang %s' % (o, have(SG, o) or 'absent', have(SC, o) or 'absent'))
    for i, x in hits[:8]:
        fn, fl = encl(L, i); print('      l.%d in %s(): %s   #if: %s' % (i, fn, x[:110], ifstack(L, i)[-2:] or 'none'))
for nm in sorted({s[0] for s in SG + SC if re.search(r'(?i)msos.*event|event.*(proc|fops)', s[0])}):
    print('   sym %-40s GCC %s / clang %s' % (nm, [s[1:3] + s[5:] for s in have(SG, nm)] or '-', [s[1:3] + s[5:] for s in have(SC, nm)] or '-'))
print('== B halGOP.c readers of _stHalCSCTbl / _bHalCSCSelect')
f = T + '/X24UL/utopia3k/mxlib/hal/MT5873/gop/halGOP.c'; L = open(f, errors='replace').read().split('\n'); seen = set()
for i, x in enumerate(L):
    if not re.search(r'\b(_stHalCSCTbl|_bHalCSCSelect)\b', x): continue
    fn, fl = encl(L, i + 1)
    if fn in seen: continue
    seen.add(fn); cnt = sum(1 for y in L if fn and re.search(r'\b%s\s*\(' % fn, y))
    print('   %-40s def l.%-5d GCC %s / clang %s; name appears %d times in halGOP.c; #if: %s' % (fn, fl, [s[1:3] + s[5:] for s in have(SG, fn)] or 'absent', [s[1:3] + s[5:] for s in have(SC, fn)] or 'absent', cnt, ifstack(L, fl)[-2:] or 'none'))
for fn in sorted(seen):
    if not fn: continue
    callers = subprocess.run(['grep', '-rlw', '--include=*.c', fn, T + '/X24UL/utopia3k'], capture_output=True, text=True).stdout.split()
    print('   %s referenced in: %s' % (fn, [c[len(T) + 1:] for c in callers][:6]))
print('== C tztv_hdmi_switch_api.ko .LANCHOR0+0x104')
gk = glob.glob(X74 + '/MODS_gcc/tztv-hdmi-sw-perf/**/tztv_hdmi_switch_api.ko', recursive=True)[0]; ck = glob.glob(X74 + '/A_clang/tztv-hdmi-sw-perf/**/tztv_hdmi_switch_api.ko', recursive=True)[0]
G2, C2 = syms(gk), syms(ck); an = [s for s in G2 if s[0] == '.LANCHOR0']; print('   .LANCHOR0 in GCC: %s' % an)
if an:
    sec, base = an[0][3], an[0][4]; tgt = base + 0x104
    cov = [s for s in G2 if s[3] == sec and s[2] == 'OBJ' and s[4] <= tgt < s[4] + max(s[5], 1)]
    print('   GCC object at %s+0x%x: %s' % (sec, tgt, cov or 'none'))
    for s in cov: print('   clang has %s: %s' % (s[0], have(C2, s[0]) or 'absent'))
    o = subprocess.run([OD, '-dr', '--triple=armv7a-linux-gnueabihf', gk], capture_output=True, text=True).stdout.split('\n'); cur = None; use = {}
    anc = set()
    for l in o:
        m = re.match(r'^[0-9a-f]+ <([^>]+)>:', l)
        if m: cur = m.group(1); continue
        if 'R_ARM_MOVW_ABS_NC' in l and '.LANCHOR0' in l: anc.add(cur)
        m = re.match(r'^\s+[0-9a-f]+:\s+[0-9a-f]{8}\s+(ldr|str)\w*\s+\w+, \[\w+, #0x104\]', l)
        if m and cur: use.setdefault(cur, set()).add(m.group(1))
    print('   GCC functions using .LANCHOR0 with [reg, #0x104]: %s' % sorted((fn, sorted(u)) for fn, u in use.items() if fn in anc))
print('X77_DONE')
PY
