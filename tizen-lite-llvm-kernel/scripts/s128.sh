[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && cat > /tmp/s128.sh <<'EOF'
#!/bin/bash
# s128 (sudo, ~45 min): image D = s125 L4 (A + ld.lld -O2 vmlinux/modules + CONFIG_LD_DEAD_CODE_DATA_ELIMINATION) + KEEP(*(.alt.smp.init))
# in the ARM linker script (s127: DCE dropped the whole .init.smpalt table). Steps: 0 show the linker-script lines; 1 tree + patch;
# 2 local GBS; 3 static check v2 (exports from __ksymtab_* symbols, immune to string tail merging); 4 TEST-ONLY shelve + GCC-server cmd.
set -u
die() { echo "S128_STOP: $*"; exit 1; }
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; C4=DEV-Toolchain-Tizen_Lite; P="p4 -c $C4"; XB=14571061; CU=14604996; E=14609401
VX='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSARCH/Sysarch/bsp/vdlinux'
PROD=http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/repos/product/armv7l/packages/
BASE=http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261225.1/repos/base/armv7l/packages/
W19=$(ls -1d $ROOT/gbs/s119-* | tail -1); S0=$W19/custom/vdlinux; W21=$(ls -1d $ROOT/gbs/s121-* | tail -1); W25=$(ls -1d $ROOT/gbs/s125-* | tail -1)
W=$ROOT/gbs/s128-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p $W || die "work dir"; exec > >(tee "$W/report.txt") 2>&1; echo "W $W   s125 $W25"
AV=$(df -Pk "$W" | awk 'NR==2{print $4}'); echo "free $((AV/1024/1024)) GB"; [ "$AV" -gt 31457280 ] || die "need > 30 GB free"
K=$W25/L4/vdlinux/linux-6.12
echo "== 0 linker script: tables placed by section name"
grep -n -E 'smpalt|alt\.smp\.init|pv_table|proc\.info|arch\.info|tagtable|KEEP' $K/arch/arm/kernel/vmlinux.lds.S | head -40 | sed 's/^/   vmlinux.lds.S:/'
grep -n -E 'alt\.smp\.init|KEEP' $K/arch/arm/include/asm/vmlinux.lds.h 2>/dev/null | head -20 | sed 's/^/   asm\/vmlinux.lds.h:/'
grep -n -B1 -A3 'HAVE_LD_DEAD_CODE_DATA_ELIMINATION' $K/arch/arm/Kconfig | head -8 | sed 's/^/   arch\/arm\/Kconfig:/'
G="git -c core.hooksPath=/dev/null -c commit.gpgsign=false -c user.name=s128 -c user.email=s128@localhost"
echo "== 1 tree D = s125 L4 + KEEP(*(.alt.smp.init))"
$G clone -q $W25/L4/vdlinux $W/D/vdlinux || die clone
python3 - $W/D/vdlinux/linux-6.12 <<'PY' || die "patch"
import sys, glob, re
K = sys.argv[1]; n = 0
for p in sorted(glob.glob(K + '/arch/arm/**/*.lds*', recursive=True)):
    t = open(p).read()
    u = re.sub(r'(?<!KEEP\()\*\(\.alt\.smp\.init\)', 'KEEP(*(.alt.smp.init))', t)
    if u != t:
        k = t.count('*(.alt.smp.init)') - t.count('KEEP(*(.alt.smp.init))'); n += k; open(p, 'w').write(u); print('   patched %s: %d' % (p[len(K) + 1:], k))
if n == 0: sys.exit('no unKEEPed *(.alt.smp.init) found')
PY
( cd $W/D/vdlinux && $G add -A . && $G commit -q -m "s128 D" ) || die commit
git -C $W/D/vdlinux diff HEAD~1 | grep -E '^[-+][^-+]' | sed 's/^/   /'
echo "== 2 GBS"
$P login -s >/dev/null 2>&1 || die "p4 ticket expired: p4 -c $C4 login"; cp $W25/build.conf $W/build.conf || die build.conf
sudo -v || die sudo; ( while true; do sudo -n -v 2>/dev/null; sleep 60; done ) & KA=$!; trap 'kill $KA 2>/dev/null' EXIT
B=$W/D/T; mkdir -p $B/tmp; T0=$(date +%s)
printf '[general]\nprofile = profile.x24\ntmpdir = %s\n[profile.x24]\nrepos = repo.product, repo.base\n[repo.product]\nurl = %s\n[repo.base]\nurl = %s\n' "$B/tmp" "$PROD" "$BASE" > $B/gbs.conf
( cd $W/D/vdlinux && env -u CC -u CXX -u CFLAGS -u CXXFLAGS -u CPPFLAGS -u LDFLAGS -u MAKEFLAGS no_proxy="${no_proxy:-}${no_proxy:+,}repos.vd.sec.samsung.net" NO_PROXY="${NO_PROXY:-}${NO_PROXY:+,}repos.vd.sec.samsung.net" \
  LC_ALL=C CCACHE_DISABLE=1 TMPDIR="$B/tmp" gbs -c "$B/gbs.conf" build -A armv7l -B "$B/GBS-ROOT" -D "$W/build.conf" --threads 1 --fallback-to-native > "$B/gbs.log" 2>&1; echo $? > $B/rc )
R=$B/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.0; LG=$(ls -1d $B/GBS-ROOT/local/repos/*/armv7l/logs 2>/dev/null | head -1)
echo "-- D: GBS_EXIT $(cat $B/rc) after $(( ($(date +%s)-T0)/60 )) min  success: $(ls $LG/success 2>/dev/null | tr '\n' ' ') fail: $(ls $LG/fail 2>/dev/null | tr '\n' ' ')"
if [ "$(cat $B/rc)" != 0 ]; then for lf in $LG/fail/*/log.txt; do sed -E 's/^\[ *[0-9.]+s\] ?//' $lf | grep -E 'error:|Error [0-9]+|undefined' | awk '!s[$0]++' | head -15 | cut -c1-220 | sed 's/^/      /'; done; die "D build failed"; fi
mkdir -p $W/D/vm; for f in $(sudo find $R/home/abuild/rpmbuild/BUILD -maxdepth 7 -type f -name vmlinux 2>/dev/null); do sudo cp $f $W/D/vm/$(echo ${f#$R/home/abuild/rpmbuild/BUILD/} | tr '/' '_'); done
RP=$(ls -1d $B/GBS-ROOT/local/repos/*/armv7l/RPMS | head -1); X=$W/D/x; mkdir -p $X
for r in $RP/tztv-kernel-perf-[0-9]*.rpm $RP/tztv-kernel-devel-[0-9]*.rpm; do (cd $X && rpm2cpio $r | cpio -idmu --quiet 2>/dev/null); done; sudo chown -R $(id -u):$(id -g) $W/D/vm
echo "   perf .config: $(grep -E '^CONFIG_(LD_DEAD_CODE_DATA_ELIMINATION|MLGO_INLINER_MODEL|CC_OPTIMIZE_FOR_PERFORMANCE|LD_IS_LLD)=' $X/usr/include/kernel_header/perf/.config | tr '\n' ' ')"
sudo rm -rf --one-file-system "${B:?}/GBS-ROOT/local/BUILD-ROOTS" "${B:?}/GBS-ROOT/local/cache"
echo "== 3 static check v2: D vs A (lld) and vs L2 (E)"
/usr/bin/python3 - $W21/lld $W25/L2 $W/D <<'PY'; RC=$?
import glob, os, re, struct, sys, collections
A, L2, D = sys.argv[1:4]
def elf(p):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e)
    S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]; nm = lambda t, o: d[t + o:d.index(b'\0', t + o)].decode('latin1')
    sec = [(nm(S[si][4], s[0]), s) for s in S]; syms = []
    for name, s in sec:
        if s[1] != 2: continue
        st = S[s[6]][4]
        for k in range(s[5] // 16):
            a, v, z, info, o, shn = struct.unpack_from('<IIIBBH', d, s[4] + k * 16); syms.append((nm(st, a), v, z, info & 15, info >> 4, shn))
    return sec, syms
ksym = lambda y: {n[10:] for n, v, z, t, b, s in y if n.startswith('__ksymtab_') and n != '__ksymtab_strings' and s}
TABLE = re.compile(r'(__initcall|__setup_|__param_|__exitcall|__con_initcall|__earlycon|__of_table|__clk_of_table|__irqchip_of_table|__timer_of_table|__reservedmem_of_table|__cpu_method_of_table|__dtb_|__kcrctab|__mod_|__tracepoint_|__event_|__syscall_meta|_note_|__UNIQUE_ID_)')
bad = 0
for va in sorted(glob.glob(A + '/vm/*vmlinux')):
    tag = os.path.basename(va); vd = os.path.join(D, 'vm', tag); v2 = os.path.join(L2, 'vm', tag)
    if not os.path.exists(vd): print('-- %s: no D vmlinux' % tag); bad += 1; continue
    sa, ya = elf(va); sd, yd = elf(vd); s2, y2 = elf(v2) if os.path.exists(v2) else (sa, ya)
    al = lambda sec: {n: s[5] for n, s in sec if s[2] & 2 and s[5] > 0}
    xa, xd = al(sa), al(sd); lost = sorted(set(xa) - set(xd))
    ea, e2, ed = ksym(ya), ksym(y2), ksym(yd)
    gone = {(n, t) for n, v, z, t, b, s in ya if n and s and b in (0, 1, 2)} - {(n, t) for n, v, z, t, b, s in yd if n and s and b in (0, 1, 2)}
    crit = sorted(n for n, t in gone if TABLE.match(n)); size = {(n, t): z for n, v, z, t, b, s in ya}
    f = sorted(((size[x], x[0]) for x in gone if x[1] == 2), reverse=True); o = sorted(((size[x], x[0]) for x in gone if x[1] == 1), reverse=True)
    print('-- %s' % tag)
    print('   ALLOC sections lost vs A: %s; size changes vs A: %s' % (lost or 'none', ', '.join('%s %+d' % (k, xd.get(k, 0) - v) for k, v in sorted(xa.items(), key=lambda kv: xd.get(kv[0], 0) - kv[1]) if xd.get(k, 0) != v)))
    print('   exports (__ksymtab_* symbols): A %d, E(L2) %d, D %d; lost vs A %d %s; lost vs E %d' % (len(ea), len(e2), len(ed), len(ea - ed), sorted(ea - ed)[:8], len(e2 - ed)))
    print('   only in A: %d functions (%d B), %d objects (%d B); table-type: %d %s' % (len(f), sum(z for z, _ in f), len(o), sum(z for z, _ in o), len(crit), crit[:8]))
    bad += len(lost) + len(ea - ed) + len(crit)
    if len(ea) < 1000 or len(ed) < 1000: print('   too few __ksymtab_* symbols found -> export check not possible'); bad += 1
def unres(R):
    kos = glob.glob(R + '/x/lib/modules/*/**/*.ko', recursive=True); vm = sorted(glob.glob(R + '/vm/*perf*vmlinux'))
    ex = ksym(elf(vm[0])[1]) if vm else set(); und = {}; mex = set()
    for k in kos:
        s, y = elf(k); mex |= ksym(y); und[os.path.relpath(k, R + '/x')] = {n for n, v, z, t, b, sh in y if n and sh == 0 and b in (1, 2)}
    return len(kos), {k: u - ex - mex for k, u in und.items()}
nb, ub = unres(L2); nd, ud = unres(D)
miss = {k: sorted(u - ub.get(k, set())) for k, u in ud.items() if u - ub.get(k, set())}
print('-- in-tree .ko: D %d, E(L2) %d; unresolved only in D: %d %s; unresolved in both (E baseline): %d modules %s' % (nd, nb, len(miss), list(miss.items())[:4], sum(1 for u in ub.values() if u), [sorted(u)[:4] for u in ub.values() if u][:3]))
bad += len(miss) + (0 if nd and nd == nb else 1)
print('STATIC_V2 %s' % ('OK' if bad == 0 else 'FAIL (%d)' % bad)); sys.exit(0 if bad == 0 else 3)
PY
[ $RC = 0 ] || die "static check v2 failed (see above); D not shelved"
echo "== 4 shelve D"
SHF=$($P describe -s -S $CU | sed -n 's/^\.\.\. \(\/\/[^#]*\)#.*/\1/p'); [ "$(echo "$SHF" | wc -l)" = 28 ] || die "shelve $CU file list"
[ "$($P opened "$VX/..." 2>/dev/null | wc -l)" = 0 ] || die "files under vdlinux opened in $C4"
printf 'vdlinux_x24ul\t%s\n' "$VX" > $W/view.tsv; python3 $ROOT/bin/p4cl.py view $C4 $W/view.tsv >/dev/null || die view
T=$W/D/vdlinux; FL=$( (echo "$SHF"; diff -r -q -x .git $S0 $T | sed -n "s|^Files $S0/\(.*\) and .*differ$|\1|p" | sed "s|^|$VX/|") | sort -u)
printf 'TEST-ONLY: X24UL vdlinux @%s: LLVM kernel, MLGO "custom", ld.lld -O2 + dead code/data elimination\n\nTEST-ONLY s125/s127/s128 (12-29): = Custom MLGO shelve %s plus: top Makefile LDFLAGS_vmlinux += -O2 and LDFLAGS_MODULE += -O2 (ld.lld string tail merging, also for external modules via kernel-devel); CONFIG_LD_DEAD_CODE_DATA_ELIMINATION=y in X24UL_{debug,perf,release}_defconfig; KEEP(*(.alt.smp.init)) in the ARM linker script (without it --gc-sections drops the SMP-on-UP alternatives table .init.smpalt). Static check: no ALLOC section, exported symbol or initcall/table symbol lost, all in-tree module symbols resolve. Built locally on tizen-10.0-base-dev-llvm 20261225.1.\n' $XB $CU > $W/D.desc
c=$(python3 $ROOT/bin/p4cl.py new $C4 $W/D.desc | tail -1); [ -n "$c" ] && [ -z "${c//[0-9]/}" ] || die "CL creation: $c"
for dp in $FL; do rel=${dp#"$VX/"}; lp=$($P -ztag where "$dp" | sed -n 's/^\.\.\. path //p' | head -1)
  if $P files "$dp@$XB" >/dev/null 2>&1; then $P sync -q "$dp@$XB" >/dev/null 2>&1; $P edit -c $c "$dp" >/dev/null || die "edit $rel"; chmod u+w "$lp"; else mkdir -p "$(dirname "$lp")"; fi
  cp "$T/$rel" "$lp" || die "copy $rel"; $P files "$dp@$XB" >/dev/null 2>&1 || $P add -c $c "$dp" >/dev/null || die "add $rel"; done
$P shelve -c $c >/dev/null || die "shelve $c"; $P revert -k -c $c //... >/dev/null 2>&1
bad=0; for dp in $FL; do rel=${dp#"$VX/"}; [ "$($P print -q "$dp@=$c" | md5sum | cut -c1-32)" = "$(md5sum < $T/$rel | cut -c1-32)" ] || { bad=1; echo "   MISMATCH $rel"; }
  [ "$($P print -q "$dp@=$c" | md5sum)" = "$($P print -q "$dp@=$CU" 2>/dev/null | md5sum)" ] || echo "   differs from A $CU: $rel"; done
[ $bad = 0 ] || die "shelve $c content"; echo $c > $W/D.cl; echo "== D shelve $c: $(echo "$FL" | wc -l) files, md5 OK"
echo "== 5 GCC server: write the D and E manifests (paste this there)"
cat <<GCC
[ "\$(hostname)" = riscv-Alienware-Aurora-R16 ] || { echo "STOP: not the GCC server"; false; } && python3 - <<'PY'
import os, re, sys, hashlib
D = '/home1/chengkai/vd_tree/qb_manifest'; S = os.path.join(D, 'X24UL_O2_LLVMK_CustomMLGO_obs1225_QB.txt')
s = open(S).read(); L0 = s.split('\n')
if hashlib.md5(s.encode()).hexdigest() != 'a980c312cdcc810dac46387d90314c1b': sys.exit('STOP: A manifest md5 changed')
dep = lambda t: [l for l in t.split('\n') if re.search(r'/\.\.\.@', l)]
for name, cl in (('X24UL_O2_LLVMK_CustomMLGO_LLDO2_obs1225_QB.txt', '$E'), ('X24UL_O2_LLVMK_CustomMLGO_LLDO2_DCE_obs1225_QB.txt', '$c')):
    N = os.path.join(D, name)
    if os.path.exists(N): t = open(N).read(); print('%s: exists, md5 %s, shelve ok %s' % (name, hashlib.md5(t.encode()).hexdigest(), ('vdlinux/...@' + cl) in t)); continue
    L = list(L0); k = [i for i, l in enumerate(L) if l.strip().endswith('vdlinux/...@$CU')]
    if len(k) != 1: sys.exit('STOP: %d lines with vdlinux/...@$CU' % len(k))
    L[k[0]] = L[k[0]].replace('vdlinux/...@$CU', 'vdlinux/...@' + cl); n = '\n'.join(L); a, b = dep(s), dep(n)
    if len(a) != len(b) or sum(x != y for x, y in zip(a, b)) != 1: sys.exit('STOP: depot lines changed unexpectedly')
    open(N, 'w').write(n)
    print('%s: kernel shelve $CU -> %s; depot %d, md5(file) %s, -ssc-service %d' % (name, cl, len(b), hashlib.md5(n.encode()).hexdigest(), sum(l.strip() == '-ssc-service' for l in L)))
PY
GCC
echo "S128_DONE  D=$c  E=$E"
EOF
chmod +x /tmp/s128.sh && sha256sum /tmp/s128.sh | cut -c1-12 && sudo -v && bash /tmp/s128.sh
