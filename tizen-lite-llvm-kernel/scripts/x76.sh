[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - "$(ls -1dt /tmp/x74.* | head -1)" "$(command -v llvm-objdump)" "$(command -v llvm-nm || command -v nm)" "$(find /home1/chengkai -maxdepth 6 -type d -path '*/s108d-20261225T054042Z/src/mdp_core_mtk' -print -quit 2>/dev/null)" <<'PY'
# x76 (read-only, ~3 min, reuses the x74 download): classify every x75 SUSPICIOUS function (no truncation).
#  EMPTY  = GCC body is only frame/mcount + spill of argument registers r0-r3 (by-value struct args) -> source function is empty, same behaviour
#  EMPTYC = GCC body only calls functions that are themselves EMPTY -> same behaviour
#  REAL   = GCC body does real work the clang body does not -> printed in full, with symbol binding, prebuilt-object owners and the source definition
import glob, os, re, struct, subprocess, sys
T, OD, NM, SRC = sys.argv[1:5]
if not os.path.isdir(T + '/A_clang'): sys.exit('STOP: x74 download not found in /tmp (run x74 again)')
print('mdp_core_mtk source tree: %s' % (SRC or 'NOT FOUND'))
def fsyms(p):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    st = [i for i, s in enumerate(S) if s[1] == 2][0]; strt = S[S[st][6]][4]; out = {}
    for k in range(S[st][5] // 16):
        a, v, z, info, o, sh = struct.unpack_from('<IIIBBH', d, S[st][4] + k * 16); nm = d[strt + a:d.index(b'\0', strt + a)].decode('latin1')
        if info & 15 == 2 and sh: out[nm] = (z, 'LGW'[info >> 4] if info >> 4 < 3 else '?')
    return out
def dis(p, fn):
    o = subprocess.run([OD, '-d', '-r', '--triple=armv7a-linux-gnueabihf', '--disassemble-symbols=' + fn, p], capture_output=True, text=True).stdout.split('\n')
    ins, calls = [], []
    for l in o:
        m = re.match(r'^\s+[0-9a-f]+:\s+[0-9a-f]{8}\s+(.*)$', l)
        if m: ins.append(re.sub(r'\s+', ' ', m.group(1)).strip()); continue
        m = re.search(r'R_ARM_(CALL|JUMP24|THM_CALL)\s+(\S+)', l)
        if m and m.group(2) != '__gnu_mcount_nc': calls.append(m.group(2))
    return ins, calls
FRAME = re.compile(r'^(push|pop|ldm\w*|stm\w*|str|ldr)\b.*(\{[^}]*\b(lr|pc)\b[^}]*\}|\[sp|\bsp!)')
SPILL = re.compile(r'^(stm\w*\s+\w+!?,\s*\{\s*r[0-3](\s*[-,]\s*r[0-3])*\s*\}|str\s+r[0-3],\s*\[(fp|r11|ip|sp)\b)')
MEM = re.compile(r'^(ldr|str|ldm|stm|ldrd|strd|ldrb|strb|ldrh|strh)\w*\b')
def gcc_kind(ins, calls):
    other = [x for x in ins if MEM.match(x) and not FRAME.match(x) and not SPILL.match(x)]
    return 'EMPTY' if not other and not calls else 'WORK'
def clang_trivial(ins, calls):
    return not calls and not any(MEM.match(x) and not FRAME.match(x) for x in ins) and not any(re.match(r'^(b|bx)\s+(?!lr\b)', x) for x in ins)
PK = ['tztv-media-mtk-core-tv-perf/utpa2k.ko', 'tztv-media-mtk-logo-tv-perf/mdp_logo.ko', 'tztv-hdmi-sw-perf/tztv_hdmi_switch_api.ko',
      'wifi-driver-rtl8852du-perf/rtl8852du_perf.ko', 'wifi-drivers-LIC-7663-perf/mt7663_perf.ko', 'wifi-drivers-MTK-7668-perf/mt7668_perf.ko',
      'wifi-drivers-MTK-7921-perf/mt7921_perf.ko', 'wifi-drivers-MTK-7925-perf/mt7925_perf.ko']
REAL = []; tot = {'EMPTY': 0, 'EMPTYC': 0, 'REAL': 0}
for key in PK:
    pk, ko = key.split('/'); pa = glob.glob('%s/A_clang/%s/**/%s' % (T, pk, ko), recursive=True)[0]; pg = glob.glob('%s/MODS_gcc/%s/**/%s' % (T, pk, ko), recursive=True)[0]
    fa, fg = fsyms(pa), fsyms(pg); res = {}
    for fn in sorted(x for x in set(fa) & set(fg) if fg[x][0] >= 32 and fa[x][0] <= 16):
        ia, ca = dis(pa, fn); ig, cg = dis(pg, fn)
        if not clang_trivial(ia, ca): continue
        res[fn] = (gcc_kind(ig, cg), ia, ig, cg)
    empty = {f for f, r in res.items() if r[0] == 'EMPTY'}
    print('== %s' % key)
    for fn, (k, ia, ig, cg) in sorted(res.items()):
        if k == 'WORK' and cg and set(cg) <= empty and not [x for x in ig if MEM.match(x) and not FRAME.match(x) and not SPILL.match(x)]: k = 'EMPTYC'
        elif k == 'WORK': k = 'REAL'
        tot[k] += 1
        print('   %-6s %-48s bind clang %s / GCC %s, size %d / %d B%s' % (k, fn, fa[fn][1], fg[fn][1], fa[fn][0], fg[fn][0], (', GCC calls ' + ','.join(cg)) if cg else ''))
        if k != 'REAL' and fn in (sorted(empty)[:1]): print('          sample GCC body: %s' % ' | '.join(ig))
        if k == 'REAL':
            REAL.append((key, fn)); print('          clang: %s' % ' | '.join(ia)); print('          GCC  : %s' % ' | '.join(ig))
print('== totals %s' % tot)
if REAL and SRC:
    pre = sorted(glob.glob(SRC + '/**/prebuilt_obj/6.12/MT5873/perf/*.o_shipped', recursive=True))
    for key, fn in REAL:
        if not key.endswith('utpa2k.ko'): continue
        own = []
        for o in pre:
            for l in subprocess.run([NM, o], capture_output=True, text=True).stdout.split('\n'):
                p = l.split()
                if len(p) >= 2 and p[-1] == fn and p[-2] in 'TtWw': own.append('%s(%s)' % (os.path.basename(o), p[-2]))
        print('== %s: defined in perf prebuilt objects: %s' % (fn, own or 'none'))
        g = subprocess.run(['grep', '-rnE', '--include=*.c', '--include=*.h', r'^[A-Za-z_][A-Za-z0-9_ \*\(\)]*\b%s\s*\([^;]*$' % fn, SRC], capture_output=True, text=True).stdout.strip().split('\n')
        for d in [x for x in g if x][:4]:
            f, ln = d.split(':')[0], int(d.split(':')[1]); print('   -- %s:%d' % (f[len(SRC) + 1:], ln))
            L = open(f, errors='replace').read().split('\n'); a = max(0, ln - 1)
            hdr = [(i + 1, L[i]) for i in range(max(0, ln - 400), a) if re.match(r'\s*#\s*(if|ifdef|ifndef|elif|else|endif)\b', L[i])]
            depth, open_ = 0, []
            for i, t in hdr:
                if re.match(r'\s*#\s*if', t): open_.append((i, t))
                elif re.match(r'\s*#\s*endif', t) and open_: open_.pop()
                elif open_: open_[-1] = (i, open_[-1][1] + ' ... ' + t.strip())
            print('      enclosing #if: %s' % ([('%d: %s' % (i, t.strip()))[:160] for i, t in open_] or 'none'))
            for i in range(a, min(len(L), a + 40)):
                print('      %5d %s' % (i + 1, L[i][:150]))
                if i > a and L[i].startswith('}'): break
print('X76_DONE')
PY
