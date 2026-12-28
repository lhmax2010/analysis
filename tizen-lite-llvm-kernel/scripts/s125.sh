#!/bin/bash
# s125 (sudo, ~80 min, unattended; local only, nothing shelved): ld.lld optimisation variants of the Custom MLGO kernel, built the proven
# way (full GBS of the spec, like s121; a manual in-root make does not reproduce the spec's build - s124 V0 failed in init/main.c etc.).
# Base = s119 Custom tree (= shelve 14604996). Variants (perf/debug/release all built by the spec):
#   L1 vmlinux string tail merging: LDFLAGS_vmlinux += -O2
#   L2 L1 + modules string tail merging: LDFLAGS_MODULE += -O2 (in-tree .ko, and external modules via kernel-devel)
#   L3 L2 + --icf=safe (vmlinux)          L4 L2 + CONFIG_LD_DEAD_CODE_DATA_ELIMINATION
#   L5 L2 + --icf=safe + DEAD_CODE        T1 Thumb-2 kernel (ARM unwinder, no frame pointer), info only
# Reference (already built by s121, same tree): lld = image A kernel, bfd = image C kernel.
set -u
die() { echo "STOP: $*"; exit 1; }
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || die "not the LLVM Native Server"
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; C4=DEV-Toolchain-Tizen_Lite; P="p4 -c $C4"
BCP='//SHARED/PLATFORM_LICENSE/REL_BUILD_CONFIG/TV/26_Tizen_Lite_Prj/DEV/Trunk_2027_MP/1GB_UHD/TIZEN_X24UL_build.conf@14565651'
PROD=http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/repos/product/armv7l/packages/
BASE=http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261225.1/repos/base/armv7l/packages/
W19=$(ls -1d $ROOT/gbs/s119-* | tail -1); S0=$W19/custom/vdlinux; W21=$(ls -1d $ROOT/gbs/s121-* | tail -1); W23=$(ls -1d $ROOT/gbs/s123-* | tail -1)
[ "$(git -C $S0 log -1 --format=%s 2>/dev/null)" = "s119 custom selector" ] || die "no s119 custom tree"
W=$ROOT/gbs/s125-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p $W || die "work dir"; exec > >(tee "$W/report.txt") 2>&1; echo "W $W"
echo "== 0 s124 V0 real error (in-root make), for the record"; grep -n -i -E 'error|fatal' $W23/out/V0/make.log 2>/dev/null | grep -v -E '^\S+:\s*make\[|Error [0-9]' | head -8 | cut -c1-220 | sed 's/^/   /'
echo "   spec make lines: $(grep -h -n -E '^[^#]*make .*(LLVM|O=|defconfig|KCFLAGS|ARCH)' $S0/packaging/*.spec 2>/dev/null | head -4 | cut -c1-160 | tr '\n' '|')"
sudo rm -rf --one-file-system "${W23:?}/T/GBS-ROOT/local/BUILD-ROOTS" "${W23:?}/T/GBS-ROOT/local/cache" 2>/dev/null; echo "   s123 build root removed"
AV=$(df -Pk "$W" | awk 'NR==2{print $4}'); echo "free $((AV/1024/1024)) GB"; [ "$AV" -gt 73400320 ] || die "need > 70 GB free"
$P login -s >/dev/null 2>&1 || die "p4 ticket expired"; $P print -q "$BCP" > $W/build.conf; [ -s $W/build.conf ] || die build.conf
G="git -c core.hooksPath=/dev/null -c commit.gpgsign=false -c user.name=s125 -c user.email=s125@localhost"
echo "== 1 variant trees"
mk() { V=$1; LD1=$2; CF=$3; $G clone -q $S0 $W/$V/vdlinux || die clone
  python3 - $W/$V/vdlinux/linux-6.12 "$LD1" "$CF" <<'PY' || die "patch $V"
import sys, glob
K, ld, cf = sys.argv[1:4]
if ld:
    p = K + '/Makefile'; L = open(p).read().split('\n'); i = [k for k, x in enumerate(L) if x == 'ifdef CONFIG_MLGO_INLINER']
    if len(i) != 1: sys.exit('Makefile anchor: %d' % len(i))
    L[i[0]:i[0]] = [x.strip() for x in ld.split(';') if x.strip()]; open(p, 'w').write('\n'.join(L))
if cf:
    n = 0
    for v in ('debug', 'perf', 'release'):
        p = '%s/arch/arm/configs/X24UL_%s_defconfig' % (K, v); L = open(p).read().split('\n'); i = [k for k, x in enumerate(L) if x == 'CONFIG_MLGO=y']
        if len(i) != 1: sys.exit('%s: CONFIG_MLGO=y lines %d' % (p, len(i)))
        L[i[0] + 1:i[0] + 1] = [x.strip() for x in cf.split(';') if x.strip()]; open(p, 'w').write('\n'.join(L)); n += 1
print('   patched: Makefile %s | defconfigs %s' % (ld or '-', (cf or '-') + (' (x3)' if cf else '')))
PY
  ( cd $W/$V/vdlinux && $G add -A . && $G commit -q -m "s125 $V" ) || die "commit $V"; }
