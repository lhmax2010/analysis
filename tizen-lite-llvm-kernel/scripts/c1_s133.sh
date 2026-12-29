[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM server"; false; } && cat > /tmp/c1.sh <<'EOS'
#!/bin/bash
# c1 (sudo, a few min): free disk in our own GBS scratch area only. Keeps every s133-* dir (may be running) and the s129 N tree (input of s133).
#  1 delete whole dirs: failed/empty runs + s132 (superseded by s133: wrong depot branch)
#  2 in every other run dir: delete GBS-ROOT and tmp (build roots, RPM repos, logs); extracted vmlinux (vm/) and headers/modules (x/) stay
set -u
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; G=$ROOT/gbs
[ -d "$G" ] || { echo "C1_STOP: no $G"; exit 1; }
echo "== before"; df -h "$ROOT" | sed 's/^/   /'; pgrep -af 'gbs build|s133.sh' | grep -v pgrep | cut -c1-150 | sed 's/^/   running: /'
echo "== 1 whole dirs"
for d in s129-20261229T131811Z s129-20261229T132202Z s129-20261229T132602Z s130-20261229T131259Z s132-20261229T161516Z s132-20261229T161813Z; do
  [ -d "$G/$d" ] || continue; echo "   rm $d ($(sudo du -sh "$G/$d" 2>/dev/null | cut -f1))"; sudo rm -rf --one-file-system "${G:?}/${d:?}"; done
echo "== 2 GBS-ROOT / tmp inside the other run dirs"
for r in "$G"/*/; do r=${r%/}; b=$(basename "$r"); case "$b" in s133-*) echo "   skip $b"; continue;; esac
  for t in $(sudo find "$r" -maxdepth 3 -type d \( -name GBS-ROOT -o -name tmp \) -path '*/T/*' 2>/dev/null); do
    echo "   rm ${t#$G/} ($(sudo du -sh "$t" 2>/dev/null | cut -f1))"; sudo rm -rf --one-file-system "${t:?}"; done; done
echo "== after"; df -h "$ROOT" | sed 's/^/   /'
echo "== largest remaining run dirs"; sudo du -sh "$G"/* 2>/dev/null | sort -h | tail -8 | sed 's/^/   /'
echo C1_DONE
EOS
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] && cat > /tmp/s133.sh <<'EOS'
#!/bin/bash
# s133 (sudo, ~45 min, overnight OK): as s132, but on the depot path product 20261229.5 really uses: vdlinux moved to the X24UL PARTIAL branch
#  (m4b: //TIZEN/[MP_T101_2027_PARTIAL]/[X24UL_1G_UHD_2027_MP_Prj]/[INT]/.../vdlinux @14599905). Base of our changes = TRUNK @14571061.
#  1 tree K  = vdlinux @14599905 (1229.5) + our changes of shelve 14609927 (base fixes, ld.lld -O2 vmlinux+modules, DCE + KEEP, MLGO probe):
#              upstream delta 14571061 -> 14599905 applied file by file; files touched by both -> 3-way merge (stop on conflict)
#  2 tree K0 = K without CONFIG_LD_DEAD_CODE_DATA_ELIMINATION (reference for the DCE safety check)
#  3 GBS K and K0 in parallel (product 1229.5 + neon 1229.4); .config: MLGO_INLINER=y, MODEL "custom" (neon llvm 22.1.8-1.1 = official+custom)
#  4 static check v2: K vs K0   5 TEST-ONLY shelve K on vdlinux @14599905
set -u
die() { echo "S133_STOP: $*"; exit 1; }
sudo -n -v 2>/dev/null || { echo "S133_STOP: sudo not active (start with sudo -v)"; exit 1; }; ( while true; do sudo -n -v 2>/dev/null; sleep 60; done ) & KA=$!; trap 'kill $KA 2>/dev/null' EXIT
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; C4=DEV-Toolchain-Tizen_Lite; P="p4 -c $C4"; OB=14571061; XB=14599905; NS=14609927
VX='//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSARCH/Sysarch/bsp/vdlinux'
VP='//TIZEN/[MP_T101_2027_PARTIAL]/[X24UL_1G_UHD_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSARCH/Sysarch/bsp/vdlinux'
PROD=http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261229.5/repos/product/armv7l/packages/
BASE=http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base-neon/standard/tizen-10.1-base-neon-standard_20261229.4/repos/base/armv7l/packages/
W29=$(ls -1d $ROOT/gbs/s129-* | tail -1); grep -q "S129_DONE  N=$NS" $W29/report.txt || die "s129 dir with N=$NS not found"
W=$ROOT/gbs/s133-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p $W || die "work dir"; exec > >(tee "$W/report.txt") 2>&1; echo "W $W   s129 $W29"
AV=$(df -Pk "$W" | awk 'NR==2{print $4}'); echo "free $((AV/1024/1024)) GB"; [ "$AV" -gt 52428800 ] || die "need > 50 GB free"
$P login -s >/dev/null 2>&1 || die "p4 ticket expired: p4 -c $C4 login"
G="git -c core.hooksPath=/dev/null -c commit.gpgsign=false -c user.name=s133 -c user.email=s133@localhost"
echo "== 1 tree K = PARTIAL vdlinux @$XB + our changes ($NS)"
$P files "$VP/...@$XB" >/dev/null 2>&1 || die "no PARTIAL vdlinux at @$XB"; echo "   PARTIAL @$XB files: $($P files "$VP/...@$XB" 2>/dev/null | wc -l); TRUNK @$XB vs PARTIAL @$XB differing files: $($P diff2 -q "$VX/...@$XB" "$VP/...@$XB" 2>/dev/null | wc -l)"
git -C $W29/N/vdlinux status --porcelain | grep -q . && die "N tree modified"
$G clone -q $W29/N/vdlinux $W/K/vdlinux || die clone
$P describe -s -S $NS | sed -n 's/^\.\.\. \(\/\/[^#]*\)#.*/\1/p' | while read -r f; do echo "${f#"$VX/"}"; done | sort > $W/shelf.txt; echo "   our shelve files: $(wc -l < $W/shelf.txt)"
grep -q '^//' $W/shelf.txt && die "shelve file list not relative to vdlinux"; grep -qx 'linux-6.12/drivers/cpufreq/mtktv-cpufreq.c' $W/shelf.txt || die "mtktv-cpufreq.c not in our shelve list"
python3 - $W/K/vdlinux "$VX" $OB $XB $W/shelf.txt $W "$VP" <<'PY' || die "tree K"
import subprocess, sys, os
T, VX, OB, XB, SHF, W, VP = sys.argv[1:8]; P4 = ['p4', '-c', 'DEV-Toolchain-Tizen_Lite']; SH = set(open(SHF).read().split())
pr = lambda f: subprocess.run(P4 + ['print', '-q', f], capture_output=True).stdout
z = subprocess.run(P4 + ['-ztag', 'diff2', '-q', VX + '/...@' + OB, VP + '/...@' + XB], capture_output=True, text=True).stdout
R, cur = [], {}
for l in z.split('\n'):
    if l.startswith('... '):
        k, _, v = l[4:].partition(' ')
        if k in cur: R.append(cur); cur = {}
        cur[k] = v
if cur: R.append(cur)
upd = mrg = dele = add = mism = 0; conf = []; both = []
for r in R:
    st = r.get('status', ''); f1 = r.get('depotFile'); f2 = r.get('depotFile2'); rel = f1[len(VX) + 1:] if f1 else f2[len(VP) + 1:]; p = os.path.join(T, rel)
    if f1 and f2 and f1[len(VX) + 1:] != f2[len(VP) + 1:]: print('   STOP: unpaired %s %s' % (f1, f2)); sys.exit(1)
    if st == 'identical': continue
    if st == 'left only':
        if rel in SH: conf.append(rel + ' (deleted upstream)'); continue
        if os.path.exists(p): os.remove(p); dele += 1
        continue
    th = pr('%s#%s' % (f2, r['rev2']))
    if st == 'right only':
        if rel in SH: conf.append(rel + ' (added upstream)'); continue
        os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(th); add += 1; continue
    ba = pr('%s#%s' % (f1, r['rev'])); ours = open(p, 'rb').read() if os.path.exists(p) else None
    if rel in SH:
        both.append(rel)
        if ours == ba: open(p, 'wb').write(th); upd += 1; continue
        if th == ba: continue
        open(W + '/m_base', 'wb').write(ba); open(W + '/m_theirs', 'wb').write(th)
        m = subprocess.run(['git', 'merge-file', '-p', '-L', 'ours', '-L', 'base', '-L', 'upstream', p, W + '/m_base', W + '/m_theirs'], capture_output=True)
        if m.returncode != 0: conf.append(rel + ' (%d conflict hunks)' % m.returncode); continue
        open(p, 'wb').write(m.stdout); mrg += 1; continue
    if ours != ba: mism += 1; print('   note: tree file differs from depot @%s before update: %s' % (OB, rel))
    open(p, 'wb').write(th); upd += 1
print('   upstream changes: %d records; updated %d, 3-way merged %d, deleted %d, added %d; tree/depot mismatch %d' % (len(R), upd, mrg, dele, add, mism))
if mism: print('   STOP: a file outside our shelve differs from depot @%s' % OB); sys.exit(1)
print('   files changed by both upstream and us: %s' % (both or 'none'))
if conf: print('   CONFLICTS: %s' % conf); sys.exit(1)
PY
( cd $W/K/vdlinux && $G add -A . && $G commit -q -m "s132 K" ) || die commit
for f in $(cat $W/shelf.txt); do [ -f "$W/K/vdlinux/$f" ] || die "missing $f in K"; done
python3 - $W/K/vdlinux $W/shelf.txt "$VP" $XB <<'PY' || die "K vs depot"
import subprocess, sys
T, SHF, VX, XB = sys.argv[1:5]; n = 0
for f in open(SHF).read().split():
    d = subprocess.run(['p4', '-c', 'DEV-Toolchain-Tizen_Lite', 'print', '-q', '%s/%s@%s' % (VX, f, XB)], capture_output=True).stdout
    if open('%s/%s' % (T, f), 'rb').read() != d: n += 1
print('   our files that differ from PARTIAL depot @%s in K: %d (= the change set to shelve)' % (XB, n))
PY
echo "== 2 tree K0 = K without DCE"
$G clone -q $W/K/vdlinux $W/K0/vdlinux || die clone0
for v in debug perf release; do f=$W/K0/vdlinux/linux-6.12/arch/arm/configs/X24UL_${v}_defconfig; [ "$(grep -c '^CONFIG_LD_DEAD_CODE_DATA_ELIMINATION=y$' $f)" = 1 ] || die "$v defconfig DCE line"; sed -i '/^CONFIG_LD_DEAD_CODE_DATA_ELIMINATION=y$/d' $f; done
( cd $W/K0/vdlinux && $G add -A . && $G commit -q -m "s132 K0" ) || die commit0
echo "== 3 GBS K and K0 (product 20261229.5 + neon 20261229.4), in parallel"
cp $W29/build.conf $W/build.conf || die build.conf
gbsrun() { V=$1; B=$W/$V/T; mkdir -p $B/tmp
  printf '[general]\nprofile = profile.x24\ntmpdir = %s\n[profile.x24]\nrepos = repo.product, repo.base\n[repo.product]\nurl = %s\n[repo.base]\nurl = %s\n' "$B/tmp" "$PROD" "$BASE" > $B/gbs.conf
  ( cd $W/$V/vdlinux && env -u CC -u CXX -u CFLAGS -u CXXFLAGS -u CPPFLAGS -u LDFLAGS -u MAKEFLAGS no_proxy="${no_proxy:-}${no_proxy:+,}repos.vd.sec.samsung.net" NO_PROXY="${NO_PROXY:-}${NO_PROXY:+,}repos.vd.sec.samsung.net" \
    LC_ALL=C CCACHE_DISABLE=1 TMPDIR="$B/tmp" gbs -c "$B/gbs.conf" build -A armv7l -B "$B/GBS-ROOT" -D "$W/build.conf" --threads 1 --fallback-to-native > "$B/gbs.log" 2>&1; echo $? > $B/rc ); }
collect() { V=$1; B=$W/$V/T; R=$B/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.0; LG=$(ls -1d $B/GBS-ROOT/local/repos/*/armv7l/logs 2>/dev/null | head -1)
  echo "-- $V: GBS_EXIT $(cat $B/rc)  success: $(ls $LG/success 2>/dev/null | tr '\n' ' ') fail: $(ls $LG/fail 2>/dev/null | tr '\n' ' ')"
  if [ "$(cat $B/rc)" != 0 ]; then for lf in $LG/fail/*/log.txt; do sed -E 's/^\[ *[0-9.]+s\] ?//' $lf | grep -E 'error|Error [0-9]+' | awk '!s[$0]++' | head -15 | cut -c1-220 | sed 's/^/      /'; done
  else echo "   clang in build root: $(sudo chroot $R clang --version 2>/dev/null | head -1)"; mkdir -p $W/$V/vm; for f in $(sudo find $R/home/abuild/rpmbuild/BUILD -maxdepth 7 -type f -name vmlinux 2>/dev/null); do sudo cp $f $W/$V/vm/$(echo ${f#$R/home/abuild/rpmbuild/BUILD/} | tr '/' '_'); done
    RP=$(ls -1d $B/GBS-ROOT/local/repos/*/armv7l/RPMS | head -1); X=$W/$V/x; mkdir -p $X; sudo chown -R $(id -u):$(id -g) $W/$V/vm
    for r in $RP/tztv-kernel-perf-[0-9]*.rpm $RP/tztv-kernel-devel-[0-9]*.rpm; do (cd $X && rpm2cpio $r | cpio -idmu --quiet 2>/dev/null); done
    for v in perf release debug; do echo "   $v .config: $(grep -E '^(# )?CONFIG_(LD_IS_LLD|MLGO|MLGO_INLINER|MLGO_INLINER_MODEL|MLGO_REGALLOC|LD_DEAD_CODE_DATA_ELIMINATION)[= ]' $X/usr/include/kernel_header/$v/.config | tr '\n' ' ')"; done; fi
  sudo rm -rf --one-file-system "${B:?}/GBS-ROOT/local/BUILD-ROOTS" "${B:?}/GBS-ROOT/local/cache"; }
T0=$(date +%s); gbsrun K & P1=$!; sleep 30; gbsrun K0 & P2=$!; wait $P1 $P2; echo "   done after $(( ($(date +%s)-T0)/60 )) min"
collect K; collect K0
[ "$(cat $W/K/T/rc)" = 0 ] && [ "$(cat $W/K0/T/rc)" = 0 ] || die "GBS failed"
for v in perf release debug; do c=$W/K/x/usr/include/kernel_header/$v/.config
  grep -q '^CONFIG_MLGO_INLINER=y' $c && grep -q '^CONFIG_LD_DEAD_CODE_DATA_ELIMINATION=y' $c && grep -q '^CONFIG_LD_IS_LLD=y' $c || die "K $v .config not as expected"
  grep -q '^CONFIG_LD_DEAD_CODE_DATA_ELIMINATION=y' $W/K0/x/usr/include/kernel_header/$v/.config && die "K0 $v has DCE"; done
M=$(grep -h '^CONFIG_MLGO_INLINER_MODEL=' $W/K/x/usr/include/kernel_header/*/.config | sort -u | tr '\n' ' '); echo "   MLGO model in K: ${M:-none (single-model clang, no selector)}"
python3 - $W/K0 $W/K <<'PY'
import sys, glob, os, struct
A, D = sys.argv[1:3]
def al(p):
    d = open(p, 'rb').read(); so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    nm = lambda o: d[S[si][4] + o:d.index(b'\0', S[si][4] + o)].decode('latin1'); return {nm(s[0]): s[5] for s in S if s[2] & 2 and s[5]}
for va in sorted(glob.glob(A + '/vm/*vmlinux')):
    vd = os.path.join(D, 'vm', os.path.basename(va)); a, d = al(va), al(vd)
    print('   %s: .text K0 %d K %d (%+d); ALLOC total %+d' % (os.path.basename(va).split('_')[-2], a.get('.text', 0), d.get('.text', 0), d.get('.text', 0) - a.get('.text', 0), sum(d.values()) - sum(a.values())))
PY
echo "== 4 static check v2 (DCE safety): K vs K0"
/usr/bin/python3 - $W/K0 $W/K0 $W/K <<'PY'; RC=$?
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
[ $RC = 0 ] || die "static check v2 failed; K not shelved"
echo "== 5 shelve K on PARTIAL vdlinux @$XB"
[ "$($P opened "$VP/..." 2>/dev/null | wc -l)" = 0 ] || die "files under PARTIAL vdlinux opened in $C4"
printf 'vdlinux_x24ul_partial\t%s\n' "$VP" > $W/view.tsv; python3 $ROOT/bin/p4cl.py view $C4 $W/view.tsv >/dev/null || die view
T=$W/K/vdlinux; FL=$(sed "s|^|$VP/|" $W/shelf.txt)
printf 'TEST-ONLY: X24UL vdlinux (X24UL PARTIAL branch) @%s (product 20261229.5): LLVM kernel, ld.lld -O2 + DCE, MLGO probe (custom on neon 20261229.4)\n\nTEST-ONLY s133 (12-29): changes of shelve %s (TRUNK vdlinux @%s) rebased onto the X24UL PARTIAL vdlinux @%s (product TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261229.5): base fixes, ld.lld -O2 for vmlinux and modules, CONFIG_LD_DEAD_CODE_DATA_ELIMINATION + KEEP(*(.alt.smp.init)), MLGO probe mlgo-inliner-option in scripts/Kconfig.include, MLGO_INLINER_MODEL with prompt (default "custom"). Verified: local GBS on tizen-10.1-base-neon 20261229.4 + product 20261229.5 (MLGO_INLINER=y, model as printed, DCE=y), DCE static check vs the same tree without DCE passed.\n' $XB $NS $OB $XB > $W/K.desc
c=$(python3 $ROOT/bin/p4cl.py new $C4 $W/K.desc | tail -1); [ -n "$c" ] && [ -z "${c//[0-9]/}" ] || die "CL creation: $c"
for dp in $FL; do rel=${dp#"$VP/"}; lp=$($P -ztag where "$dp" | sed -n 's/^\.\.\. path //p' | head -1)
  if $P files "$dp@$XB" >/dev/null 2>&1; then $P sync -q "$dp@$XB" >/dev/null 2>&1; $P edit -c $c "$dp" >/dev/null || die "edit $rel"; chmod u+w "$lp"; else mkdir -p "$(dirname "$lp")"; fi
  cp "$T/$rel" "$lp" || die "copy $rel"; $P files "$dp@$XB" >/dev/null 2>&1 || $P add -c $c "$dp" >/dev/null || die "add $rel"; done
$P shelve -c $c >/dev/null || die "shelve $c"; $P revert -k -c $c //... >/dev/null 2>&1
bad=0; for dp in $FL; do rel=${dp#"$VP/"}; [ "$($P print -q "$dp@=$c" | md5sum | cut -c1-32)" = "$(md5sum < $T/$rel | cut -c1-32)" ] || { bad=1; echo "   MISMATCH $rel"; }; done
[ $bad = 0 ] || die "shelve $c content"; echo $c > $W/K.cl; echo "== K shelve $c: $(echo "$FL" | wc -l) files, md5 OK"
echo "S133_DONE  K=$c (PARTIAL vdlinux @$XB, product 20261229.5, base neon 20261229.4)"
EOS
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] && chmod +x /tmp/c1.sh /tmp/s133.sh && sha256sum /tmp/c1.sh /tmp/s133.sh | cut -c1-12 && sudo -v && { bash /tmp/c1.sh; bash /tmp/s133.sh; }
