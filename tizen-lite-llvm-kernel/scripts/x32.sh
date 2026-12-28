#!/bin/bash
# x32 (read-only, no sudo, no OBS/P4 write). A: MLGO Official vs Custom - can ONE clang select the model (combined "Multi-Select"
# inliner model, feed_model_selector)? OBS llvm r20/r21 vs HQ llvm-22 @14598561 (md5), verify script, model tarballs, and a compile test
# with the x86 clang of clang-accel from bbs 20261223.5 / our OBS 20261222.3 / 20261225.1. B: facts for the kernel/module optimisation
# list (ftrace / __mcount_loc in modules, module kallsyms mapping symbols, MLGO Kconfig). Output: /tmp/x32.txt
set -u
[ "$(hostname)" = risc-v-Alienware-Aurora-R16 ] || { echo "STOP: not the LLVM Native Server"; exit 1; }
ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel; G=$ROOT/gbs; P="p4 -c DEV-Toolchain-Tizen_Lite"
L='//TIZEN/[MAIN]/[BASE2027_Prj]/[INT]/platform/upstream/llvm-22'
O="env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY osc -A http://168.219.245.220:80"; PRJ=Tizen:10.0:Base:Dev:LLVM
$P login -s >/dev/null 2>&1 || { echo "STOP: p4 ticket expired: p4 -c DEV-Toolchain-Tizen_Lite login"; exit 1; }
T=$(mktemp -d $G/x32-XXXX); trap 'rm -rf "${T:?}"' EXIT
exec > >(tee /tmp/x32.txt) 2>&1
echo "== A0 how the Multi-Select model is wired: OBS llvm r21 spec, clang config files of 1225.1, upstream selector code (HQ llvm-22 source)"
$O cat -r 21 $PRJ llvm llvm.spec > $T/spec21 2>/dev/null; echo "   spec r21 md5 $(md5sum < $T/spec21 | cut -c1-12), lines $(wc -l < $T/spec21)"
grep -n -i -E 'select|feed_model|official|custom_inliner|InlinerSizeModel|\.cfg|ml-inliner' $T/spec21 | head -60 | cut -c1-200 | sed 's/^/   spec /'
for c in 14598561; do for f in llvm/lib/Analysis/MLInlineAdvisor.cpp llvm/include/llvm/Analysis/ReleaseModeModelRunner.h llvm/lib/Analysis/InlineAdvisor.cpp llvm/lib/CodeGen/MLRegAllocEvictAdvisor.cpp; do
  $P print -q "$L/$f@$c" > $T/src 2>/dev/null || continue; [ -s $T/src ] || continue
  grep -n -i -E 'selector|ModelSelector|model_selector|enable-ml-inliner|regalloc-enable-advisor' $T/src | head -24 | cut -c1-190 | sed "s|^|   $(basename $f): |"; done; done
