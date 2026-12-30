[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && cat > /tmp/s134c.sh <<'EOS'
#!/bin/bash
# s134c (no sudo, ~5 min): finish s134b without rebuilding. s134b built OK and AUDIOOpen/CECOpen/SYSOpen are real, but its check stopped on
# _MsOS_Event_Open (real in the GCC utpa2k.ko, missing in clang). (1) verify that one is a file-local static helper that clang inlined
# (LOCAL in GCC, absent in clang); (2) print, for review, source + data references of the 3 remaining x76 REAL functions
# (Hal_PQ_ICC_IHC_FireADL, MHal_GOP_SetCSCInfo, Util_LoadSboxVpHfrMode); (3) if (1) holds: TEST-ONLY shelve = 14601030 files + the fixed
# utopia_driver_id_private.h (s134b would have missed the header if it is not one of the 14601030 files).
set -u
die() { echo "S134C_STOP: $*"; exit 1; }
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; C4=DEV-Toolchain-Tizen_Lite; P="p4 -c $C4"; XB=14573863; OLD=14601030
MC='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SOC_VENDOR/MediaTek/device-drivers/tztv-media-mtk/mdp_core_mtk'
HREL=X24UL/utopia3k/mxlib/utopia_core/utopia_driver_id_private.h
W=$(ls -1dt $ROOT/gbs/s134b-* | head -1); T=$W/src/mdp_core_mtk; X=$W/x; X74=$(ls -1dt /tmp/x74.* 2>/dev/null | head -1)
exec > >(tee "$W/report_s134c.txt") 2>&1; echo "W $W"
[ "$(cat $W/rc 2>/dev/null)" = 0 ] || die "s134b build not OK in $W"
git -C $T log -1 --format=%s | grep -q 's134 fix' || die "fix commit missing in $T"
[ -f $X/lib/modules/linux/kernel/soc/perf/utpa2k.ko ] && [ -f $W/mods_perf/lib/modules/linux/kernel/soc/perf/utpa2k.ko ] || die "s134b rpms not extracted"
[ -n "$X74" ] || die "x74 download missing in /tmp (run x74 first)"
$P login -s >/dev/null 2>&1 || die "p4 ticket expired: p4 -c $C4 login"
LG=$(ls -1d $W/GBS-ROOT/local/repos/*/armv7l/logs 2>/dev/null | head -1); BL=$(ls $LG/success/*/log.txt 2>/dev/null | head -1)
env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY /usr/bin/python3 - "$T" "$X" "$W" "$X74" "$(command -v llvm-objdump)" "$BL" <<'PY'; RC=$?
import glob, os, re, struct, subprocess, sys
T, X, W, X74, OD, BL = sys.argv[1:7]
KO = 'lib/modules/linux/kernel/soc/perf/utpa2k.ko'; GK, CK = W + '/mods_perf/' + KO, X + '/' + KO
def syms(p):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    st = [i for i, s in enumerate(S) if s[1] == 2][0]; strt = S[S[st][6]][4]; out = {}
    for k in range(S[st][5] // 16):
        a, v, z, info, o, sh = struct.unpack_from('<IIIBBH', d, S[st][4] + k * 16); nm = d[strt + a:d.index(b'\0', strt + a)].decode('latin1')
        if nm and sh and info & 15 in (1, 2): out[nm] = ('LGW'[info >> 4] if info >> 4 < 3 else '?', 'OBJ' if info & 15 == 1 else 'FUNC', z)
    return out
SG, SC = syms(GK), syms(CK); gate = True
print('== 1 _MsOS_Event_Open')
g, c = SG.get('_MsOS_Event_Open'), SC.get('_MsOS_Event_Open')
print('   GCC utpa2k.ko: %s; new clang utpa2k.ko: %s' % (g, c or 'absent'))
src = subprocess.run(['grep', '-rnw', '--include=*.c', '--include=*.h', '_MsOS_Event_Open', T + '/X24UL'], capture_output=True, text=True).stdout.strip().split('\n')
for l in [x for x in src if x][:12]: print('   ' + l[len(T) + 1:][:190])
ok = bool(g) and g[0] == 'L' and not c
print('   -> %s' % ('file-local static (LOCAL in GCC), absent in clang = inlined by clang: same behaviour' if ok else 'NOT verified'))
gate &= ok
cache = {}
def refs(ko):
    if ko in cache: return cache[ko]
    o = subprocess.run([OD, '-dr', '--triple=armv7a-linux-gnueabihf', ko], capture_output=True, text=True).stdout.split('\n'); cur = None; R = {}; F = {}
    for l in o:
        m = re.match(r'^[0-9a-f]+ <([^>]+)>:', l)
        if m: cur = m.group(1); continue
        m = re.match(r'^\s+[0-9a-f]+:\s+(R_ARM_\w+)\s+(\S+)', l)
        if m and cur:
            s = re.sub(r'[+-]0x[0-9a-f]+$', '', m.group(2)); R.setdefault(s, {}).setdefault(cur, 0); R[s][cur] += 1
            F.setdefault(cur, []).append((m.group(1), s))
    cache[ko] = (R, F); return cache[ko]
def show_data(fn, gko, cko):
    (RG, FG), (RC_, FC) = refs(gko), refs(cko)
    tg = sorted({s for t, s in FG.get(fn, []) if t not in ('R_ARM_CALL', 'R_ARM_JUMP24')})
    sg, sc = syms(gko), syms(cko)
    for s in tg:
        print('      data %-40s GCC %s, clang %s' % (s, sg.get(s, 'section/none'), sc.get(s, 'absent')))
        print('         GCC functions referencing it: %s' % sorted(RG.get(s, {}))[:12])
        print('         clang functions referencing it: %s' % sorted(RC_.get(s, {}))[:12])
print('== 2 review: utpa2k Hal_PQ_ICC_IHC_FireADL, MHal_GOP_SetCSCInfo (source + data references)')
for fn in ('Hal_PQ_ICC_IHC_FireADL', 'MHal_GOP_SetCSCInfo'):
    print('   -- %s' % fn); show_data(fn, GK, CK)
    defs = subprocess.run(['grep', '-rnE', '--include=*.c', r'^[A-Za-z_][A-Za-z0-9_ \*]*\b%s\s*\([^;]*$' % fn, T + '/X24UL'], capture_output=True, text=True).stdout.strip().split('\n')
    for d in [x for x in defs if x][:3]:
        f, ln = d.split(':')[0], int(d.split(':')[1]); L = open(f, errors='replace').read().split('\n')
        b = os.path.basename(f)[:-2] + '.o'; comp = ('compiled' if BL and subprocess.run(['grep', '-aqw', b, BL]).returncode == 0 else 'not in build log')
        print('      %s:%d (%s)' % (f[len(T) + 1:], ln, comp)); body = []
        for i in range(ln - 1, min(len(L), ln + 60)):
            body.append(L[i]); print('      %5d %s' % (i + 1, L[i][:160]))
            if i > ln - 1 and L[i].startswith('}'): break
        ids = set(re.findall(r'\b[A-Za-z_]\w*\b', '\n'.join(body))); fs = [x for x in L if re.match(r'^\s*static\b', x)]
        for idn in sorted(ids):
            if len(idn) < 3 or not any(re.search(r'\b%s\b\s*(\[[^\]]*\]\s*)*(=|;|\[)' % re.escape(idn), x) and '(' not in x.split(idn)[0] for x in fs): continue
            hits = [(i + 1, x) for i, x in enumerate(L) if re.search(r'\b%s\b' % re.escape(idn), x)]
            print('         file-static %s: %d lines in this file' % (idn, len(hits)))
            for i, x in hits[:25]: print('           %5d %s' % (i, x.strip()[:150]))
print('== 3 review: tztv_hdmi_switch_api.ko Util_LoadSboxVpHfrMode (binary only)')
gk = glob.glob(X74 + '/MODS_gcc/tztv-hdmi-sw-perf/**/tztv_hdmi_switch_api.ko', recursive=True); ck = glob.glob(X74 + '/A_clang/tztv-hdmi-sw-perf/**/tztv_hdmi_switch_api.ko', recursive=True)
if gk and ck: show_data('Util_LoadSboxVpHfrMode', gk[0], ck[0])
else: print('   not found in the x74 download')
print('S134C_CHECK %s' % ('OK' if gate else 'FAIL')); sys.exit(0 if gate else 3)
PY
[ $RC = 0 ] || die "_MsOS_Event_Open not verified; not shelved"
echo "== 4 shelve (= $OLD files + fixed $HREL) on @$XB"
SHF=$($P describe -s -S $OLD | sed -n 's/^\.\.\. \(\/\/[^#]*\)#.*/\1/p'); echo "$SHF" | grep -qxF "$MC/$HREL" && echo "   header is one of the $OLD files" || echo "   header is NOT one of the $OLD files: added"
FILES=$(printf '%s\n%s\n' "$SHF" "$MC/$HREL" | awk 'NF && !s[$0]++')
[ "$($P opened "$MC/..." 2>/dev/null | wc -l)" = 0 ] || die "files under mdp_core_mtk opened in $C4"
printf 'mdp_core_mtk_x24ul\t%s\n' "$MC" > $W/view.tsv; python3 $ROOT/bin/p4cl.py view $C4 $W/view.tsv >/dev/null || die view
cat > $W/c.desc <<EOD
TEST-ONLY: X24UL mdp_core_mtk @$XB: LLVM build fixes + Utopia weak-alias fix (LLVM-kernel images boot)

TEST-ONLY s134c (12-30): = shelve $OLD plus utopia_driver_id_private.h (included by utopia.c only for CONFIG_CC_IS_CLANG): AUDIOOpen, CECOpen and SYSOpen are weak declarations instead of weak aliases of the dummies. The vendor GCC prebuilt objects define these three as weak symbols; with two weak definitions the linker kept the first one (utopia.o), i.e. the dummy, which returns 0 without creating an instance -> UtopiaOpen NULL pointer write at boot (utpa2k). As weak declarations they resolve to the prebuilt functions, or to NULL (skipped by autoRegisterModule) in a build without prebuilts; the other dummies are unchanged. GCC builds do not include this header (unchanged). Verified: local GBS against the LLVM kernel-devel + tizen-10.0-base-dev-llvm 20261225.1: AUDIOOpen/CECOpen/SYSOpen are the real functions in perf/release/debug utpa2k.ko; every Open that is real in the GCC build is real here, except the file-local static helper _MsOS_Event_Open, which clang inlines.
EOD
c=$(python3 $ROOT/bin/p4cl.py new $C4 $W/c.desc | tail -1); [ -n "$c" ] && [ -z "${c//[0-9]/}" ] || die "CL creation: $c"
for dp in $FILES; do rel=${dp#"$MC/"}; lp=$($P -ztag where "$dp" | sed -n 's/^\.\.\. path //p' | head -1)
  if $P files "$dp@$XB" >/dev/null 2>&1; then $P sync -q "$dp@$XB" >/dev/null 2>&1; $P edit -c $c "$dp" >/dev/null || die "edit $rel"; chmod u+w "$lp"; else mkdir -p "$(dirname "$lp")"; fi
  cp "$T/$rel" "$lp" || die "copy $rel"; $P files "$dp@$XB" >/dev/null 2>&1 || $P add -c $c "$dp" >/dev/null || die "add $rel"; done
$P shelve -c $c >/dev/null || die "shelve $c"; $P revert -k -c $c //... >/dev/null 2>&1
bad=0; for dp in $FILES; do rel=${dp#"$MC/"}; [ "$($P print -q "$dp@=$c" | md5sum | cut -c1-32)" = "$(md5sum < "$T/$rel" | cut -c1-32)" ] || { bad=1; echo "   MISMATCH $rel"; }
  [ "$($P print -q "$dp@=$c" 2>/dev/null | md5sum)" = "$($P print -q "$dp@=$OLD" 2>/dev/null | md5sum)" ] || echo "   differs from $OLD: $rel"; done
[ $bad = 0 ] || die "shelve $c content"; echo $c > $W/c.cl; echo "== shelve $c: $(echo "$FILES" | wc -w) files, md5 OK"
echo "S134C_DONE  mdp_core_mtk=$c (replaces $OLD in the LLVM-kernel manifests)"
EOS
chmod +x /tmp/s134c.sh && sha256sum /tmp/s134c.sh | cut -c1-12 && bash /tmp/s134c.sh
