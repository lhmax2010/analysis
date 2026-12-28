#!/usr/bin/env python3
# x31 (read-only, no sudo, no P4/OBS write): X24UL O2 + LLVM kernel + MLGO - where LLVM and GCC differ in ELF sections, and what is
# loaded at run time. Inputs (all already on this server or in the release repo):
#   kernel  : ours = tztv-kernel* rpms of the LLVM kernel (s104 krepo = shelve 14600285, clang 22.1.8 + LLD + MLGO, -O2)
#             product = tztv-kernel* rpms of X24UL RELEASE_20261223.7 (vdlinux @14571061, clang 20 + GNU ld)
#   modules : clang = newest s108d / s108b / s108 / s104 build of each module package (against our kernel)
#             GCC   = s111 / s111b "b" builds (OUR sources, product GCC kernel) - else the product rpm (no source change)
#   tree    : staged vdlinux of s102d (Kconfig / Makefile / module loader source)
# Module run-time size is computed the way linux-6.12 lays a module out (core text / rodata / ro_after_init / data, each page-aligned,
# + the core kallsyms copy in data; .init* freed); the loader source is printed so the model can be checked.
import os, re, io, sys, ssl, glob, gzip, struct, socket, subprocess, collections, urllib.request, xml.etree.ElementTree as ET
if socket.gethostname() != 'risc-v-Alienware-Aurora-R16': sys.exit('STOP: not the LLVM Native Server')
R = '/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel'; G = R + '/gbs'; X = '/tmp/x31w'; os.makedirs(X, exist_ok=True)
PROD = 'http://repos.vd.sec.samsung.net/products/tv/development/PRECEDENCE/26_Tizen_Lite/X24UL/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7/repos/product/armv7l/'
op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ssl._create_unverified_context()))
get = lambda u, t=1800: op.open(u, timeout=t).read()
C = '{http://linux.duke.edu/metadata/common}'; MD = '{http://linux.duke.edu/metadata/repo}'
def last(pat):
    L = sorted(glob.glob(pat)); return L[-1] if L else None
def sh(c): return subprocess.run(c, shell=True, capture_output=True, text=True, encoding='latin-1').stdout
def rname(p): return sh('rpm -qp --qf "%%{NAME}" "%s" 2>/dev/null' % p).strip()
def extract(rpm, d):
    if not os.path.isdir(d): os.makedirs(d); sh('cd "%s" && rpm2cpio "%s" | cpio -idmu --quiet 2>/dev/null' % (d, rpm))
    return d