echo "== A1 OBS llvm MLGO files (md5) per revision"
for r in 16 20 21; do echo "-- r$r"; $O ls -v -r $r $PRJ llvm 2>&1 | grep -E 'mlgo|verify|llvm.spec' | awk '{printf "   %s  %10s  %s\n", $1, $3, $NF}'; done
echo "== A2 HQ llvm-22 packaging MLGO files (P4 digest = md5)"
for c in 14598561 14540048; do echo "-- @$c"; $P -ztag fstat -Ol "$L/packaging/...@$c" 2>/dev/null | awk '/^\.\.\. depotFile/{f=$3} /^\.\.\. fileSize/{s=$3} /^\.\.\. digest/{d=tolower($3); n=f; sub(/.*\/packaging\//,"",n); if (n ~ /mlgo|verify|llvm.spec/) printf "   %s  %10s  %s\n", d, s, n}'; done
echo "== A3 verify-mlgo-inputs.py: selector lines (r21), diff r20 -> r21, HQ copy"
$O cat -r 21 $PRJ llvm verify-mlgo-inputs.py > $T/v21.py 2>/dev/null; $O cat -r 20 $PRJ llvm verify-mlgo-inputs.py > $T/v20.py 2>/dev/null
$P print -q "$L/packaging/verify-mlgo-inputs.py@14598561" > $T/vhq.py 2>/dev/null
md5sum $T/v20.py $T/v21.py $T/vhq.py | sed "s|$T/||;s/^/   /"
grep -n -i -E 'select|official|custom|kernel|reference|InlinerSizeModel|feed_|expected|sha|md5' $T/v21.py | head -70 | cut -c1-190 | sed 's/^/   r21 /'
echo "-- diff r20 -> r21"; diff -u $T/v20.py $T/v21.py | head -80 | cut -c1-190 | sed 's/^/   /'
echo "== A4 inliner model tarballs (armv7l)"
$O cat -r 21 $PRJ llvm mlgo_inliner_armv7l.tar.gz > $T/i21.tgz 2>/dev/null; $O cat -r 20 $PRJ llvm mlgo_inliner_armv7l.tar.gz > $T/i20.tgz 2>/dev/null
$P print -q "$L/packaging/mlgo_inliner_armv7l.tar.gz@14598561" > $T/ihq.tgz 2>/dev/null; $P print -q "$L/packaging/mlgo_inliner_armv7l.tar.gz@14540048" > $T/i48.tgz 2>/dev/null
for t in i48 ihq i20 i21; do f=$T/$t.tgz; echo "-- $t  md5 $(md5sum < $f | cut -c1-32)  $(stat -c %s $f) B"; mkdir -p $T/$t; tar -C $T/$t -xzf $f 2>/dev/null
  tar tzvf $f 2>/dev/null | awk '{printf "      %10s %s\n", $3, $6}' | head -12
  for h in $(find $T/$t -name '*.h' | head -3); do echo "      $(basename $h): inputs $(grep -c -E 'feed_' $h) | $(grep -o -E 'feed_[a-z_]*select[a-z_]*|[A-Za-z_]*[Ss]elector[A-Za-z_]*' $h | sort -u | head -6 | tr '\n' ' ')"; done
  for o in $(find $T/$t -name '*.o' | head -3); do echo "      $(basename $o) $(stat -c %s $o) B: $(strings -n 5 $o | grep -i -E 'select|official|custom|kernel|reference' | sort -u | head -8 | tr '\n' '|' | cut -c1-200)"; done; done
echo "== A5 compile test: one clang, model selector"
cat > $T/t.c <<'C'
struct dev { int id, flags, refs; unsigned long state; char name[16]; struct dev *next; };
static int g_dbg, g_cnt; static struct dev *g_list;
static inline int dev_ok(const struct dev *d) { return d && d->refs > 0 && !(d->flags & 4); }
static int dev_hash(const char *s) { int h = 5381; while (*s) h = h * 33 + *s++; return h & 1023; }
static void dev_log(const struct dev *d, int lvl) { if (g_dbg > lvl) g_cnt += d->id + dev_hash(d->name); }
static int dev_update(struct dev *d, unsigned long st) { if (!dev_ok(d)) return -22; d->state = st; dev_log(d, 2); return 0; }
static int dev_walk(int (*fn)(struct dev *, unsigned long), unsigned long st) { int n = 0; for (struct dev *d = g_list; d; d = d->next) n += fn(d, st) == 0; return n; }
static int dev_count_flags(int f) { int n = 0; for (struct dev *d = g_list; d; d = d->next) if (d->flags & f) { n++; dev_log(d, 1); } return n; }
int api_update_all(unsigned long st) { return dev_walk(dev_update, st); }
int api_flags(int a, int b) { return dev_count_flags(a) * 3 + dev_count_flags(b); }
int api_find(const char *n) { int h = dev_hash(n); for (struct dev *d = g_list; d; d = d->next) if (dev_hash(d->name) == h && dev_ok(d)) return d->id; return -2; }
int api_ioctl(int cmd, struct dev *d, unsigned long arg) { switch (cmd) { case 1: return dev_update(d, arg); case 2: return dev_ok(d); case 3: dev_log(d, 0); return 0;
  case 4: return api_find(d->name); case 5: return api_flags((int)arg, d->flags); case 6: return api_update_all(arg); default: return -25; } }
C
python3 - $T <<'PY'
import io, re, ssl, sys, gzip, glob, struct, hashlib, subprocess, urllib.request, xml.etree.ElementTree as ET
T = sys.argv[1]; op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ssl._create_unverified_context()))
g = lambda u, t=1800: op.open(u, timeout=t).read(); C = '{http://linux.duke.edu/metadata/common}'; M = '{http://linux.duke.edu/metadata/repo}'
BASES = [('bbs1223.5', 'http://repos.vd.sec.samsung.net/bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261223.5/'),
         ('obs1222.3', 'http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261222.3/'),
         ('obs1225.1', 'http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261225.1/')]
