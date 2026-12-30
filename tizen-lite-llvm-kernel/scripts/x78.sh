[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - "$(ls -1dt /home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/gbs/s134b-* | head -1)" "$(ls -1dt /tmp/x74.* | head -1)" "$(command -v llvm-objdump)" <<'PY'
# x78 (read-only, ~2 min): A) what stEventOps (.proc_open/.proc_write) points to in GCC and in the new clang utpa2k.ko (relocations resolved
# to functions, with their disassembly); C) (x77 part C, crashed before) tztv_hdmi_switch_api.ko .LANCHOR0+0x104.
import glob, re, struct, subprocess, sys
W, X74, OD = sys.argv[1:4]; KO = 'lib/modules/linux/kernel/soc/perf/utpa2k.ko'; GK, CK = W + '/mods_perf/' + KO, W + '/x/' + KO
class E:
    def __init__(s, p):
        s.p = p; d = s.d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e)
        S = s.S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]; shs = S[si][4]
        s.sn = [d[shs + x[0]:d.index(b'\0', shs + x[0])].decode() for x in S]
        st = [i for i, x in enumerate(S) if x[1] == 2][0]; strt = S[S[st][6]][4]; s.sy = []
        for k in range(S[st][5] // 16):
            a, v, z, info, o, sh = struct.unpack_from('<IIIBBH', d, S[st][4] + k * 16)
            s.sy.append((d[strt + a:d.index(b'\0', strt + a)].decode('latin1'), v, z, info & 15, info >> 4, sh))
    def sym(s, name): return [x for x in s.sy if x[0] == name]
    def func_at(s, sh, off): return [x[0] for x in s.sy if x[5] == sh and x[3] == 2 and x[1] <= off < x[1] + max(x[2], 1)]
    def relocs(s, sh, lo, hi):
        out = []
        for i, x in enumerate(s.S):
            if x[1] != 9 or x[7] != sh: continue
            for k in range(x[5] // 8):
                ro, ri = struct.unpack_from('<II', s.d, x[4] + k * 8)
                if lo <= ro < hi:
                    nm, v, z, t, b, ssh = s.sy[ri >> 8]; add, = struct.unpack_from('<I', s.d, s.S[sh][4] + ro)
                    tgt = (v + add) & ~1; out.append((ro - lo, nm or s.sn[ssh], ri & 255, s.sn[ssh] if ssh < len(s.sn) else ssh, tgt, s.func_at(ssh, tgt) if t != 2 else [nm]))
        return out
def dis(p, fn): return [re.sub(r'\s+', ' ', l.split(':', 1)[1]).strip()[:70] for l in subprocess.run([OD, '-dr', '--triple=armv7a-linux-gnueabihf', '--disassemble-symbols=' + fn, p], capture_output=True, text=True).stdout.split('\n') if re.match(r'^\s+[0-9a-f]+:', l)]
print('== A stEventOps (struct proc_ops: +0 proc_flags, +4 proc_open, +8 proc_read, ..., proc_write, proc_release)')
for tag, p in (('GCC', GK), ('clang', CK)):
    e = E(p); o = e.sym('stEventOps')[0]; print('   %s stEventOps %s+0x%x size %d' % (tag, e.sn[o[5]], o[1], o[2]))
    for off, nm, ty, sec, tgt, fn in e.relocs(o[5], o[1], o[1] + o[2]):
        print('      +%-3d -> %s (%s+0x%x) = function %s' % (off, nm, sec, tgt, fn or '?'))
        for f in fn:
            if f in ('seq_read', 'single_release') or not e.sym(f) or e.sym(f)[0][5] == 0: continue
            b = dis(p, f); print('         %s (%d B): %s' % (f, e.sym(f)[0][2], ' | '.join(b[:14]) + (' | ...' if len(b) > 14 else '')))
print('== C tztv_hdmi_switch_api.ko .LANCHOR0+0x104')
gk = glob.glob(X74 + '/MODS_gcc/tztv-hdmi-sw-perf/**/tztv_hdmi_switch_api.ko', recursive=True)[0]; ck = glob.glob(X74 + '/A_clang/tztv-hdmi-sw-perf/**/tztv_hdmi_switch_api.ko', recursive=True)[0]
g, c = E(gk), E(ck); an = g.sym('.LANCHOR0'); print('   .LANCHOR0 in GCC: %s' % [(g.sn[x[5]], hex(x[1])) for x in an])
if an:
    sh, tgt = an[0][5], an[0][1] + 0x104
    cov = [x for x in g.sy if x[5] == sh and x[3] == 1 and x[1] <= tgt < x[1] + max(x[2], 1)]
    print('   GCC object covering %s+0x%x: %s' % (g.sn[sh], tgt, [(x[0], 'LGW'[x[4]] if x[4] < 3 else x[4], x[2], 'member offset 0x%x' % (tgt - x[1])) for x in cov] or 'none'))
    for x in cov: print('   in clang: %s' % ([(y[0], 'LGW'[y[4]] if y[4] < 3 else y[4], c.sn[y[5]], y[2]) for y in c.sym(x[0])] or 'absent'))
    o = subprocess.run([OD, '-dr', '--triple=armv7a-linux-gnueabihf', gk], capture_output=True, text=True).stdout.split('\n'); cur = None; anc = set(); use = {}
    for l in o:
        m = re.match(r'^[0-9a-f]+ <([^>]+)>:', l)
        if m: cur = m.group(1); continue
        if 'R_ARM_MOVW_ABS_NC' in l and '.LANCHOR0' in l: anc.add(cur)
        m = re.match(r'^\s+[0-9a-f]+:\s+[0-9a-f]{8}\s+(ldr|str)\w*\s+\w+, \[\w+, #0x104\]', l)
        if m and cur: use.setdefault(cur, set()).add(m.group(1))
    print('   GCC functions using .LANCHOR0 with [reg, #0x104]: %s' % sorted((str(fn), sorted(u)) for fn, u in use.items() if fn in anc))
print('X78_DONE')
PY
