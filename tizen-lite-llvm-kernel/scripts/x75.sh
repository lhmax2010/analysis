[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - "$(ls -1dt /tmp/x74.* | head -1)" "$(command -v llvm-objdump)" <<'PY'
# x75 (read-only, ~3 min, uses the x74 download): triage x74. (1) __stack_chk_guard: exported by which A kernel variants (Module.symvers),
# and which kernel variant each flagged module belongs to; (2) for each x74 stub hit: disassemble both builds and flag only real behaviour
# loss = GCC body has calls / loads / stores beyond the mcount prologue, clang body has none (constant return) and no tail call.
import glob, os, re, struct, subprocess, sys
T, OD = sys.argv[1:3]
if not os.path.isdir(T + '/A_clang'): sys.exit('STOP: x74 download not found in /tmp (run x74 again)')
print('== 1 __stack_chk_guard in the kernel-devel Module.symvers')
for tag in ('A_clang', 'MODS_gcc'):
    for v in ('perf', 'release', 'debug'):
        sv = '%s/%s/tztv-kernel-devel/usr/include/kernel_header/%s/Module.symvers' % (T, tag, v)
        cfg = '%s/%s/tztv-kernel-devel/usr/include/kernel_header/%s/.config' % (T, tag, v)
        ex = any('\t__stack_chk_guard\t' in l for l in open(sv)) if os.path.exists(sv) else None
        c = [l.strip() for l in open(cfg) if re.match(r'^(# )?CONFIG_(STACKPROTECTOR|STACKPROTECTOR_STRONG|STACKPROTECTOR_PER_TASK)[= ]', l)] if os.path.exists(cfg) else []
        print('   %-8s %-7s exports __stack_chk_guard: %s; %s' % (tag, v, ex, c))
def fsyms(p):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    st = [i for i, s in enumerate(S) if s[1] == 2][0]; strt = S[S[st][6]][4]; out = {}; vm = None
    for k in range(S[st][5] // 16):
        a, v, z, info, o, sh = struct.unpack_from('<IIIBBH', d, S[st][4] + k * 16); nm = d[strt + a:d.index(b'\0', strt + a)].decode('latin1')
        if nm == '__this_module' or nm.startswith('__UNIQUE_ID_vermagic'): pass
        if info & 15 == 2 and sh: out[nm] = (z, info >> 4)
    mi = dict(x.decode('latin1').split('=', 1) for x in re.findall(rb'(vermagic=[^\0]+)', d))
    return out, mi.get('vermagic', '?')
undef_chk = {}
for p in glob.glob(T + '/A_clang/*/**/*.ko', recursive=True):
    if b'__stack_chk_guard' in open(p, 'rb').read(): undef_chk[p] = fsyms(p)[1]
vm = {}
for p, v in undef_chk.items(): vm[v] = vm.get(v, 0) + 1
print('   clang modules referencing __stack_chk_guard, by vermagic: %s' % vm)
def body(p, fn):
    o = subprocess.run([OD, '-d', '-r', '--triple=armv7a-linux-gnueabihf', '--disassemble-symbols=' + fn, p], capture_output=True, text=True).stdout.split('\n')
    ins = [l for l in o if re.match(r'^\s+[0-9a-f]+:\s', l)]; rel = [l for l in o if 'R_ARM_' in l]
    calls = [r.split()[-1] for r in rel if re.search(r'R_ARM_(CALL|JUMP24|THM_CALL)', r) and '__gnu_mcount_nc' not in r]
    mem = [l for l in ins if re.search(r'\b(ldr|str|ldm|stm|ldrd|strd|ldrb|strb|ldrh|strh)\w*\b', l) and not re.search(r'\b(push|pop)\b|\[sp|sp!|\{.*(lr|pc)\}', l)]
    tail = [l for l in ins if re.search(r'\b(b|bx)\s+(r[0-9]|ip)\b', l) or re.search(r'\bb\s+0x', l)]
    return len(ins), calls, len(mem), len(tail), ins
hits = {
 'tztv-media-mtk-core-tv-perf/utpa2k.ko': None, 'tztv-media-mtk-core-tv-perf/mdp_common_data.ko': None, 'tztv-media-mtk-core-tv-perf/pre_init.ko': None,
 'tztv-media-mtk-alsa-tv-perf/mdp_alsa.ko': None, 'tztv-media-mtk-drm-tv-perf/mdp_drm.ko': None, 'tztv-media-mtk-gpu-tv-perf/mali_kbase.ko': None,
 'tztv-media-mtk-logo-tv-perf/mdp_logo.ko': None, 'trustzone-drivers-perf/tzdev.ko': None, 'tztv-hdmi-sw-perf/tztv_hdmi_switch.ko': None,
 'tztv-hdmi-sw-perf/tztv_hdmi_switch_api.ko': None, 'sim-module-perf/sim_perf.ko': None, 'wifi-driver-rtl8852du-perf/rtl8852du_perf.ko': None,
 'wifi-drivers-LIC-7663-perf/mt7663_perf.ko': None, 'wifi-drivers-MTK-7668-perf/mt7668_perf.ko': None, 'wifi-drivers-MTK-7921-perf/mt7921_perf.ko': None,
 'wifi-drivers-MTK-7925-perf/mt7925_perf.ko': None, 'wifi-drivers-RTK-rtl8822EU-perf/rtl8822eu_perf.ko': None,
 'tztv-kernel-perf/sunrpc.ko': None, 'tztv-kernel-perf/cfg80211.ko': None, 'tztv-kernel-perf/videobuf2-v4l2.ko': None}
print('== 2 stub hits re-checked by disassembly (GCC body does work, clang body is a bare constant return without a tail call)')
nsus = 0
for key in hits:
    pk, ko = key.split('/'); pa = glob.glob('%s/A_clang/%s/**/%s' % (T, pk, ko), recursive=True); pg = glob.glob('%s/MODS_gcc/%s/**/%s' % (T, pk, ko), recursive=True)
    if not pa or not pg: print('   %s: not found' % key); continue
    fa, _ = fsyms(pa[0]); fg, _ = fsyms(pg[0]); cand = sorted(x for x in set(fa) & set(fg) if fg[x][0] >= 32 and fa[x][0] <= 16)
    sus = []
    for fn in cand:
        na, ca, ma, ta, ia = body(pa[0], fn); ng, cg, mg, tg, ig = body(pg[0], fn)
        if (cg or mg) and not ca and not ma and not ta: sus.append((fn, fa[fn][0], fg[fn][0], cg[:3], mg, ' | '.join(re.sub(r'\s+', ' ', x.split(':', 1)[1].strip())[:40] for x in ia[:5])))
    nsus += len(sus)
    print('   %-48s candidates %3d, SUSPICIOUS %d' % (key, len(cand), len(sus)))
    for s in sus[:8]: print('      %s: clang %d B, GCC %d B (GCC calls %s, mem ops %d); clang: %s' % s)
print('   total suspicious: %d' % nsus)
print('X75_DONE')
PY