v = open(T + '/v21.py', encoding='latin-1').read().split('\n'); cand = set()
for i, x in enumerate(v):
    if re.search(r'select', x, re.I):
        for y in v[max(0, i - 4):i + 5]: cand.update(re.findall(r'''['"]([A-Za-z][A-Za-z0-9_.-]{2,30})['"]''', y))
cand = sorted(c for c in cand if not re.search(r'\.(h|o|py|gz|txt)$|^--|/', c))[:14]
names = ['official', 'custom', 'reference', 'kernel', 'vd', 'sr', 'default'] + [c for c in cand if c not in ('official', 'custom', 'reference', 'kernel', 'vd', 'sr', 'default')]
print('   selector candidates (fixed + quoted words near "select" in verify r21): %s' % ' '.join(names))
def text(o):
    try: d = open(o, 'rb').read()
    except Exception: return '-'
    so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    nm = lambda o2: d[S[si][4] + o2:d.index(b'\0', S[si][4] + o2)].decode()
    t = [s for s in S if s[2] & 4 and s[5]]; return '%d B md5 %s' % (sum(s[5] for s in t), hashlib.md5(b''.join(d[s[4]:s[4] + s[5]] for s in t)).hexdigest()[:10])
for tag, b in BASES:
    pk = b + 'repos/base/armv7l/packages/'
    try:
        h = [x.find(M + 'location').get('href') for x in ET.fromstring(g(pk + 'repodata/repomd.xml')).findall(M + 'data') if x.get('type') == 'primary'][0]; u = None; ucl = None
        for ev, el in ET.iterparse(io.BytesIO(gzip.decompress(g(pk + h))), events=('end',)):
            if el.tag == C + 'package':
                if el.findtext(C + 'name') == 'clang-accel-x86_64-armv7l': u = el.find(C + 'location').get('href'); vv = el.find(C + 'version'); ver = vv.get('ver') + '-' + vv.get('rel')
                if el.findtext(C + 'name') == 'clang': ucl = el.find(C + 'location').get('href')
                el.clear()
    except Exception as e: print('-- %s: repo error %s' % (tag, str(e)[:100])); continue
    if not u: print('-- %s: no clang-accel-x86_64-armv7l' % tag); continue
    dc = '%s/clang_%s' % (T, tag); subprocess.run('mkdir -p %s' % dc, shell=True)
    if ucl: open(dc + '/c.rpm', 'wb').write(g(pk + ucl)); subprocess.run('cd %s && rpm2cpio c.rpm | cpio -idmu --quiet 2>/dev/null' % dc, shell=True)
    d0 = '%s/acc_%s' % (T, tag)
    for f in sorted(glob.glob(dc + '/**/*.cfg', recursive=True)): print('   %s clang rpm %s: %s' % (tag, f[len(dc):], ' '.join(open(f, errors='replace').read().split())[:300]))
    d = '%s/acc_%s' % (T, tag); subprocess.run('mkdir -p %s' % d, shell=True); open(d + '/a.rpm', 'wb').write(g(pk + u))
    subprocess.run('cd %s && rpm2cpio a.rpm | cpio -idmu --quiet 2>/dev/null' % d, shell=True)
    for f in sorted(glob.glob(d + '/**/*.cfg', recursive=True)): print('   %s accel %s: %s' % (tag, f[len(d):], ' '.join(open(f, errors='replace').read().split())[:300]))
    cl = sorted(glob.glob(d + '/emul/usr/bin/clang-[0-9]*')) or sorted(glob.glob(d + '/emul/usr/bin/clang'))
    if not cl: print('-- %s: no clang binary' % tag); continue
    env = 'LD_LIBRARY_PATH=%s/emul/usr/lib64:%s/emul/usr/lib ' % (d, d); c = cl[0]
    run = lambda a: subprocess.run(env + c + ' ' + a, shell=True, capture_output=True, text=True)
    print('-- %s clang-accel %s: %s' % (tag, ver, run('--version').stdout.split('\n')[0]))
    hh = [x.strip()[:150] for x in run('-mllvm -help-hidden -x c /dev/null -c -o /dev/null --target=arm-linux-gnueabi').stdout.split('\n') if re.search(r'ml-inliner|model-selector|regalloc-enable-advisor|mlgo|ml-advisor|interactive-model', x, re.I)]
    for x in hh[:14]: print('      opt: ' + x)
    base = '--target=arm-linux-gnueabi -march=armv7-a -marm -mfloat-abi=soft -O2 -ffreestanding -fno-builtin -c %s/t.c' % T
    for lab, extra in [('no MLGO', ''), ('ML inliner, no selector', '-mllvm -enable-ml-inliner=release')] + [('selector=' + n, '-mllvm -enable-ml-inliner=release -mllvm -ml-inliner-model-selector=' + n) for n in names]:
        o = '%s/o_%s_%s.o' % (T, tag, re.sub(r'\W', '_', lab)); r = run('%s %s -o %s' % (base, extra, o))
        err = (r.stderr.strip().split('\n') or [''])[-1][:110]
        print('      %-34s rc %d  text %-24s %s' % (lab, r.returncode, text(o) if r.returncode == 0 else '-', '' if r.returncode == 0 else err))
