#!/bin/bash
# s121 (sudo, ~45 min; local only, nothing shelved): linker-only comparison for HQ's question "why ld.lld?".
# Same tree as the Custom MLGO kernel of s119 (vdlinux @14571061 + 14600285 + selector), same clang 22.1.8 + MLGO (OBS 1225.1), linked with
#   lld   : as shelved (LLVM=1 -> ld.lld)
#   bfd   : top Makefile LD = $(CROSS_COMPILE)ld.bfd (GNU ld of the base; compiler, assembler, flags unchanged)
#   lldO2 : ld.lld + LDFLAGS_vmlinux += -O2 (lld string tail merging, which GNU ld does by default)
# Keeps vmlinux / System.map / .config of every variant (perf, debug, release) and compares ELF sections, symbols, images, in-tree modules.
set -u
die() { echo "STOP: $*"; exit 1; }
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || die "not the LLVM Native Server"
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; C4=DEV-Toolchain-Tizen_Lite; P="p4 -c $C4"
BCP='//SHARED/PLATFORM_LICENSE/REL_BUILD_CONFIG/TV/26_Tizen_Lite_Prj/DEV/Trunk_2027_MP/1GB_UHD/TIZEN_X24UL_build.conf@14565651'
PROD=http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/repos/product/armv7l/packages/
BASE=http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261225.1/repos/base/armv7l/packages/
W19=$(ls -1d $ROOT/gbs/s119-* | tail -1); S0=$W19/custom/vdlinux
[ "$(git -C $S0 log -1 --format=%s 2>/dev/null)" = "s119 custom selector" ] || die "no s119 custom tree (run s119 first)"
W=$ROOT/gbs/s121-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p $W || die "work dir"; exec > >(tee "$W/report.txt") 2>&1; echo "W $W  tree $S0"
AV=$(df -Pk "$W" | awk 'NR==2{print $4}'); echo "free $((AV/1024/1024)) GB"; [ "$AV" -gt 52428800 ] || die "need > 50 GB free"
$P login -s >/dev/null 2>&1 || die "p4 ticket expired"; $P print -q "$BCP" > $W/build.conf; [ -s $W/build.conf ] || die build.conf
G="git -c core.hooksPath=/dev/null -c commit.gpgsign=false -c user.name=s121 -c user.email=s121@localhost"
echo "== 1 variants"
for V in lld bfd lldO2; do $G clone -q $S0 $W/$V/vdlinux || die clone
  python3 - $W/$V/vdlinux/linux-6.12/Makefile $V <<'PY' || die "patch $V"
import sys, re
p, V = sys.argv[1:3]; L = open(p).read().split('\n')
if V == 'bfd':
    i = [k for k, x in enumerate(L) if re.match(r'^LD\s*=\s*\$\(LLVM_PREFIX\)ld\.lld\$\(LLVM_SUFFIX\)', x)]
    if len(i) != 1: sys.exit('LD ld.lld lines: %d' % len(i))
    L[i[0]] = 'LD\t\t= $(CROSS_COMPILE)ld.bfd'
if V == 'lldO2':
    i = [k for k, x in enumerate(L) if re.match(r'^LDFLAGS_vmlinux\s*\+=\s*\$\(call ld-option,--pack-dyn-relocs=relr', x)]
    if len(i) != 1: sys.exit('LDFLAGS_vmlinux relr lines: %d' % len(i))
    L.insert(i[0] + 1, 'LDFLAGS_vmlinux\t+= -O2')
open(p, 'w').write('\n'.join(L)); print('   %s: %s' % (V, 'unchanged' if V == 'lld' else 'Makefile patched'))
PY
  ( cd $W/$V/vdlinux && $G add -A . && { $G diff --cached --quiet || $G commit -q -m "s121 $V"; } ) || die commit; done
sudo -v || die sudo; ( while true; do sudo -n -v 2>/dev/null; sleep 60; done ) & KA=$!; trap 'kill $KA 2>/dev/null' EXIT
echo "== 2 GBS x3 in parallel (OBS 1225.1)"; T0=$(date +%s); PIDS=
for V in lld bfd lldO2; do B=$W/$V/T; mkdir -p $B/tmp
  printf '[general]\nprofile = profile.x24\ntmpdir = %s\n[profile.x24]\nrepos = repo.product, repo.base\n[repo.product]\nurl = %s\n[repo.base]\nurl = %s\n' "$B/tmp" "$PROD" "$BASE" > $B/gbs.conf
  ( cd $W/$V/vdlinux && env -u CC -u CXX -u CFLAGS -u CXXFLAGS -u CPPFLAGS -u LDFLAGS -u MAKEFLAGS \
    no_proxy="${no_proxy:-}${no_proxy:+,}repos.vd.sec.samsung.net" NO_PROXY="${NO_PROXY:-}${NO_PROXY:+,}repos.vd.sec.samsung.net" \
    LC_ALL=C CCACHE_DISABLE=1 TMPDIR="$B/tmp" gbs -c "$B/gbs.conf" build -A armv7l -B "$B/GBS-ROOT" -D "$W/build.conf" --threads 1 --fallback-to-native > "$B/gbs.log" 2>&1; echo $? > $B/rc ) &
  PIDS="$PIDS $!"; sleep 20; done; wait $PIDS; echo "   minutes $(( ($(date +%s)-T0)/60 ))"