# ---------------------------------------------------------------- ELF32 LE reader
def elf(p):
    try: d = open(p, 'rb').read()
    except Exception: return None
    if d[:4] != b'\x7fELF' or d[4] != 1: return None
    so, = struct.unpack_from('<I', d, 0x20); es, n, si = struct.unpack_from('<HHH', d, 0x2e)
    S = [struct.unpack_from('<10I', d, so + i * es) for i in range(n)]
    nm = lambda base, o: d[base + o:d.index(b'\0', base + o)].decode('latin1')
    secs = [dict(name=nm(S[si][4], s[0]), type=s[1], flags=s[2], addr=s[3], off=s[4], size=s[5], link=s[6], align=s[8]) for s in S]
    syms = []
    for s in secs:
        if s['type'] == 2:
            st = secs[s['link']]['off']
            for i in range(s['size'] // 16):
                a, v, sz, info, oth, shn = struct.unpack_from('<IIIBBH', d, s['off'] + i * 16)
                syms.append((nm(st, a) if a else '', v, sz, info, shn))
    return d, secs, syms
A_, W_, X_ = 2, 1, 4
def fam(n):
    if n.startswith('.text'): return '.text' if n == '.text' else ('.text.unlikely*' if n.startswith('.text.unlikely') else ('.text.hot*' if n.startswith('.text.hot') else '.text.<other>'))
    if n.startswith('.rodata.str'): return '.rodata.str*'
    if n.startswith('.rodata.cst'): return '.rodata.cst*'
    if n.startswith('.rodata'): return '.rodata' if n == '.rodata' else '.rodata.<other>'
    if n.startswith('.data..ro_after_init'): return '.data..ro_after_init'
    if n.startswith('.data..percpu'): return '.data..percpu'
    if n.startswith('.data'): return '.data' if n == '.data' else '.data.<other>'
    if n.startswith('.bss'): return '.bss*'
    if n.startswith('.init'): return '.init*'
    if n.startswith('.exit'): return '.exit*'
    if n.startswith('.ARM.ex'): return n[:10] + '*'
    if n.startswith('__ksymtab') or n.startswith('__kcrctab'): return '__ksymtab*'
    return n if len(n) < 28 else n[:26] + '*'
# ---------------------------------------------------------------- linux-6.12 module layout model
PAGE = 4096; KALLSYMS_ALL = False
def mod_runtime(e):
    d, secs, syms = e; core = collections.Counter(); init = 0; pcpu = 0; off = collections.Counter(); exidx = 0
    for i, s in enumerate(secs):
        if not s['flags'] & A_ or s['size'] == 0: continue
        n = s['name']
        if n == '.data..percpu': pcpu += s['size']; continue
        if n.startswith('.init'): init += s['size']; continue
        t = 'text' if s['flags'] & X_ else ('ro_after_init' if n in ('.data..ro_after_init', '__jump_table') else ('data' if s['flags'] & W_ else 'rodata'))
        al = max(s['align'], 1); off[t] = (off[t] + al - 1) // al * al + s['size']
        if n.startswith('.ARM.exidx') or n.startswith('.ARM.extab'): exidx += s['size']
    nsym = 1; strb = 1; mapsym = 0; lsym = 0
    for name, v, sz, info, shn in syms[1:]:
        if shn == 0 or shn >= len(secs) or not name: continue
        s = secs[shn]
        if not s['flags'] & A_ or (not KALLSYMS_ALL and not s['flags'] & X_) or s['name'].startswith('.init'): continue
        nsym += 1; strb += len(name) + 1
        if re.match(r'^\$[adt](\.|$)', name): mapsym += 1
        if name.startswith('.L'): lsym += 1
    off['data'] = (off['data'] + 3) // 4 * 4 + nsym * 16 + strb + nsym
    pages = sum((v + PAGE - 1) // PAGE * PAGE for v in off.values() if v)
    return dict(core=dict(off), pages=pages, init=init, pcpu=pcpu, nsym=nsym, strb=strb, mapsym=mapsym, lsym=lsym, exidx=exidx)
def secsum(e):
    c = collections.Counter()
    for s in e[1]:
        if s['flags'] & A_ and s['size']: c[fam(s['name'])] += s['size']
    return c
# ================================================================ 0 inputs
B4 = last(G + '/s104-*'); W2 = last(G + '/s102d-*')
print('== 0 inputs\n   s104 %s\n   s102d %s' % (B4, W2))
OURK = sorted(glob.glob(B4 + '/krepo/tztv-kernel*.rpm')) if B4 else []
if W2: OURK += [p for p in glob.glob(W2 + '/T/GBS-ROOT/local/repos/*/armv7l/RPMS/tztv-kernel*.rpm') if os.path.basename(p) not in set(map(os.path.basename, OURK))]
print('   our kernel rpms: %s' % ' '.join(os.path.basename(p) for p in OURK))
def primary(base):
    try:
        loc = {x.get('type'): x.find(MD + 'location').get('href') for x in ET.fromstring(get(base + 'repodata/repomd.xml')).findall(MD + 'data')}
        out = {}
        for ev, el in ET.iterparse(io.BytesIO(gzip.decompress(get(base + loc['primary']))), events=('end',)):
            if el.tag == C + 'package':
                if el.findtext(C + 'arch') in ('armv7l', 'noarch'): out[el.findtext(C + 'name')] = base + el.find(C + 'location').get('href')
                el.clear()
        return out
    except Exception as ex: print('   repo %s: %s' % (base, ex)); return {}
PR = primary(PROD + 'packages/'); PD = primary(PROD + 'debug/')
print('   product repo: %d packages; debug repo: %d' % (len(PR), len(PD)))
print('   product kernel packages: %s' % ' '.join(sorted(n for n in list(PR) + list(PD) if n.startswith('tztv-kernel'))))
def pget(name, repo):
    u = repo.get(name)
    if not u: return None
    p = os.path.join(X, 'dl', os.path.basename(u)); os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p): open(p + '.part', 'wb').write(get(u)); os.rename(p + '.part', p)
    return p
# ================================================================ 1 kernel config
print('== 1 kernel .config (perf): product kernel-devel vs ours')
ourdev = [p for p in OURK if rname(p) == 'tztv-kernel-devel']; prdev = pget('tztv-kernel-devel', PR)
cfg = {}
for side, rp in (('product', prdev), ('ours', ourdev[0] if ourdev else None)):
    if not rp: print('   %s: no kernel-devel rpm' % side); continue
    dd = extract(rp, '%s/kdev_%s' % (X, side)); c = glob.glob(dd + '/**/kernel_header/perf/.config', recursive=True)
    cfg[side] = dict(re.findall(r'^(CONFIG_[A-Za-z0-9_]+)=(.*)$', open(c[0]).read(), re.M)) if c else {}
    print('   %s: %s, %d options' % (side, os.path.relpath(c[0], dd) if c else 'NO .config', len(cfg[side])))
KEYS = r'^CONFIG_(THUMB2_KERNEL|ARM_UNWIND|UNWINDER_\w+|LD_DEAD_CODE_DATA_ELIMINATION|LD_IS_\w+|LTO\w*|CC_IS_\w+|CC_VERSION_TEXT|KALLSYMS\w*|' \
       r'FUNCTION_ALIGNMENT\w*|CC_OPTIMIZE\w+|STRICT_\w*RWX|DEBUG_INFO\w*|FUNCTION_TRACER|DYNAMIC_FTRACE|FTRACE|JUMP_LABEL|STACKPROTECTOR\w*|' \
       r'INIT_STACK\w+|FORTIFY_SOURCE|UBSAN|KASAN|SLUB_DEBUG|BUG|PRINTK|MODVERSIONS|MODULE_UNLOAD|HIGHMEM|ARM_LPAE|VMSPLIT\w*|MLGO\w*|' \
       r'ARM_PATCH_PHYS_VIRT|CPU_SW_DOMAIN_PAN|HARDEN_BRANCH_PREDICTOR|CPU_SPECTRE|FRAME_POINTER|AEABI|VFP|NEON|KERNEL_MODE_NEON|' \
       r'CC_HAS_\w*ALIGN\w*|TRIM_UNUSED_KSYMS|IKCONFIG\w*|IKHEADERS|BTF\w*|SCHED_DEBUG|DEBUG_KERNEL|EXPERT|SMP|NR_CPUS|ZBOOT_ROM)$'
if cfg:
    ks = sorted(k for k in set().union(*[set(v) for v in cfg.values()]) if re.match(KEYS, k))
    for k in ks: print('   %-40s product %-14s ours %s' % (k, cfg.get('product', {}).get(k, '-')[:40], cfg.get('ours', {}).get(k, '-')[:40]))
    if len(cfg) == 2:
        dk = sorted(k for k in set(cfg['product']) | set(cfg['ours']) if cfg['product'].get(k) != cfg['ours'].get(k) and not re.match(KEYS, k))
        print('   other differing options: %d' % len(dk))
        for k in dk[:80]: print('      %-44s %-12s %s' % (k, cfg['product'].get(k, '-')[:30], cfg['ours'].get(k, '-')[:30]))
        KALLSYMS_ALL = cfg['ours'].get('CONFIG_KALLSYMS_ALL') == 'y'
# ================================================================ 2 kernel tree facts
print('== 2 kernel tree (s102d staged vdlinux = @14571061 + 14600285)')
K = None
if W2:
    for p in glob.glob(W2 + '/src/vdlinux/**/arch/arm/Kconfig', recursive=True):
        if os.path.exists(os.path.join(p[:-len('/arch/arm/Kconfig')], 'kernel/module/main.c')): K = p[:-len('/arch/arm/Kconfig')]; break
print('   tree: %s' % K)
def grep(f, pat, ctx=0, maxn=40):
    p = os.path.join(K, f)
    if not os.path.exists(p): print('   (%s missing)' % f); return
    L = open(p, encoding='latin-1').read().split('\n'); n = 0; done = set()
    for i, x in enumerate(L):
        if re.search(pat, x):
            for j in range(max(0, i - ctx), min(len(L), i + ctx + 1)):
                if j not in done: print('   %s:%d| %s' % (f, j + 1, L[j].rstrip()[:170])); done.add(j)
            n += 1
            if n >= maxn: break
def func(f, name, maxl=60):
    p = os.path.join(K, f)
    if not os.path.exists(p): print('   (%s missing)' % f); return
    L = open(p, encoding='latin-1').read().split('\n')
    for i, x in enumerate(L):
        if re.match(r'^[a-z].*\b%s\(' % name, x) and not x.rstrip().endswith(';'):
            j = i
            while j < len(L) and j < i + maxl:
                print('   %s:%d| %s' % (f, j + 1, L[j].rstrip()[:170]))
                if L[j].startswith('}'): break
                j += 1
            return
    print('   (%s not found in %s)' % (name, f))
if K:
    print('-- arch/arm/Kconfig'); grep('arch/arm/Kconfig', r'LD_DEAD_CODE|LTO_CLANG|config THUMB2_KERNEL|ARM_UNWIND|CFI_CLANG|FUNCTION_ALIGNMENT|HAVE_LD_DEAD', 1)
    grep('arch/arm/Kconfig', r'^config THUMB2_KERNEL', 8, 1)
    print('-- init/Kconfig'); grep('init/Kconfig', r'^config (LD_DEAD_CODE_DATA_ELIMINATION|LD_CAN_USE_KEEP_IN_OVERLAY|CC_OPTIMIZE_FOR_SIZE)|^config TRIM_UNUSED_KSYMS', 6, 4)
    print('-- arch/Kconfig'); grep('arch/Kconfig', r'^config (LTO_CLANG|ARCH_SUPPORTS_LTO_CLANG|LTO_CLANG_THIN|HAS_LTO_CLANG)\b', 8, 4)
    print('-- Makefile'); grep('Makefile', r'LDFLAGS.*(-O|icf|gc-sections)|function-sections|data-sections|falign|enable-ml|regalloc|mllvm|CC_OPTIMIZE|KBUILD_CFLAGS.*-O[0-9s]|ld-option|LD_DEAD')
    print('-- arch/arm/Makefile'); grep('arch/arm/Makefile', r'movt|-marm|-mthumb|THUMB2|-mabi|-mfpu|-mtune|-march|CFLAGS_ABI|AFLAGS_')
    print('-- arch/arm/kernel/vmlinux.lds.S (discards / KEEP count)'); grep('arch/arm/kernel/vmlinux.lds.S', r'DISCARD|exidx|ARM_UNWIND', 0, 20)
    print('-- module loader'); func('kernel/module/kallsyms.c', 'is_core_symbol', 40); func('kernel/module/main.c', 'module_memory_alloc', 45)
    grep('kernel/module/main.c', r'SHF_RO_AFTER_INIT|ro_after_init|__jump_table|module_init_layout_section|strstarts\(sname', 0, 20)
    func('kernel/module/main.c', 'module_init_layout_section', 20)
# ================================================================ 3 kernel images and symbols
print('== 3 kernel image: product (clang 20 + GNU ld) vs ours (clang 22.1.8 + LLD + MLGO)')
KI = {}
for side, rps in (('product', [pget(n, PR) or pget(n, PD) for n in sorted(set(PR) | set(PD)) if n.startswith('tztv-kernel') and ('perf' in n or n == 'tztv-kernel-debuginfo')]),
                  ('ours', [p for p in OURK if 'perf' in rname(p) or rname(p) == 'tztv-kernel-debuginfo'])):
    dd = '%s/k_%s' % (X, side)
    for rp in rps:
        if rp: extract(rp, dd + '/' + os.path.basename(rp))
    files = [p for p in glob.glob(dd + '/**/*', recursive=True) if os.path.isfile(p) and not p.endswith('.ko') and '/kernel_header/' not in p]
    big = sorted(files, key=lambda p: -os.path.getsize(p))[:12]
    print('-- %s: largest files' % side)
    for p in big: print('      %12d  %s' % (os.path.getsize(p), p.split('/', 4)[-1][-110:]))
    for p in files:
        b = os.path.basename(p)
        if re.match(r'^(vmlinux.*|.*\.debug)$', b) and 'vmlinux' in p:
            e = elf(p)
            if e and any(s['name'] == '.text' for s in e[1]) and 'vm' not in KI.get(side, {}): KI.setdefault(side, {})['vm'] = (p, e)
        if b.startswith('System.map') and 'map' not in KI.get(side, {}): KI.setdefault(side, {})['map'] = p
    print('   %s: vmlinux ELF %s; System.map %s' % (side, KI.get(side, {}).get('vm', ('-',))[0][-90:], KI.get(side, {}).get('map', '-')[-90:]))
def mapsyms(p):
    L = []
    for x in open(p, encoding='latin-1'):
        m = re.match(r'^([0-9a-f]{8}) (\w) (\S+)', x)
        if m: L.append((int(m.group(1), 16), m.group(2), m.group(3)))
    L.sort(); out = []
    for i in range(len(L) - 1):
        out.append((L[i][2], L[i + 1][0] - L[i][0], L[i][1]))
    return out, {n: a for a, t, n in L}
def bounds(m):
    for a, b, n in (('_stext', '_etext', 'text'), ('__start_rodata', '__end_rodata', 'rodata'), ('__init_begin', '__init_end', 'init'),
                    ('_sdata', '_edata', 'data'), ('__bss_start', '__bss_stop', 'bss'), ('__start_ro_after_init', '__end_ro_after_init', 'ro_after_init'),
                    ('kallsyms_offsets', 'kallsyms_relative_base', 'kallsyms_offsets'), ('kallsyms_names', 'kallsyms_markers', 'kallsyms_names'),
                    ('__start___ksymtab', '__stop___ksymtab', '__ksymtab'), ('__start___ksymtab_gpl', '__stop___ksymtab_gpl', '__ksymtab_gpl'),
                    ('__start___ex_table', '__stop___ex_table', '__ex_table'), ('__start___jump_table', '__stop___jump_table', '__jump_table'),
                    ('__start___bug_table', '__stop___bug_table', '__bug_table'), ('__start_mcount_loc', '__stop_mcount_loc', 'mcount_loc')):
        if a in m and b in m: yield n, m[b] - m[a]
norm = lambda n: re.sub(r'\.(llvm|isra|constprop|part|cold|lto_priv|localalias)\.\d+.*$', '', n)
if all('map' in KI.get(s, {}) for s in ('product', 'ours')):
    MP = {s: mapsyms(KI[s]['map']) for s in ('product', 'ours')}
    print('-- region sizes from System.map (B): product / ours / delta')
    bp, bo = dict(bounds(MP['product'][1])), dict(bounds(MP['ours'][1]))
    for n in bp:
        if n in bo: print('   %-18s %11d %11d %+10d' % (n, bp[n], bo[n], bo[n] - bp[n]))
    for t, lab in (('tT', 'text'), ('rR', 'rodata'), ('dD', 'data'), ('bB', 'bss')):
        A = collections.Counter(); Bc = collections.Counter()
        for n, sz, ty in MP['product'][0]:
            if ty in t and sz < 1 << 22: A[norm(n)] += sz
        for n, sz, ty in MP['ours'][0]:
            if ty in t and sz < 1 << 22: Bc[norm(n)] += sz
        dl = sorted(set(A) | set(Bc), key=lambda n: Bc[n] - A[n])
        print('-- %s symbols (type %s): %d -> %d, only product %d, only ours %d; top 25 growth, top 10 shrink' % (lab, t, len(A), len(Bc), len(set(A) - set(Bc)), len(set(Bc) - set(A))))
        for n in dl[::-1][:25]: print('   + %-50s %9d %9d %+8d' % (n[:50], A[n], Bc[n], Bc[n] - A[n]))
        for n in dl[:10]: print('   - %-50s %9d %9d %+8d' % (n[:50], A[n], Bc[n], Bc[n] - A[n]))
        if lab == 'rodata':
            pre = collections.Counter()
            for n in set(A) | set(Bc): pre[re.sub(r'[._]?[0-9]+$', '', re.split(r'\.', n)[0])[:24] if n.startswith(('__', '.', 'CSWTCH', 'switch')) else 'named objects'] += Bc[n] - A[n]
            print('   rodata delta by symbol kind: %s' % ', '.join('%s %+d' % kv for kv in pre.most_common(12)))
for side in ('product', 'ours'):
    v = KI.get(side, {}).get('vm')
    if not v: continue
    p, (d, secs, syms) = v; print('-- %s vmlinux sections (alloc)' % side)
    for s in secs:
        if s['flags'] & A_ and s['size'] > 4096: print('      %-28s %10d  align %d' % (s['name'], s['size'], s['align']))
    ro = [s for s in secs if s['name'] == '.rodata' and s['type'] == 1]
    if ro:
        blob = d[ro[0]['off']:ro[0]['off'] + ro[0]['size']]; strs = set(m.group(0) for m in re.finditer(rb'[\x09\x0a\x20-\x7e\x01]{4,}(?=\x00)', blob))
        rv = sorted(x[::-1] for x in strs); tail = sum(len(rv[i]) + 1 for i in range(len(rv) - 1) if rv[i + 1].startswith(rv[i]))
        print('   .rodata strings (>=4 chars, NUL-terminated): %d distinct, %d B; proper suffixes of another string (tail-merge candidates): %d B' % (len(strs), sum(len(s) + 1 for s in strs), tail))
# ================================================================ 4 modules: GCC vs clang, same sources
print('== 4 modules: GCC 14.2 vs clang 22.1.8 (run-time size = linux-6.12 module layout, KALLSYMS_ALL=%s)' % KALLSYMS_ALL)
def newest(dirs, sub):
    out = {}
    for w in dirs:
        for p in glob.glob(w + sub):
            b = os.path.basename(p)
            if re.search(r'-(debuginfo|debugsource)-', b) or b.startswith('tztv-kernel'): continue
            out[rname(p)] = p
    return out
CL = newest(sorted(glob.glob(G + '/s104-*'))[-1:] + sorted(glob.glob(G + '/s108-*')) + sorted(glob.glob(G + '/s108b-*')) + sorted(glob.glob(G + '/s108d-*')), '/GBS-ROOT/local/repos/lite/armv7l/RPMS/*.armv7l.rpm')
GB = newest(sorted(glob.glob(G + '/s111-*')) + sorted(glob.glob(G + '/s111b-*')), '/b/GBS-ROOT/local/repos/lite/armv7l/RPMS/*.armv7l.rpm')
print('   clang packages %d; GCC same-source builds %d; rest from the product repo' % (len(CL), len(GB)))
rows = []; T = collections.Counter(); FG = collections.Counter(); FC = collections.Counter(); miss = []
for n in sorted(CL):
    gr = GB.get(n) or pget(n, PR); src = 'b' if n in GB else 'repo'
    if not gr: miss.append(n); continue
    dg = extract(gr, '%s/m/%s/g' % (X, n)); dc = extract(CL[n], '%s/m/%s/c' % (X, n))
    for kc in glob.glob(dc + '/**/*.ko', recursive=True):
        kg = dg + kc[len(dc):]
        eg, ec = elf(kg), elf(kc)
        if not eg or not ec: continue
        a, b = mod_runtime(eg), mod_runtime(ec); FG.update(secsum(eg)); FC.update(secsum(ec))
        rows.append((n, kc[len(dc):], src, a, b))
        for k in ('text', 'rodata', 'ro_after_init', 'data'): T['g_' + k] += a['core'].get(k, 0); T['c_' + k] += b['core'].get(k, 0)
        for k in ('pages', 'init', 'pcpu', 'nsym', 'strb', 'mapsym', 'lsym', 'exidx'): T['g_' + k] += a[k]; T['c_' + k] += b[k]
print('   matched .ko: %d (packages without a product rpm: %s)' % (len(rows), ' '.join(miss) or '-'))
vt = collections.Counter(re.search(r'/(debug|perf|release)/', r[1]).group(1) if re.search(r'/(debug|perf|release)/', r[1]) else 'single' for r in rows)
print('   .ko per variant directory: %s' % dict(vt))
sel = [r for r in rows if '/debug/' not in r[1] and '/release/' not in r[1]]
print('-- totals over %d .ko (perf + single-variant; debug/release excluded)' % len(sel))
S2 = collections.Counter()
for n, p, src, a, b in sel:
    for k in ('text', 'rodata', 'ro_after_init', 'data'): S2['g_' + k] += a['core'].get(k, 0); S2['c_' + k] += b['core'].get(k, 0)
    for k in ('pages', 'init', 'pcpu', 'nsym', 'strb', 'mapsym', 'lsym', 'exidx'): S2['g_' + k] += a[k]; S2['c_' + k] += b[k]
for k, lab in (('text', 'core text'), ('rodata', 'core rodata'), ('ro_after_init', 'ro_after_init'), ('data', 'core data incl. kallsyms copy'),
               ('pages', 'RUN-TIME (page-aligned, = lsmod size)'), ('init', '.init* (freed after load)'), ('pcpu', 'percpu'), ('nsym', 'core kallsyms symbols'),
               ('strb', 'core kallsyms strings B'), ('mapsym', '  of them mapping symbols $a/$d/$t'), ('lsym', '  of them .L symbols'), ('exidx', 'loaded .ARM.exidx/extab')):
    print('   %-40s GCC %12d  clang %12d  %+10d' % (lab, S2['g_' + k], S2['c_' + k], S2['c_' + k] - S2['g_' + k]))
print('-- section families over all matched .ko (alloc, B): GCC / clang / delta')
for k in sorted(set(FG) | set(FC), key=lambda k: -max(FG[k], FC[k]))[:28]: print('   %-28s %12d %12d %+10d' % (k, FG[k], FC[k], FC[k] - FG[k]))
print('-- run-time delta per module (perf/single), top 25 growth and top 15 shrink: d_pages d_text d_rodata d_data d_ksym_B module')
D = sorted(((b['pages'] - a['pages'], b['core'].get('text', 0) - a['core'].get('text', 0), b['core'].get('rodata', 0) - a['core'].get('rodata', 0),
             b['core'].get('data', 0) - a['core'].get('data', 0), (b['nsym'] * 17 + b['strb']) - (a['nsym'] * 17 + a['strb']), n + ':' + os.path.basename(p) + ('' if src == 'b' else ' [repo]')) for n, p, src, a, b in sel), reverse=True)
for r in D[:25]: print('   %+8d %+9d %+9d %+8d %+8d  %s' % r)
for r in D[-15:]: print('   %+8d %+9d %+9d %+8d %+8d  %s' % r)
print('-- per package (perf/single): .ko, GCC pages, clang pages, delta')
P = collections.defaultdict(lambda: [0, 0, 0])
for n, p, src, a, b in sel: P[n][0] += 1; P[n][1] += a['pages']; P[n][2] += b['pages']
for n in sorted(P, key=lambda n: P[n][2] - P[n][1]): print('   %-36s %4d %10d %10d %+9d' % (n, P[n][0], P[n][1], P[n][2], P[n][2] - P[n][1]))
# biggest clang-only text growth: per-function view for the top 3 modules
print('-- top 3 text-growth modules: functions (clang - GCC), top 12 each')
for r in sorted(sel, key=lambda r: -(r[4]['core'].get('text', 0) - r[3]['core'].get('text', 0)))[:3]:
    n, p, src, a, b = r; F = []
    for tag, d in (('g', 'g'), ('c', 'c')):
        e = elf('%s/m/%s/%s%s' % (X, n, d, p)); c = collections.Counter()
        for nm_, v, sz, info, shn in e[2]:
            if sz and (info & 0xf) == 2 and shn < len(e[1]) and e[1][shn]['flags'] & X_: c[norm(nm_)] += sz
        F.append(c)
    print('   %s %s: functions %d -> %d' % (n, os.path.basename(p), len(F[0]), len(F[1])))
    for f in sorted(set(F[0]) | set(F[1]), key=lambda f: -(F[1][f] - F[0][f]))[:12]: print('      %-48s %8d %8d %+7d' % (f[:48], F[0][f], F[1][f], F[1][f] - F[0][f]))
# ================================================================ 5 in-tree modules (tztv-kernel-perf): product clang 20 vs ours clang 22
print('== 5 in-tree modules of tztv-kernel-perf: product vs ours (run-time model)')
ip = glob.glob(X + '/k_product/**/*.ko', recursive=True); io_ = glob.glob(X + '/k_ours/**/*.ko', recursive=True)
bo = {os.path.basename(p): p for p in io_}; tot = collections.Counter(); nm2 = 0
for p in ip:
    q = bo.get(os.path.basename(p))
    if not q: continue
    a, b = elf(p), elf(q)
    if not a or not b: continue
    ra, rb = mod_runtime(a), mod_runtime(b); nm2 += 1
    for k in ('pages', 'nsym', 'strb', 'exidx'): tot['p_' + k] += ra[k]; tot['o_' + k] += rb[k]
    for k in ('text', 'rodata', 'data'): tot['p_' + k] += ra['core'].get(k, 0); tot['o_' + k] += rb['core'].get(k, 0)
print('   matched %d (product %d, ours %d)' % (nm2, len(ip), len(io_)))
for k in ('text', 'rodata', 'data', 'pages', 'nsym', 'strb', 'exidx'): print('   %-8s product %11d  ours %11d  %+9d' % (k, tot['p_' + k], tot['o_' + k], tot['o_' + k] - tot['p_' + k]))
print('X31_DONE')