PY
echo "== B1 ftrace options in kernel-devel (perf) and mcount in modules"
for s in ours product; do c=/tmp/x31w/kdev_$s/usr/include/kernel_header/perf; echo "   $s: $(grep -h -E 'CONFIG_[A-Z_]*(TRACER|MCOUNT|FTRACE)[A-Z_]*=' $c/.config 2>/dev/null | sort -u | tr '\n' ' ' | cut -c1-400)"
  echo "      Module.symvers mcount: $(grep -E 'mcount' $c/Module.symvers 2>/dev/null | awk '{print $2}' | tr '\n' ' ')"; done
python3 - <<'PY'
import glob, struct, collections, os
def secs(p):
    d = open(p, 'rb').read()
    if d[:4] != b'\x7fELF': return None
    so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e); S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    nm = lambda b, o: d[b + o:d.index(b'\0', b + o)].decode('latin1'); out = {nm(S[si][4], s[0]): s[5] for s in S}; und = set()
    for s in S:
        if s[1] == 2:
            st = S[s[6]][4]
            for i in range(s[5] // 16):
                a, v, sz, info, oth, shn = struct.unpack_from('<IIIBBH', d, s[4] + i * 16)
                if shn == 0 and a: und.add(nm(st, a))
    return out, und
for lab, pat in (('external clang .ko', '/tmp/x31w/m/*/c/**/*.ko'), ('external GCC .ko', '/tmp/x31w/m/*/g/**/*.ko'), ('in-tree ours', '/tmp/x31w/k_ours/**/*.ko'), ('in-tree product', '/tmp/x31w/k_product/**/*.ko')):
    n = w = 0; tot = 0; who = collections.Counter(); und = collections.Counter()
    for p in glob.glob(pat, recursive=True):
        r = secs(p)
        if not r: continue
        n += 1; m = r[0].get('__mcount_loc', 0)
        if m: w += 1; tot += m; who[p.split('/')[4] if '/m/' in p else os.path.basename(p)] += m // 4; und.update(x for x in r[1] if 'mcount' in x or 'fentry' in x)
    print('   %-20s .ko %4d, with __mcount_loc %4d, entries %7d, mcount symbols called: %s' % (lab, n, w, tot // 4, dict(und)))
    if who: print('      top: ' + ', '.join('%s %d' % kv for kv in who.most_common(10)))
PY
for d in $(ls -1d $G/s108d-* $G/s108b-* $G/s108-* $G/s104-* 2>/dev/null | tail -4); do
  grep -rIl -E '(^|[ =])-pg( |$)|CC_FLAGS_FTRACE|-mrecord-mcount|-finstrument-functions' --include=Makefile --include=Kbuild --include='*.mk' --include='*.spec' $d/src 2>/dev/null | sed "s|$d/src/||" | head -15 | sed "s|^|   -pg in $(basename $d): |"; done
echo "== B2 module kallsyms: mapping-symbol handling in the loader (s102d tree)"
K=$(ls -1d $G/s102d-*/src/vdlinux/linux-6.12 | tail -1)
grep -n -A8 'is_mapping_symbol' $K/include/linux/module_symbol.h 2>/dev/null | head -16 | sed 's/^/   module_symbol.h /'
grep -n -B2 -A2 'is_mapping_symbol\|is_core_symbol(' $K/kernel/module/kallsyms.c | head -40 | sed 's/^/   kallsyms.c /'
echo "== B3 MLGO in the kernel tree (Kconfig / Makefile)"
grep -rn -E 'MLGO|ml-inliner|regalloc-enable-advisor|model-selector' $K/init/Kconfig $K/arch/arm/Kconfig $K/Makefile $K/scripts/Kconfig.include 2>/dev/null | cut -c1-200 | sed "s|$K/||;s/^/   /" | head -30
echo X32_DONE