for V in lld bfd lldO2; do B=$W/$V/T; R=$B/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.0; LG=$(ls -1d $B/GBS-ROOT/local/repos/*/armv7l/logs | head -1)
  echo "-- $V: GBS_EXIT $(cat $B/rc)  success: $(ls $LG/success 2>/dev/null | tr '\n' ' ') fail: $(ls $LG/fail 2>/dev/null | tr '\n' ' ')"
  [ "$(cat $B/rc)" = 0 ] || { for lf in $LG/fail/*/log.txt; do sed -E 's/^\[ *[0-9.]+s\] ?//' $lf | grep -E 'error|Error [0-9]+' | awk '!s[$0]++' | head -15 | cut -c1-200 | sed 's/^/      /'; done; continue; }
  mkdir -p $W/$V/vm
  for f in $(sudo find $R/home/abuild/rpmbuild/BUILD -maxdepth 4 -type f \( -name vmlinux -o -name System.map -o -name .config \) 2>/dev/null); do
    d=$(echo ${f#$R/home/abuild/rpmbuild/BUILD/} | tr '/' '_'); sudo cp $f $W/$V/vm/$d; done
  sudo chown -R $(id -u):$(id -g) $W/$V/vm; echo "   kept: $(ls $W/$V/vm | tr '\n' ' ' | cut -c1-400)"
  RP=$(ls -1d $B/GBS-ROOT/local/repos/*/armv7l/RPMS | head -1); X=$W/$V/x; mkdir -p $X; for r in $RP/tztv-kernel-perf-[0-9]*.rpm; do (cd $X && rpm2cpio $r | cpio -idmu --quiet 2>/dev/null); done
  sudo rm -rf "${B:?}/GBS-ROOT/local/BUILD-ROOTS" "${B:?}/GBS-ROOT/local/cache"; done
echo "== 3 comparison"
python3 - $W <<'PY'
import sys, os, re, glob, struct, collections
W = sys.argv[1]; VS = ['lld', 'bfd', 'lldO2']
def elf(p):
    d = open(p, 'rb').read()
    if d[:4] != b'\x7fELF': return None
    so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    nm = lambda b, o: d[b + o:d.index(b'\0', b + o)].decode('latin1')
    return [dict(name=nm(S[si][4], s[0]), type=s[1], flags=s[2], addr=s[3], size=s[5]) for s in S]
vm = {}
for V in VS:
    for p in glob.glob('%s/%s/vm/*vmlinux' % (W, V)):
        key = os.path.basename(p)[:-len('vmlinux')].strip('_'); vm.setdefault(key, {})[V] = p
print('   vmlinux builds: %s' % {k: sorted(v) for k, v in vm.items()})
for key in sorted(vm):
    v = vm[key]
    if len(v) < 2: continue
    cf = open(v[VS[0]][:-len('vmlinux')] + '.config').read() if os.path.exists(v[VS[0]][:-len('vmlinux')] + '.config') else ''
    for V in v:
        c = open(v[V][:-len('vmlinux')] + '.config').read() if os.path.exists(v[V][:-len('vmlinux')] + '.config') else ''
        print('   %s %s: %s' % (key, V, ' '.join(re.findall(r'^(CONFIG_(?:LD_IS_\w+|LD_VERSION|LLD_VERSION|MLGO_INLINER_MODEL|LOCALVERSION)=.*)$', c, re.M))[:200]))
    S = {V: {s['name']: s for s in elf(v[V]) if s['flags'] & 2} for V in v}
    names = sorted(set().union(*[set(x) for x in S.values()]), key=lambda n: -max(S[V].get(n, {'size': 0})['size'] for V in S))
    print('-- %s: allocated sections (B)   %s' % (key, '   '.join('%12s' % V for V in VS if V in S)))
    tot = collections.Counter()
    for n in names:
        row = [S[V].get(n, {'size': 0})['size'] for V in VS if V in S]
        for V in VS:
            if V in S: tot[V] += S[V].get(n, {'size': 0})['size'] if S[V].get(n, {'type': 0})['type'] != 8 else 0
        if max(row) > 2048 or len(set(row)) > 1: print('   %-30s %s' % (n[:30], ' '.join('%12d' % x for x in row)))
    print('   %-30s %s   (PROGBITS only)' % ('TOTAL loaded', ' '.join('%12d' % tot[V] for V in VS if V in S)))
    sm = {V: v[V][:-len('vmlinux')] + 'System.map' for V in v}
    def regions(p):
        m = {}
        for x in open(p):
            a, t, n = x.split()[:3]; m[n] = int(a, 16)
        out = {}
        for a, b, lab in (('_stext', '_etext', 'text'), ('__start_rodata', '__end_rodata', 'rodata'), ('__init_begin', '__init_end', 'init'), ('_sdata', '_edata', 'data'),
                          ('__bss_start', '__bss_stop', 'bss'), ('_text', '_end', 'whole image _text.._end')):
            if a in m and b in m: out[lab] = m[b] - m[a]
        return out
    if all(os.path.exists(p) for p in sm.values()):
        R = {V: regions(sm[V]) for V in sm}
        print('-- %s: kernel regions from System.map (B, = boot "Memory:" line inputs)' % key)
        for lab in R[VS[0]]: print('   %-30s %s' % (lab, ' '.join('%12d' % R[V].get(lab, 0) for V in VS if V in R)))
for V in VS:
    im = {os.path.basename(p): os.path.getsize(p) for p in glob.glob('%s/%s/x/perf/*Image' % (W, V))}; t = a = n = 0
    for p in glob.glob('%s/%s/x/**/*.ko' % (W, V), recursive=True):
        S = elf(p)
        if not S: continue
        n += 1; t += sum(s['size'] for s in S if s['flags'] & 4); a += sum(s['size'] for s in S if s['flags'] & 2 and s['type'] != 8 and not s['name'].startswith('.init'))
    print('   %-6s perf uImage %10s zImage %10s | in-tree .ko %d: exec %d B, loaded (non-init) %d B' % (V, im.get('uImage', '-'), im.get('zImage', '-'), n, t, a))
PY
echo "S121_DONE"
