[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && cat > /tmp/s127.sh <<'EOF'
#!/bin/bash
# s127 (no sudo, ~5 min): images D (= s125 L4: A + ld.lld -O2 for vmlinux and modules + CONFIG_LD_DEAD_CODE_DATA_ELIMINATION) and
# E (= s125 L2: A + ld.lld -O2 only). Both trees were built OK by s125 (GBS_EXIT 0). Steps:
#  1 static safety check of L4 (DCE) vs A on the kept vmlinux + in-tree .ko: no lost ALLOC section, exports equal, no lost
#    initcall/setup/param/table symbol, every in-tree .ko undefined symbol resolvable -> DCE_OK
#  2 TEST-ONLY shelves: E always, D only if DCE_OK; content md5-checked against the s125 trees
#  3 prints the GCC-server command that writes the D / E manifests (= A manifest, only the vdlinux shelve line changed)
set -u
die() { echo "S127_STOP: $*"; exit 1; }
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; C4=DEV-Toolchain-Tizen_Lite; P="p4 -c $C4"; XB=14571061; SH=14600285; CU=14604996
VX='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSARCH/Sysarch/bsp/vdlinux'
W19=$(ls -1d $ROOT/gbs/s119-* | tail -1); S0=$W19/custom/vdlinux; W21=$(ls -1d $ROOT/gbs/s121-* | tail -1); W25=$(ls -1d $ROOT/gbs/s125-* | tail -1)
W=$ROOT/gbs/s127-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p $W || die "work dir"; exec > >(tee "$W/report.txt") 2>&1
echo "W $W   s125 $W25   s121 $W21"
grep -q S125_DONE $W25/report.txt || die "s125 not finished"
for V in L2 L4; do grep -q "^-- $V: GBS_EXIT 0 " $W25/report.txt || die "s125 $V did not build"; done
echo "== 0 trees: s125 L2 / L4 vs the A tree (s119 custom = shelve $CU)"
for V in L2 L4; do T=$W25/$V/vdlinux; [ -z "$(git -C $T status --porcelain | head -1)" ] || die "$V tree has local changes"
  echo "   $V changed files: $(diff -r -q -x .git $S0 $T | sed "s|$W25/$V/vdlinux/||; s|$S0/||" | tr '\n' ' ')"
  git -C $T diff HEAD~1 | grep -E '^\+[^+]' | sed "s/^/      $V /"; done
echo "== 1 static safety check of DCE (L4) vs A"
/usr/bin/python3 - $W21/lld $W25/L4 $W25/L2 <<'PY'; DCE_RC=$?
import glob, os, re, struct, sys
A, D, B = sys.argv[1:4]
def elf(p):
    d = open(p, 'rb').read()
    if d[:4] != b'\x7fELF' or d[4] != 1: raise SystemExit('not ELF32: %s' % p)
    so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e)
    S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    nm = lambda t, o: d[t + o:d.index(b'\0', t + o)].decode('latin1')
    sec = [(nm(S[si][4], s[0]), s) for s in S]
    syms = []
    for i, (name, s) in enumerate(sec):
        if s[1] != 2: continue                      # SHT_SYMTAB
        st = S[s[6]][4]
        for k in range(s[5] // 16):
            nmo, val, sz, info, oth, shn = struct.unpack_from('<IIIBBH', d, s[4] + k * 16)
            syms.append((nm(st, nmo), val, sz, info & 15, info >> 4, shn))
    return d, sec, syms
def exports(d, sec):
    for name, s in sec:
        if name == '__ksymtab_strings': return set(x.decode('latin1') for x in d[s[4]:s[4] + s[5]].split(b'\0') if x)
    return set()
bad = 0
pairs = []
for pa in sorted(glob.glob(A + '/vm/*vmlinux')):
    tag = re.sub(r'.*/', '', pa); pd = os.path.join(D, 'vm', tag)
    if os.path.exists(pd): pairs.append((tag, pa, pd))
if not pairs: raise SystemExit('no vmlinux pairs')
for tag, pa, pd in pairs:
    da, sa, ya = elf(pa); dd, sd, yd = elf(pd)
    al = lambda sec: {n: s[5] for n, s in sec if s[2] & 2 and s[5] > 0}      # SHF_ALLOC, size > 0
    xa, xd = al(sa), al(sd)
    lost = sorted(set(xa) - set(xd)); new = sorted(set(xd) - set(xa))
    print('-- %s' % tag[-60:])
    print('   ALLOC sections: A %d, DCE %d; lost %s; new %s' % (len(xa), len(xd), lost or 'none', new or 'none'))
    bad += len(lost)
    ch = sorted(((xd.get(k, 0) - v, k) for k, v in xa.items() if xd.get(k, 0) != v))
    print('   size changes: ' + ', '.join('%s %+d' % (k, dlt) for dlt, k in ch[:12]))
    ea, ed = exports(da, sa), exports(dd, sd)
    print('   exported symbol names: A %d, DCE %d, lost %d %s' % (len(ea), len(ed), len(ea - ed), sorted(ea - ed)[:10]))
    bad += len(ea - ed)
    na = {(n, t) for n, v, z, t, b, s in ya if n and s and b in (0, 1, 2)}; nd = {(n, t) for n, v, z, t, b, s in yd if n and s and b in (0, 1, 2)}
    gone = na - nd; sz = {(n, t): z for n, v, z, t, b, s in ya}
    crit = sorted(n for n, t in gone if re.match(r'(__initcall|__setup_|__param_|__kstrtab|__ksymtab|__exitcall|__con_initcall|__earlycon|__of_table|__clk_of_table|__irqchip_of_table|__timer_of_table|__reservedmem_of_table|__cpu_method_of_table|__dtb_|__kcrctab|__UNIQUE_ID_|__mod_|__tracepoint_|__event_|__bpf_|__syscall_meta|_note_)', n))
    f = sorted(((sz[x], x[0]) for x in gone if x[1] == 2), reverse=True); o = sorted(((sz[x], x[0]) for x in gone if x[1] == 1), reverse=True)
    print('   symbols only in A: %d functions (%d B), %d objects (%d B); table/initcall-type among them: %d %s' % (len(f), sum(z for z, _ in f), len(o), sum(z for z, _ in o), len(crit), crit[:10]))
    print('   largest removed functions: ' + ', '.join('%s %d' % (n, z) for z, n in f[:12]))
    print('   largest removed objects:   ' + ', '.join('%s %d' % (n, z) for z, n in o[:8]))
    bad += len(crit)
# in-tree modules: an undefined symbol must resolve against the vmlinux exports or another in-tree module. Baseline = L2 build
# (same exports as A, only string merging differs); only symbols unresolved in DCE but resolved in L2 count.
def unres(R):
    kos = glob.glob(R + '/x/lib/modules/*/**/*.ko', recursive=True)
    vm = sorted(glob.glob(R + '/vm/*perf*vmlinux'))
    ex = exports(*elf(vm[0])[:2]) if vm else set(); mex, und = set(), {}
    for k in kos:
        dk, sk, yk = elf(k); mex |= exports(dk, sk)
        und[os.path.relpath(k, R + '/x')] = {n for n, v, z, t, b, s in yk if n and s == 0 and b in (1, 2)}
    return len(kos), {k: u - ex - mex for k, u in und.items()}
nb, ub = unres(B); nd_, ud = unres(D)
miss = {k: sorted(u - ub.get(k, set())) for k, u in ud.items() if u - ub.get(k, set())}
print('-- in-tree .ko: DCE %d modules, L2 baseline %d; unresolved only in DCE: %d modules %s' % (nd_, nb, len(miss), list(miss.items())[:5]))
print('   (baseline unresolved, same in both builds: %d modules, e.g. %s)' % (sum(1 for u in ub.values() if u), [sorted(u)[:3] for u in ub.values() if u][:2]))
if not nd_ or nd_ != nb or set(ud) != set(ub): print('   module set differs or empty'); bad += 1
bad += len(miss)
print('DCE_CHECK %s' % ('OK' if bad == 0 else 'FAIL (%d findings)' % bad))
sys.exit(0 if bad == 0 else 3)
PY
[ $DCE_RC = 0 ] && DCE_OK=1 || DCE_OK=0; echo "   DCE_OK=$DCE_OK (rc $DCE_RC)"
echo "== 2 shelves"
$P login -s >/dev/null 2>&1 || die "p4 ticket expired: p4 -c $C4 login"
SHF=$($P describe -s -S $CU | sed -n 's/^\.\.\. \(\/\/[^#]*\)#.*/\1/p'); [ "$(echo "$SHF" | wc -l)" = 28 ] || die "shelve $CU file list"
[ "$($P opened "$VX/..." 2>/dev/null | wc -l)" = 0 ] || die "files under vdlinux opened in $C4"
printf 'vdlinux_x24ul\t%s\n' "$VX" > $W/view.tsv; python3 $ROOT/bin/p4cl.py view $C4 $W/view.tsv >/dev/null || die view
mkshelve() { V=$1; NAME=$2; TXT=$3; T=$W25/$V/vdlinux
  FL=$( (echo "$SHF"; diff -r -q -x .git $S0 $T | sed -n "s|^Files $S0/\(.*\) and .*differ$|\1|p" | sed "s|^|$VX/|") | sort -u)
  printf 'TEST-ONLY: X24UL vdlinux @%s: LLVM kernel, MLGO "custom", ld.lld %s\n\nTEST-ONLY s125/s127 (12-29): = Custom MLGO shelve %s plus: %s Built locally on tizen-10.0-base-dev-llvm 20261225.1 (s125 %s, GBS exit 0).\n' $XB "$NAME" $CU "$TXT" $V > $W/$V.desc
  c=$(python3 $ROOT/bin/p4cl.py new $C4 $W/$V.desc | tail -1); [ -n "$c" ] && [ -z "${c//[0-9]/}" ] || die "CL creation: $c"
  for dp in $FL; do rel=${dp#"$VX/"}; lp=$($P -ztag where "$dp" | sed -n 's/^\.\.\. path //p' | head -1)
    if $P files "$dp@$XB" >/dev/null 2>&1; then $P sync -q "$dp@$XB" >/dev/null 2>&1; $P edit -c $c "$dp" >/dev/null || die "edit $rel"; chmod u+w "$lp"; else mkdir -p "$(dirname "$lp")"; fi
    cp "$T/$rel" "$lp" || die "copy $rel"; $P files "$dp@$XB" >/dev/null 2>&1 || $P add -c $c "$dp" >/dev/null || die "add $rel"; done
  $P shelve -c $c >/dev/null || die "shelve $c"; $P revert -k -c $c //... >/dev/null 2>&1
  bad=0; nd=0; for dp in $FL; do rel=${dp#"$VX/"}; m=$($P print -q "$dp@=$c" | md5sum | cut -c1-32)
    [ "$m" = "$(md5sum < $T/$rel | cut -c1-32)" ] || { bad=1; echo "   MISMATCH $rel"; }
    [ "$m" = "$($P print -q "$dp@=$CU" 2>/dev/null | md5sum | cut -c1-32)" ] || { nd=$((nd+1)); echo "   $V differs from A $CU: $rel"; }; done
  [ $bad = 0 ] || die "shelve $c content"; echo $c > $W/$V.cl; echo "== $V shelve $c: $(echo "$FL" | wc -l) files, md5 OK, files different from A: $nd"; }
mkshelve L2 "-O2 (string tail merging, vmlinux + modules)" 'top Makefile LDFLAGS_vmlinux += -O2 and LDFLAGS_MODULE += -O2 (ld.lld string tail merging for vmlinux, in-tree and external modules via kernel-devel). Static (perf): vmlinux loaded -35,275 B, in-tree .ko loaded -57,344 B vs the Custom MLGO kernel.'
E=$(cat $W/L2.cl); D=
if [ $DCE_OK = 1 ]; then
  mkshelve L4 "-O2 + dead code/data elimination" 'the same Makefile lines plus CONFIG_LD_DEAD_CODE_DATA_ELIMINATION=y in X24UL_{debug,perf,release}_defconfig. Static (perf): vmlinux loaded -245,295 B (.text -128,824, .rodata -65,440), in-tree .ko loaded -57,344 B vs the Custom MLGO kernel; s127 static check: no ALLOC section, export, initcall/table symbol lost; all in-tree module symbols resolve.'
  D=$(cat $W/L4.cl); else echo "== D (DCE) NOT shelved: static check failed, see step 1"; fi
echo "== 3 GCC server: write the manifests (paste this there)"
cat <<GCC
[ "\$(hostname)" = riscv-Alienware-Aurora-R16 ] || { echo "STOP: not the GCC server"; false; } && python3 - <<'PY'
import os, re, sys, hashlib
D = '/home1/chengkai/vd_tree/qb_manifest'; S = os.path.join(D, 'X24UL_O2_LLVMK_CustomMLGO_obs1225_QB.txt')
s = open(S).read(); L0 = s.split('\n')
if hashlib.md5(s.encode()).hexdigest() != 'a980c312cdcc810dac46387d90314c1b': sys.exit('STOP: A manifest md5 changed')
dep = lambda t: [l for l in t.split('\n') if re.search(r'/\.\.\.@', l)]
for name, cl in (('X24UL_O2_LLVMK_CustomMLGO_LLDO2_obs1225_QB.txt', '$E'), ('X24UL_O2_LLVMK_CustomMLGO_LLDO2_DCE_obs1225_QB.txt', '$D')):
    if not cl: print('%s: skipped (no shelve)' % name); continue
    N = os.path.join(D, name)
    if os.path.exists(N): print('STOP: %s exists' % name); continue
    L = list(L0); k = [i for i, l in enumerate(L) if l.strip().endswith('vdlinux/...@$CU')]
    if len(k) != 1: sys.exit('STOP: %d lines with vdlinux/...@$CU' % len(k))
    L[k[0]] = L[k[0]].replace('vdlinux/...@$CU', 'vdlinux/...@' + cl); n = '\n'.join(L); a, b = dep(s), dep(n)
    if len(a) != len(b) or sum(x != y for x, y in zip(a, b)) != 1: sys.exit('STOP: depot lines changed unexpectedly')
    open(N, 'w').write(n)
    print('%s: kernel shelve $CU -> %s; depot %d, md5(file) %s, -ssc-service %d' % (name, cl, len(b), hashlib.md5(n.encode()).hexdigest(), sum(l.strip() == '-ssc-service' for l in L)))
PY
GCC
echo "S127_DONE  E(L2)=$E  D(L4)=${D:-none}  DCE_OK=$DCE_OK"
EOF
chmod +x /tmp/s127.sh && sha256sum /tmp/s127.sh | cut -c1-12 && bash /tmp/s127.sh; echo "(report also in the s127 work dir)"