O2V='LDFLAGS_vmlinux += -O2'; O2M='LDFLAGS_MODULE += -O2'; ICF='LDFLAGS_vmlinux += --icf=safe'; DCE='CONFIG_LD_DEAD_CODE_DATA_ELIMINATION=y'
T2='CONFIG_THUMB2_KERNEL=y;CONFIG_ARM_UNWIND=y;CONFIG_UNWINDER_ARM=y;# CONFIG_UNWINDER_FRAME_POINTER is not set;# CONFIG_FRAME_POINTER is not set'
mk L1 "$O2V" ""; mk L2 "$O2V;$O2M" ""; mk L3 "$O2V;$O2M;$ICF" ""; mk L4 "$O2V;$O2M" "$DCE"; mk L5 "$O2V;$O2M;$ICF" "$DCE"; mk T1 "" "$T2"
sudo -v || die sudo; ( while true; do sudo -n -v 2>/dev/null; sleep 60; done ) & KA=$!; trap 'kill $KA 2>/dev/null' EXIT
gbsrun() { V=$1; B=$W/$V/T; mkdir -p $B/tmp
  printf '[general]\nprofile = profile.x24\ntmpdir = %s\n[profile.x24]\nrepos = repo.product, repo.base\n[repo.product]\nurl = %s\n[repo.base]\nurl = %s\n' "$B/tmp" "$PROD" "$BASE" > $B/gbs.conf
  ( cd $W/$V/vdlinux && env -u CC -u CXX -u CFLAGS -u CXXFLAGS -u CPPFLAGS -u LDFLAGS -u MAKEFLAGS no_proxy="${no_proxy:-}${no_proxy:+,}repos.vd.sec.samsung.net" NO_PROXY="${NO_PROXY:-}${NO_PROXY:+,}repos.vd.sec.samsung.net" \
    LC_ALL=C CCACHE_DISABLE=1 TMPDIR="$B/tmp" gbs -c "$B/gbs.conf" build -A armv7l -B "$B/GBS-ROOT" -D "$W/build.conf" --threads 1 --fallback-to-native > "$B/gbs.log" 2>&1; echo $? > $B/rc ); }
