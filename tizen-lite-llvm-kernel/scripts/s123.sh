#!/bin/bash
# s123 (sudo, ~1.5-2 h, unattended; local only, nothing shelved): static search for more memory savings on the Custom MLGO LLVM kernel.
# A (read-only): where the __gnu_mcount_nc calls in 109 external .ko come from (kernel has no FUNCTION_TRACER).
# B: one GBS build of the s119 Custom tree (OBS 1225.1) keeping its build root, then in that root, perf defconfig, LLVM=1, per variant a
#    clean copy of the tree, `make vmlinux modules`: V0 base | V1 lld -O2 (tail merge) | V2 --icf=safe | V3 LD_DEAD_CODE_DATA_ELIMINATION |
#    V4 THUMB2_KERNEL (ARM unwinder) | V5 = V1+V2+V3. Compares vmlinux sections, System.map regions, in-tree modules (6.12 layout, page-aligned).
set -u
die() { echo "STOP: $*"; exit 1; }
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || die "not the LLVM Native Server"
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; C4=DEV-Toolchain-Tizen_Lite; P="p4 -c $C4"
BCP='//SHARED/PLATFORM_LICENSE/REL_BUILD_CONFIG/TV/26_Tizen_Lite_Prj/DEV/Trunk_2027_MP/1GB_UHD/TIZEN_X24UL_build.conf@14565651'
PROD=http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/repos/product/armv7l/packages/
BASE=http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261225.1/repos/base/armv7l/packages/
W19=$(ls -1d $ROOT/gbs/s119-* | tail -1); S0=$W19/custom/vdlinux
[ "$(git -C $S0 log -1 --format=%s 2>/dev/null)" = "s119 custom selector" ] || die "no s119 custom tree"
W=$ROOT/gbs/s123-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p $W/out || die "work dir"; exec > >(tee "$W/report.txt") 2>&1; echo "W $W"
AV=$(df -Pk "$W" | awk 'NR==2{print $4}'); echo "free $((AV/1024/1024)) GB"; [ "$AV" -gt 62914560 ] || die "need > 60 GB free"
echo "== A mcount: who adds -pg, who provides __gnu_mcount_nc"
KD=$W19/custom/x/usr/include/kernel_header/perf
echo "   kernel-devel perf: -pg lines $(grep -rIn -E '(^|[ =])-pg( |$)|CC_FLAGS_FTRACE *[:+]?=' $KD/Makefile $KD/arch/arm/Makefile $KD/scripts/Makefile* 2>/dev/null | head -5 | cut -c1-150 | tr '\n' '|')"
echo "   kernel-devel perf: FUNCTION_TRACER $(grep -c '^CONFIG_FUNCTION_TRACER=y' $KD/.config), Module.symvers mcount: $(grep -c mcount $KD/Module.symvers)"
python3 - <<'PY'
import glob, struct, collections, os
def syms(p):
    d = open(p, 'rb').read()
    if d[:4] != b'\x7fELF': return []
    so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    out = []
    for s in S:
        if s[1] == 2:
            st = S[s[6]][4]
            for i in range(s[5] // 16):
                a, v, sz, info, oth, shn = struct.unpack_from('<IIIBBH', d, s[4] + i * 16); nm = d[st + a:d.index(b'\0', st + a)].decode('latin1') if a else ''
                if 'mcount' in nm: out.append((nm, shn))
    return out
dfn = collections.Counter(); und = 0; kos = glob.glob('/tmp/x31w/m/*/c/**/*.ko', recursive=True)
for p in kos:
    for nm, shn in syms(p):
        if shn != 0: dfn[(nm, p.split('/')[4])] += 1
        else: und += 1
print('   external clang .ko scanned %d (from x31 extract): undefined mcount refs %d; DEFINED mcount symbols: %s' % (len(kos), und, dict(list(dfn.items())[:10]) or 'none'))
PY
for d in $(ls -1d $ROOT/gbs/s108d-* $ROOT/gbs/s108b-* $ROOT/gbs/s108-* $ROOT/gbs/s104-* 2>/dev/null | tail -6); do
  grep -rIl -E '(^|[ "=])-pg([ "]|$)|-mrecord-mcount|__gnu_mcount_nc' --include='Makefile*' --include='Kbuild*' --include='*.mk' --include='*.mak' --include='*.sh' --include='*.spec' --include='*.cmake' --include='*.S' --include='*.c' --include='*.h' $d/src 2>/dev/null | sed "s|$d/src/||" | head -12 | sed "s|^|   $(basename $d): |"; done
echo "== B1 GBS build of the Custom tree (keep the build root)"
$P login -s >/dev/null 2>&1 || die "p4 ticket expired"; $P print -q "$BCP" > $W/build.conf; [ -s $W/build.conf ] || die build.conf
G="git -c core.hooksPath=/dev/null -c commit.gpgsign=false -c user.name=s123 -c user.email=s123@localhost"; $G clone -q $S0 $W/vdlinux || die clone
sudo -v || die sudo; ( while true; do sudo -n -v 2>/dev/null; sleep 60; done ) & KA=$!
R=$W/T/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.0
cleanup() { for m in dev/pts dev sys proc; do mountpoint -q $R/$m 2>/dev/null && sudo umount -l $R/$m; done; kill $KA 2>/dev/null; }; trap cleanup EXIT
mkdir -p $W/T/tmp; printf '[general]\nprofile = profile.x24\ntmpdir = %s\n[profile.x24]\nrepos = repo.product, repo.base\n[repo.product]\nurl = %s\n[repo.base]\nurl = %s\n' "$W/T/tmp" "$PROD" "$BASE" > $W/T/gbs.conf
T0=$(date +%s)
( cd $W/vdlinux && env -u CC -u CXX -u CFLAGS -u CXXFLAGS -u CPPFLAGS -u LDFLAGS -u MAKEFLAGS no_proxy="${no_proxy:-}${no_proxy:+,}repos.vd.sec.samsung.net" NO_PROXY="${NO_PROXY:-}${NO_PROXY:+,}repos.vd.sec.samsung.net" \
  LC_ALL=C CCACHE_DISABLE=1 TMPDIR="$W/T/tmp" gbs -c "$W/T/gbs.conf" build -A armv7l -B "$W/T/GBS-ROOT" -D "$W/build.conf" --threads 1 --fallback-to-native > "$W/T/gbs.log" 2>&1 ); RC=$?
echo "   GBS_EXIT $RC  minutes $(( ($(date +%s)-T0)/60 ))"; [ $RC = 0 ] || die "GBS failed (see $W/T/gbs.log)"
K=/home/abuild/rpmbuild/BUILD/tztv-kernel-1/linux-6.12; sudo test -d $R$K || die "no kernel tree in the build root"
DC=$(sudo ls $R$K/arch/arm/configs/ | grep -i -E '^x24ul.*perf.*defconfig$' | head -1); [ -n "$DC" ] || die "no X24UL perf defconfig"; echo "   defconfig: $DC"
UG=$(sudo awk -F: '$1=="abuild"{print $3":"$4}' $R/etc/passwd); [ -n "$UG" ] || UG=0:0
for m in proc sys dev dev/pts; do mountpoint -q $R/$m || sudo mount --bind /$m $R/$m; done
NJ=$(nproc)
run_variant() { V=$1; CFG=$2; MK=$3; E=/home/abuild/exp/$V; T1=$(date +%s)
  # pristine source (the git tree GBS built from), so no mrproper (vendor prebuilt objects stay); same defconfig and make for every variant
  sudo mkdir -p $R$E; sudo rsync -a --exclude .git $W/vdlinux/linux-6.12/ $R$E/ || return 1; sudo chown -R $UG $R$E
  # LDFLAGS lines go right before 'ifdef CONFIG_MLGO_INLINER' (active block; the relr line used by s121 sits inside ifeq CONFIG_RELR,
  # which is off on ARM32 -> that is why s121 lldO2 == lld)
  sudo chroot --userspec=$UG $R /bin/bash -c "export HOME=/home/abuild; cd $E && make -s LLVM=1 LLVM_IAS=1 $DC >/dev/null && \
    { [ -z '$CFG' ] || ./scripts/config $CFG; } && { [ -z '$MK' ] || sed -i '/^ifdef CONFIG_MLGO_INLINER\$/i $MK' Makefile; } && make -s LLVM=1 LLVM_IAS=1 olddefconfig >/dev/null && \
    make LLVM=1 LLVM_IAS=1 -k -j$NJ vmlinux modules > /tmp/s123_$V.log 2>&1; echo \$? > /tmp/s123_$V.rc"
  O=$W/out/$V; mkdir -p $O; for f in vmlinux System.map .config; do sudo test -f $R$E/$f && sudo cp $R$E/$f $O/; done
  sudo cp $R/tmp/s123_$V.log $O/make.log; sudo bash -c "cd $R$E && find . -name '*.ko' | tar cf - -T -" | (cd $O && mkdir -p ko && tar xf - -C ko); sudo chown -R $(id -u):$(id -g) $O
  echo "-- $V: make rc $(cat $R/tmp/s123_$V.rc 2>/dev/null)  minutes $(( ($(date +%s)-T1)/60 ))  vmlinux $([ -f $O/vmlinux ] && echo yes || echo NO)  .ko $(find $O/ko -name '*.ko' | wc -l)  errors $(grep -c -E ': error:|ld.lld: error' $O/make.log)"
  grep -E ': error:|ld.lld: error|undefined symbol' $O/make.log | awk '!s[$0]++' | head -8 | cut -c1-200 | sed 's/^/      /'
  echo "   .config: $(grep -E '^CONFIG_(THUMB2_KERNEL|ARM_UNWIND|UNWINDER_FRAME_POINTER|LD_DEAD_CODE_DATA_ELIMINATION|MLGO_INLINER_MODEL|LD_IS_LLD)=' $O/.config | tr '\n' ' ')"
  [ -n "$MK" ] && echo "   Makefile: $(sudo grep -n -B1 -A1 -F "$MK" $R$E/Makefile | tr '\n' ' ' | cut -c1-220)"
  sudo rm -rf "${R:?}$E"; }
echo "== B2 variants (perf config, -j$NJ)"; R0=$R$K; echo "   spec-built tree .config: $(sudo grep -E '^CONFIG_(LOCALVERSION|MLGO_INLINER_MODEL)=' $R0/.config | tr '\n' ' ')"
run_variant V0 "" ""
run_variant V1 "" 'LDFLAGS_vmlinux += -O2'
run_variant V2 "" 'LDFLAGS_vmlinux += --icf=safe --print-icf-sections'
run_variant V3 "-e LD_DEAD_CODE_DATA_ELIMINATION" ""
run_variant V4 "-e THUMB2_KERNEL -d UNWINDER_FRAME_POINTER -e UNWINDER_ARM -e ARM_UNWIND" ""
run_variant V5 "-e LD_DEAD_CODE_DATA_ELIMINATION" 'LDFLAGS_vmlinux += -O2 --icf=safe'
echo "   ICF (V2) folded sections: $(grep -c 'removing identical section' $W/out/V2/make.log)"
echo "== B3 comparison"
python3 - $W/out $(ls -1d $ROOT/gbs/s121-* | tail -1) <<'PY'
import sys, os, glob, struct, collections
O, W21 = sys.argv[1:3]; VS = [v for v in ('V0', 'V1', 'V2', 'V3', 'V4', 'V5') if os.path.exists('%s/%s/vmlinux' % (O, v))]
def elf(p):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    nm = lambda o: d[S[si][4] + o:d.index(b'\0', S[si][4] + o)].decode('latin1')
    secs = [dict(name=nm(s[0]), type=s[1], flags=s[2], size=s[5], align=s[8], off=s[4], link=s[6]) for s in S]; syms = []
    for s in secs:
        if s['type'] == 2:
            st = secs[s['link']]['off']
            for i in range(s['size'] // 16):
                a, v, sz, info, oth, shn = struct.unpack_from('<IIIBBH', d, s['off'] + i * 16); syms.append((d[st + a:d.index(b'\0', st + a)].decode('latin1') if a else '', shn))
    return secs, syms
def regions(p):
    m = {}
    for x in open(p):
        f = x.split()
        if len(f) >= 3: m[f[2]] = int(f[0], 16)
    out = collections.OrderedDict()
    for a, b, lab in (('_stext', '_etext', 'text'), ('__start_rodata', '__end_rodata', 'rodata'), ('__init_begin', '__init_end', 'init (freed)'), ('_sdata', '_edata', 'data'), ('__bss_start', '__bss_stop', 'bss'), ('_text', '_end', 'image _text.._end')):
        if a in m and b in m: out[lab] = m[b] - m[a]
    return out
def modrt(e):
    secs, syms = e; off = collections.Counter()
    for s in secs:
        if not s['flags'] & 2 or not s['size'] or s['name'] == '.data..percpu' or s['name'].startswith('.init'): continue
        t = 'x' if s['flags'] & 4 else ('a' if s['name'] in ('.data..ro_after_init', '__jump_table') else ('w' if s['flags'] & 1 else 'r'))
        al = max(s['align'], 1); off[t] = (off[t] + al - 1) // al * al + s['size']
    n = 1; b = 1
    for name, shn in syms[1:]:
        if name and 0 < shn < len(secs) and secs[shn]['flags'] & 6 == 6 and not secs[shn]['name'].startswith('.init') and not (name[0] == '$' or name.startswith('.L')): n += 1; b += len(name) + 1
    off['w'] = (off['w'] + 3) // 4 * 4 + n * 17 + b
    return sum((v + 4095) // 4096 * 4096 for v in off.values() if v), off['x']
ref = glob.glob(W21 + '/lld/vm/*perf*vmlinux')
if ref:
    a = {s['name']: s['size'] for s in elf(ref[0])[0] if s['flags'] & 2}; b = {s['name']: s['size'] for s in elf('%s/V0/vmlinux' % O)[0] if s['flags'] & 2}
    print('   sanity: V0 vs the spec-built Custom perf vmlinux (s121 lld): .text %d vs %d, .rodata %d vs %d' % (b.get('.text', 0), a.get('.text', 0), b.get('.rodata', 0), a.get('.rodata', 0)))
S = {v: {s['name']: s for s in elf('%s/%s/vmlinux' % (O, v))[0] if s['flags'] & 2} for v in VS}
names = sorted(set().union(*[set(x) for x in S.values()]), key=lambda n: -S['V0'].get(n, {'size': 0})['size'])
print('-- vmlinux allocated sections (B)'); print('   %-26s %s' % ('', ''.join('%12s' % v for v in VS)))
for n in names:
    row = [S[v].get(n, {'size': 0})['size'] for v in VS]
    if max(row) > 4096 or len(set(row)) > 1: print('   %-26s %s' % (n[:26], ''.join('%12d' % x for x in row)))
R = {v: regions('%s/%s/System.map' % (O, v)) for v in VS if os.path.exists('%s/%s/System.map' % (O, v))}
print('-- kernel memory regions from System.map (B), delta vs V0')
for lab in R.get('V0', {}):
    print('   %-26s %s' % (lab, ''.join('%12d' % R[v].get(lab, 0) for v in VS if v in R)))
    print('   %-26s %s' % ('  delta', ''.join('%+12d' % (R[v].get(lab, 0) - R['V0'][lab]) for v in VS if v in R)))
print('-- in-tree modules (perf .ko): count, loaded (page-aligned = lsmod), exec bytes')
base = None
for v in VS:
    t = x = n = 0
    for p in glob.glob('%s/%s/ko/**/*.ko' % (O, v), recursive=True):
        r, ex = modrt(elf(p)); t += r; x += ex; n += 1
    base = base or t; print('   %-4s %4d .ko  loaded %10d (%+d)  exec %10d' % (v, n, t, t - base, x))
PY
sudo rm -rf "${W:?}/T/GBS-ROOT/local/cache"
echo "S123_DONE  (build root kept in $W/T for follow-up; delete it with: sudo rm -rf $W/T/GBS-ROOT/local/BUILD-ROOTS)"
