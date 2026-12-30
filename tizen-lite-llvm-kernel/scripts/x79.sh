[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - "$(ls -1dt /home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel/gbs/s134b-* | head -1)" "$(ls -1dt /tmp/x74.* | head -1)" "$(command -v llvm-objdump)" <<'PY'
# x79 (read-only, ~1 min): A) disassemble the clang code that stEventOps +4/+16 point to (.text+0x8a3c / +0x8a60, no symbol there) and the
# symbols around it; C) x78 used the first of 20 .LANCHOR0 symbols (one per object file) -> resolve the anchor that Util_LoadSboxVpHfrMode
# really uses, and disassemble the readers (Util_GetSboxVpHfrMode, ext_switch_set_hpd_low_time) in GCC and clang.
import glob, re, struct, subprocess, sys
W, X74, OD = sys.argv[1:4]; CK = W + '/x/lib/modules/linux/kernel/soc/perf/utpa2k.ko'
def run(*a): return subprocess.run([OD, '--triple=armv7a-linux-gnueabihf'] + list(a), capture_output=True, text=True).stdout.split('\n')
def ins(lines): return [re.sub(r'\s+', ' ', l.split(':', 1)[1]).strip()[:75] for l in lines if re.match(r'^\s+[0-9a-f]+:', l)]
print('== A clang .text+0x8a3c..0x8b80 (stEventOps targets)')
for l in run('-d', '-r', '-t', '--start-address=0x8a20', '--stop-address=0x8b80', '-j', '.text', CK):
    if re.match(r'^\s+[0-9a-f]+:', l) or re.match(r'^[0-9a-f]+ <', l): print('   ' + re.sub(r'\s+', ' ', l.strip())[:110])
syms = [l for l in run('-t', CK) if ' .text' in l]
near = sorted((int(l.split()[0], 16), l.split()[-1], l) for l in syms if re.match(r'^[0-9a-f]{8}', l))
print('   symbols in .text between 0x8900 and 0x8c00: %s' % [(hex(a), n) for a, n, l in near if 0x8900 <= a <= 0x8c00])
print('== C tztv_hdmi_switch_api.ko')
gk = glob.glob(X74 + '/MODS_gcc/tztv-hdmi-sw-perf/**/tztv_hdmi_switch_api.ko', recursive=True)[0]; ck = glob.glob(X74 + '/A_clang/tztv-hdmi-sw-perf/**/tztv_hdmi_switch_api.ko', recursive=True)[0]
d = open(gk, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
shs = S[si][4]; sn = [d[shs + x[0]:d.index(b'\0', shs + x[0])].decode() for x in S]; st = [i for i, x in enumerate(S) if x[1] == 2][0]; strt = S[S[st][6]][4]
SY = [struct.unpack_from('<IIIBBH', d, S[st][4] + k * 16) for k in range(S[st][5] // 16)]; nm = lambda s: d[strt + s[0]:d.index(b'\0', strt + s[0])].decode('latin1')
fsym = [s for s in SY if nm(s) == 'Util_LoadSboxVpHfrMode'][0]; tsec = fsym[5]
for i, x in enumerate(S):
    if x[1] != 9 or x[7] != tsec: continue
    for k in range(x[5] // 8):
        ro, ri = struct.unpack_from('<II', d, x[4] + k * 8)
        if fsym[1] <= ro < fsym[1] + fsym[2] and (ri & 255) == 43:
            a = SY[ri >> 8]; tgt = a[1] + 0x104
            cov = [(nm(s), 'LGW'[s[3] >> 4] if s[3] >> 4 < 3 else '?', s[2], 'member +0x%x' % (tgt - s[1])) for s in SY if s[5] == a[5] and s[3] & 15 == 1 and s[1] <= tgt < s[1] + max(s[2], 1)]
            print('   Util_LoadSboxVpHfrMode anchor = %s %s+0x%x -> stores 0 to %s+0x%x = %s' % (nm(a), sn[a[5]], a[1], sn[a[5]], tgt, cov or 'no named object (file-static without symbol)'))
for fn in ('Util_LoadSboxVpHfrMode', 'Util_GetSboxVpHfrMode', 'ext_switch_set_hpd_low_time'):
    for tag, p in (('GCC', gk), ('clang', ck)):
        b = ins(run('-d', '-r', '--disassemble-symbols=' + fn, p)); print('   %-5s %-28s (%d ins): %s' % (tag, fn, len(b), ' | '.join(b[:22]) + (' | ...' if len(b) > 22 else '')))
print('X79_DONE')
PY