collect() { V=$1; B=$W/$V/T; R=$B/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.0; LG=$(ls -1d $B/GBS-ROOT/local/repos/*/armv7l/logs 2>/dev/null | head -1)
  echo "-- $V: GBS_EXIT $(cat $B/rc)  success: $(ls $LG/success 2>/dev/null | tr '\n' ' ') fail: $(ls $LG/fail 2>/dev/null | tr '\n' ' ')"
  if [ "$(cat $B/rc)" != 0 ]; then for lf in $LG/fail/*/log.txt; do sed -E 's/^\[ *[0-9.]+s\] ?//' $lf | grep -E 'error|Error [0-9]+' | awk '!s[$0]++' | head -12 | cut -c1-200 | sed 's/^/      /'; done
  else mkdir -p $W/$V/vm; for f in $(sudo find $R/home/abuild/rpmbuild/BUILD -maxdepth 7 -type f -name vmlinux 2>/dev/null); do sudo cp $f $W/$V/vm/$(echo ${f#$R/home/abuild/rpmbuild/BUILD/} | tr '/' '_'); done
    RP=$(ls -1d $B/GBS-ROOT/local/repos/*/armv7l/RPMS | head -1); X=$W/$V/x; mkdir -p $X
    for r in $RP/tztv-kernel-perf-[0-9]*.rpm $RP/tztv-kernel-devel-[0-9]*.rpm; do (cd $X && rpm2cpio $r | cpio -idmu --quiet 2>/dev/null); done; sudo chown -R $(id -u):$(id -g) $W/$V/vm
    echo "   perf .config: $(grep -E '^CONFIG_(LD_DEAD_CODE_DATA_ELIMINATION|THUMB2_KERNEL|ARM_UNWIND|FRAME_POINTER|MLGO_INLINER_MODEL|CC_OPTIMIZE_FOR_PERFORMANCE|LD_IS_LLD)=' $X/usr/include/kernel_header/perf/.config | tr '\n' ' ')"
    echo "   kernel-devel Makefile: $(grep -n -E '^LDFLAGS_(vmlinux|MODULE) \+= (-O2|--icf)' $X/usr/include/kernel_header/perf/Makefile | tr '\n' ' ')"; fi
  sudo rm -rf --one-file-system "${B:?}/GBS-ROOT/local/BUILD-ROOTS" "${B:?}/GBS-ROOT/local/cache"; }
echo "== 2 GBS, 3 at a time"; T0=$(date +%s)
for grp in "L1 L2 L3" "L4 L5 T1"; do PIDS=; for V in $grp; do gbsrun $V & PIDS="$PIDS $!"; sleep 20; done; wait $PIDS; for V in $grp; do collect $V; done; echo "   ($grp) done at minute $(( ($(date +%s)-T0)/60 ))"; done
echo "== 3 comparison (perf)"
python3 - $W $W21 <<'PY'
import sys, os, glob, struct, collections, zlib
W, W21 = sys.argv[1:3]
SRC = [('lld (A)', W21 + '/lld'), ('bfd (C)', W21 + '/bfd')] + [(v, '%s/%s' % (W, v)) for v in ('L1', 'L2', 'L3', 'L4', 'L5', 'T1')]
def elf(p):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    nm = lambda b, o: d[b + o:d.index(b'\0', b + o)].decode('latin1')
    secs = [dict(name=nm(S[si][4], s[0]), type=s[1], flags=s[2], addr=s[3], off=s[4], size=s[5], align=s[8], link=s[6]) for s in S]; syms = {}; sl = []
    for s in secs:
        if s['type'] == 2:
            st = secs[s['link']]['off']
            for i in range(s['size'] // 16):
                a, v, sz, info, oth, shn = struct.unpack_from('<IIIBBH', d, s['off'] + i * 16); name = nm(st, a) if a else ''; syms[name] = v; sl.append((name, shn))
    return d, secs, syms, sl
def regions(sy):
    out = collections.OrderedDict()
    for a, b, lab in (('_stext', '_etext', 'text'), ('__start_rodata', '__end_rodata', 'rodata'), ('__init_begin', '__init_end', 'init (freed)'), ('_sdata', '_edata', 'data'), ('__bss_start', '__bss_stop', 'bss'), ('_text', '_end', 'image _text.._end')):
        if a in sy and b in sy: out[lab] = sy[b] - sy[a]
    return out
def modrt(e):
    d, secs, sy, sl = e; off = collections.Counter()
    for s in secs:
        if not s['flags'] & 2 or not s['size'] or s['name'] == '.data..percpu' or s['name'].startswith('.init'): continue
        t = 'x' if s['flags'] & 4 else ('a' if s['name'] in ('.data..ro_after_init', '__jump_table') else ('w' if s['flags'] & 1 else 'r'))
        al = max(s['align'], 1); off[t] = (off[t] + al - 1) // al * al + s['size']
    n = 1; b = 1
    for name, shn in sl[1:]:
        if name and 0 < shn < len(secs) and secs[shn]['flags'] & 6 == 6 and not secs[shn]['name'].startswith('.init') and not (name[0] == '$' or name.startswith('.L')): n += 1; b += len(name) + 1
    off['w'] = (off['w'] + 3) // 4 * 4 + n * 17 + b
    return sum((v + 4095) // 4096 * 4096 for v in off.values() if v)
R = {}
for lab, d in SRC:
    v = sorted(glob.glob(d + '/vm/*perf*vmlinux'))
    if not v: print('   %s: no perf vmlinux' % lab); continue
    e = elf(v[0]); secs = {s['name']: s['size'] for s in e[1] if s['flags'] & 2}
    prog = sum(s['size'] for s in e[1] if s['flags'] & 2 and s['type'] == 1); gz = sum(len(zlib.compress(e[0][s['off']:s['off'] + s['size']], 9)) for s in e[1] if s['flags'] & 2 and s['type'] == 1 and s['size'])
    im = {os.path.basename(p): os.path.getsize(p) for p in glob.glob(d + '/x/perf/*Image')}
    kos = glob.glob(d + '/x/**/*.ko', recursive=True); mt = sum(modrt(elf(p)) for p in kos)
    R[lab] = dict(text=secs.get('.text', 0), rodata=secs.get('.rodata', 0), ksym=secs.get('__ksymtab_strings', 0), data=secs.get('.data', 0), prog=prog, gz=gz,
                  uimg=im.get('uImage', 0), zimg=im.get('zImage', 0), nko=len(kos), mods=mt, reg=regions(e[2]))
cols = [l for l, _ in SRC if l in R]; b = R.get('lld (A)')
print('   %-26s %s' % ('', ''.join('%13s' % c for c in cols)))
for k, lab in (('text', '.text'), ('rodata', '.rodata'), ('ksym', '__ksymtab_strings'), ('data', '.data'), ('prog', 'vmlinux loaded (PROGBITS)'), ('gz', 'gzip-9 (zImage payload)'),
               ('uimg', 'perf uImage'), ('zimg', 'perf zImage'), ('nko', 'in-tree .ko'), ('mods', 'in-tree .ko loaded (pages)')):
    print('   %-26s %s' % (lab, ''.join('%13d' % R[c][k] for c in cols)))
    if b and k not in ('nko',): print('   %-26s %s' % ('  vs lld (A)', ''.join('%+13d' % (R[c][k] - b[k]) for c in cols)))
print('-- kernel memory regions (ELF symbols), vs lld (A)')
for lab in (b or {}).get('reg', {}):
    print('   %-26s %s' % (lab, ''.join('%+13d' % (R[c]['reg'].get(lab, 0) - b['reg'][lab]) for c in cols)))
PY
echo "S125_DONE"
