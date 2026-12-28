#!/bin/bash
# s122 (no sudo, ~3 min): third X24UL MLGO image = Custom MLGO kernel linked with GNU ld (ld.bfd) instead of ld.lld, for the LLD vs LD
# runtime + static comparison (pair: Custom MLGO image, only the linker differs; external modules link with the kernel-devel LD too).
# Tree = s121 "bfd" tree (s119 Custom tree + top Makefile LD = $(CROSS_COMPILE)ld.bfd), built locally by s121. Gates: s121 bfd GBS 0,
# .config LD_IS_BFD + MLGO_INLINER_MODEL="custom", s119b Custom shelve exists. Then TEST-ONLY shelve + GCC-server command for
# X24UL_O2_LLVMK_CustomMLGO_BFD_obs1225_QB.txt (= the Custom manifest with only the kernel shelve line changed).
set -u
die() { echo "STOP: $*"; exit 1; }
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || die "not the LLVM Native Server"
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; C4=DEV-Toolchain-Tizen_Lite; P="p4 -c $C4"; XB=14571061; SH=14600285
VX='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSARCH/Sysarch/bsp/vdlinux'
W19=$(ls -1d $ROOT/gbs/s119-* | tail -1); W21=$(ls -1d $ROOT/gbs/s121-* | tail -1); T=$W21/bfd/vdlinux
echo "s119 $W19   s121 $W21"
[ -f $W19/custom.cl ] || die "no Custom shelve from s119b ($W19/custom.cl)"; CU=$(cat $W19/custom.cl); OF=$(cat $W19/official.cl 2>/dev/null)
[ -f $W21/bfd.cl ] && die "already shelved: $(cat $W21/bfd.cl)"
grep -q 'S121_DONE' $W21/report.txt || die "s121 not finished"
grep -q '^-- bfd: GBS_EXIT 0 ' $W21/report.txt || die "s121 bfd build did not pass"
# s121 kept only vmlinux (no .config in that output dir) -> check the bfd kernel-devel rpm and the vmlinux .comment instead
RPB=$(ls -1d $W21/bfd/T/GBS-ROOT/local/repos/*/armv7l/RPMS | head -1); XD=$W21/bfd/xdev; mkdir -p $XD
(cd $XD && rpm2cpio $(ls $RPB/tztv-kernel-devel-[0-9]*.rpm | head -1) | cpio -idmu --quiet 2>/dev/null)
for v in debug perf release; do c=$XD/usr/include/kernel_header/$v/.config
  grep -q '^CONFIG_LD_IS_BFD=y' $c && grep -q '^CONFIG_MLGO_INLINER_MODEL="custom"' $c && grep -q '^CONFIG_MLGO_REGALLOC=y' $c && grep -q '^CONFIG_MLGO=y' $c || die "bfd $v .config: LD_IS_BFD / MLGO / MODEL custom / REGALLOC"; done
echo "   bfd kernel-devel .config debug/perf/release: LD_IS_BFD=y MLGO=y MLGO_INLINER_MODEL=custom REGALLOC=y; $(grep -h '^CONFIG_LD_VERSION=' $XD/usr/include/kernel_header/perf/.config)"
echo "   kernel-devel perf Makefile LD line: $(grep -m1 -E '^LD[[:space:]]*=.*ld\.(bfd|lld)' $XD/usr/include/kernel_header/perf/Makefile)"
python3 - $W21 <<'PY' || die "vmlinux linker check"
import sys, glob, struct
W = sys.argv[1]
def comment(p):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    nm = lambda o: d[S[si][4] + o:d.index(b'\0', S[si][4] + o)].decode()
    for s in S:
        if nm(s[0]) == '.comment': return [x.decode('latin1') for x in d[s[4]:s[4] + s[5]].split(b'\0') if x]
    return []
ok = True
for V in ('lld', 'bfd'):
    for p in sorted(glob.glob('%s/%s/vm/*perf*vmlinux' % (W, V))):
        c = comment(p); lld = any('Linker: LLD' in x for x in c); print('   %s vmlinux .comment: %s' % (V, ' | '.join(c)[:200]))
        ok &= (lld if V == 'lld' else not lld)
sys.exit(0 if ok else 1)
PY
[ "$(git -C $T log -1 --format=%s)" = "s121 bfd" ] && [ -z "$(git -C $T status --porcelain | head -1)" ] || die "bfd tree HEAD / local changes"
echo "-- bfd tree vs Custom tree: $(diff -r -q -x .git $W19/custom/vdlinux $T | sed "s|$ROOT/gbs/||g" | tr '\n' ' ')"
git -C $T diff HEAD~1 | grep -E '^[-+]LD' | sed 's/^/   /'
grep -E ' bfd: | lld: ' $W21/report.txt | head -8 | sed 's/^/   /'
$P login -s >/dev/null 2>&1 || die "p4 ticket expired: p4 -c $C4 login"
SHF=$($P describe -s -S $SH | sed -n 's/^\.\.\. \(\/\/[^#]*\)#.*/\1/p'); [ "$(echo "$SHF" | wc -l)" = 28 ] || die "shelve $SH file list"
echo "$SHF" | grep -qxF "$VX/linux-6.12/Makefile" || die "Makefile not in $SH"
[ "$($P opened "$VX/..." 2>/dev/null | wc -l)" = 0 ] || die "files under vdlinux opened in $C4"
printf 'vdlinux_x24ul\t%s\n' "$VX" > $W21/view.tsv; python3 $ROOT/bin/p4cl.py view $C4 $W21/view.tsv >/dev/null || die view
printf 'TEST-ONLY: X24UL vdlinux @%s: LLVM kernel, MLGO "custom", GNU ld (ld.bfd)\n\nTEST-ONLY s121/s122 (12-28): identical to the Custom MLGO shelve %s (shelve %s content + MLGO model selection) except the top Makefile: LD = $(CROSS_COMPILE)ld.bfd instead of ld.lld under LLVM=1. Compiler (clang 22.1.8), integrated assembler, MLGO model and all flags unchanged; vmlinux and external modules (kernel-devel) are linked with GNU ld. For the ld.lld vs GNU ld runtime/static comparison. Built locally on tizen-10.0-base-dev-llvm 20261225.1.\n' $XB $CU $SH > $W21/bfd.desc
c=$(python3 $ROOT/bin/p4cl.py new $C4 $W21/bfd.desc | tail -1); [ -n "$c" ] && [ -z "${c//[0-9]/}" ] || die "CL creation: $c"
for dp in $SHF; do rel=${dp#"$VX/"}; lp=$($P -ztag where "$dp" | sed -n 's/^\.\.\. path //p' | head -1)
  if $P files "$dp@$XB" >/dev/null 2>&1; then $P sync -q "$dp@$XB" >/dev/null 2>&1; $P edit -c $c "$dp" >/dev/null || die "edit $rel"; chmod u+w "$lp"; else mkdir -p "$(dirname "$lp")"; fi
  cp "$T/$rel" "$lp" || die "copy $rel"; $P files "$dp@$XB" >/dev/null 2>&1 || $P add -c $c "$dp" >/dev/null || die "add $rel"; done
$P shelve -c $c >/dev/null || die "shelve $c"; $P revert -k -c $c //... >/dev/null 2>&1
bad=0; for dp in $SHF; do rel=${dp#"$VX/"}; [ "$($P print -q "$dp@=$c" | md5sum | cut -c1-32)" = "$(md5sum < $T/$rel | cut -c1-32)" ] || { bad=1; echo "   MISMATCH $rel"; }; done
[ $bad = 0 ] || die "shelve $c content"; echo $c > $W21/bfd.cl
nd=0; for dp in $SHF; do [ "$($P print -q "$dp@=$c" | md5sum)" = "$($P print -q "$dp@=$CU" | md5sum)" ] || { nd=$((nd+1)); echo "   differs from Custom $CU: ${dp#"$VX/"}"; }; done
echo "== bfd shelve $c: 28 files, md5 OK, files different from Custom $CU: $nd (expect 1: linux-6.12/Makefile)"; [ $nd = 1 ] || die "unexpected difference to $CU"
echo "== GCC server: create the third QB manifest (then submit it)"
cat <<GCC
[ "\$(hostname)" = riscv-Alienware-Aurora-R16 ] || { echo "STOP: not the GCC server"; false; } && python3 - <<'PY'
import os, re, sys, hashlib
D = '/home1/chengkai/vd_tree/qb_manifest'; S = os.path.join(D, 'X24UL_O2_LLVMK_CustomMLGO_obs1225_QB.txt'); N = os.path.join(D, 'X24UL_O2_LLVMK_CustomMLGO_BFD_obs1225_QB.txt')
if os.path.exists(N): sys.exit('STOP: %s exists' % N)
s = open(S).read(); L = s.split('\n'); k = [i for i, l in enumerate(L) if l.strip().endswith('vdlinux/...@$CU')]
if len(k) != 1: sys.exit('STOP: %d lines with vdlinux/...@$CU in %s' % (len(k), S))
L[k[0]] = L[k[0]].replace('vdlinux/...@$CU', 'vdlinux/...@$c'); n = '\n'.join(L)
dep = lambda t: [l for l in t.split('\n') if re.search(r'/\.\.\.@', l)]; a, b = dep(s), dep(n)
if len(a) != len(b) or sum(x != y for x, y in zip(a, b)) != 1: sys.exit('STOP: depot lines changed unexpectedly')
open(N, 'w').write(n)
print('%s: from %s (md5 %s), kernel shelve $CU -> $c; depot %d, md5(depot) %s, md5(file) %s' % (os.path.basename(N), os.path.basename(S), hashlib.md5(s.encode()).hexdigest(), len(b),
      hashlib.md5(''.join(x + '\n' for x in b).encode()).hexdigest(), hashlib.md5(n.encode()).hexdigest()))
print('   grep: ' + ' | '.join(l.strip() for l in L if 'tizen-10.0-base-dev-llvm' in l or 'vdlinux/...@' in l))
PY
GCC
echo "S122_DONE  custom $CU  official $OF  custom+bfd $c"
