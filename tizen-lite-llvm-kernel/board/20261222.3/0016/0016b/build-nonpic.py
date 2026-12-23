"""0016b non-PIC relocation gate. Run in the checkout with the 0015 build tree intact.
python3.10 -B build-nonpic.py PATH_TO_CLANG PATH_TO_RESOURCE_DIR OUTPUT_DIR
No device connection or staging.
"""
from pathlib import Path
import csv, hashlib, os, re, shlex, subprocess as sp, sys

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

clang, resource, out = [Path(v).resolve() for v in sys.argv[1:]]
out.mkdir(parents=True, exist_ok=True)
a = Path('.0015').resolve()
tc = a / 'toolchain'
core = a / 'source/coremark'
dhry = a / 'cache'
gcc = tc / 'usr/lib/gcc-cross/arm-linux-gnueabihf/13'
lib = tc / 'usr/arm-linux-gnueabihf'
kit = Path('tizen-lite-llvm-kernel/benchmark/kit')
env = dict(os.environ, TMPDIR=str(out), SOURCE_DATE_EPOCH='1704067200',
           LC_ALL='C', LD_LIBRARY_PATH=str(tc/'usr/lib/x86_64-linux-gnu'))
def read(*args):
    return sp.check_output(args, text=True, env=env)

assert read('git','-C',core,'rev-parse','HEAD').strip() == '96a71e474305e2ba177bcc5427a46f5429582bc8'
assert not read('git','-C',core,'status','--porcelain')
assert sha(a/'source/dhry-c') == '038a7e9169787125c3451a6c941f3aca5db2d2f3863871afcdce154ef17f4e3e'
for f, digest in [
    ('dhry.h','a3ffff27715142efec96a769ab3f8a046ba34bd1eaac6b8e7a6dbd348bd6c181'),
    ('dhry_1.c','2fc64fb222df5e7ac722b76b1107d3de5391e96b5e4cbc27276f5cdf9f990d5b'),
    ('dhry_2.c','c4adf5230ddf154e4d3a3b52324e6029b6fbb44f80fcaf3d0fa929a90bbdc9c1')]:
    assert sha(dhry/f)==digest
meta=[read(clang,'--version'),read('size','--version').splitlines()[0]]
for f in [clang,lib/'lib/libc.a',gcc/'libgcc.a',tc/'usr/bin/arm-linux-gnueabihf-ld',kit/'build.txt']:
    meta.append(sha(f)+'  '+str(f))
target=['--target=arm-linux-gnueabihf','-resource-dir='+str(resource),'--sysroot='+str(tc),
        '--gcc-install-dir='+str(gcc),'-B'+str(tc/'usr/bin')+'/', '-isystem',str(lib/'include'),
        '-L'+str(lib/'lib')]
sources={'coremark':[core/f for f in ('core_main.c','core_state.c','core_matrix.c',
         'core_list_join.c','core_util.c','posix/core_portme.c')],
         'dhry':[dhry/'dhry_1.c',dhry/'dhry_2.c']}
common = '-fno-pic -fno-pie -no-pie -static -march=armv7-a -mfloat-abi=hard -mfpu=vfpv3-d16 -s'.split()
objdump = tc/'usr/bin/arm-linux-gnueabihf-objdump'
metrics = ['MOVW_ABS_NC', 'MOVT_ABS', 'PC_relative_LDR', 'LDR_to_ABS32', 'PC_relative_VLDR', 'ABS32_in_text', 'object_text_B']
ledger, gates, sizes, evidence, links = [], [], [], [], []

def table(name, header, data):
    with (out/name).open('w') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(header)
        writer.writerows(data)

def invoke(argv):
    meta.append(shlex.join([str(x) for x in argv]))
    sp.run(argv, check=True, env=env)

def inspect(obj):
    listing = read('readelf','-rW',obj)
    code = read(objdump, '-d', '-j', '.text', obj)
    # In A32, LDR with PC as base is the literal form. Read instructions,
    # not data words, using the ELF's mapping symbols via objdump.
    loads = [l for l in code.splitlines() if re.search(
        r'\sldr(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al)?\s+[^,]+,\s*\[pc[,\]]', l)]
    floats = [l for l in code.splitlines() if re.search(r'\svldr\S*\s+[^,]+,\s*\[pc[,\]]', l)]
    text_rels = []
    in_text = False
    for line in listing.splitlines():
        if line.startswith('Relocation section '):
            in_text = "'.rel.text'" in line
        if in_text and 'R_ARM_' in line:
            text_rels.append(line.rstrip())
    ptrs = {int(l.split()[0],16) for l in text_rels if 'R_ARM_ABS32' in l}
    targets = [int(re.search(r'@\s+([a-f0-9]+)\s',l)[1],16) for l in loads]
    report = read('size','-A',obj)
    text = int(re.search(r'(?m)^\.text\s+(\d+)', report)[1])
    evidence.extend([obj.name, *[l for l in text_rels if 'R_ARM_MOV' in l or 'R_ARM_ABS32' in l],
                     *[l.rstrip() for l in loads + floats], ''])
    return [len(re.findall(r'\bR_ARM_MOVW_ABS_NC\b', listing)),
            len(re.findall(r'\bR_ARM_MOVT_ABS\b', listing)), len(loads),
            sum(t in ptrs for t in targets), len(floats), len(ptrs), text]

def passes(totals, no_movt):
    w,t = totals[:2]
    return (w == t == 0) if no_movt else (w > 0 and t > 0)

if not __debug__:
    sys.exit('Run without python -O to keep all source and ELF checks active')
for name, files in sources.items():
    for opt in ['-O2','-Os']:
        for no in [False, True]:
            flags = [opt]+(['-mno-movt'] if no else [])+common
            opts = ['-std=gnu89','-DHZ=100'] if name=='dhry' else [
                '-I'+str(core),'-I'+str(core/'posix'),'-DITERATIONS=0','-DPERFORMANCE_RUN=1',
                '-DFLAGS_STR="'+' '.join(flags)+'"']
            stem = name+opt+('-no-movt' if no else '')
            objs, counts = [], []
            for src in files:
                obj = out/(stem+'-'+src.stem+'.o')
                compile_args = [clang,*target[:-1],*[x for x in flags if x not in ('-s','-no-pie')],
                                *opts,'-c',src,'-o',obj]
                probe = sp.run([*compile_args,'-###'],env=env,check=True,
                               capture_output=True,text=True).stderr
                assert '"-mrelocation-model" "static"' in probe
                assert ('"+no-movt"' in probe)==no
                invoke(compile_args)
                row = inspect(obj)
                ledger.append([stem,src.name,*row,sha(obj)])
                counts.append(row)
                objs.append(obj)
            totals = list(map(sum,zip(*counts)))
            gates.append([stem,len(objs),*totals,'PASS' if passes(totals,no) else 'STOP'])
            links.append((stem,flags,objs))

table('objects.csv',['variant','source',*metrics,'sha256'],ledger)
table('gate.csv',['variant','objects',*metrics,'gate'],gates)
(out/'relocations-and-loads.txt').write_text('\n'.join(evidence).rstrip()+'\n')
if len(gates)!=8 or any(row[-1]!='PASS' for row in gates):
    sys.exit('STOP: absolute relocation gate failed')

def measure(path, tag):
    elf = read('readelf','-hAl',path)
    assert 'hard-float ABI' in elf and 'ELF32' in elf and 'INTERP' not in elf
    assert 'Tag_CPU_arch: v7' in elf and 'Tag_ABI_VFP_args: VFP registers' in elf
    assert re.search(r'Type:\s+EXEC\b',elf)
    report = read('size','-A',path)
    meta.append(report)
    text = int(re.search(r'(?m)^\.text\s+(\d+)',report)[1])
    sizes.append([tag,text,sha(path)])

for stem,flags,objs in links:
    path = out/stem
    invoke([clang,*target,*flags,*objs,'-o',path])
    measure(path,stem)
for name in sources:
    path = a/'bin'/name
    assert sha(path)+' '+name in (kit/'build.txt').read_text().splitlines()
    measure(path,name+'-gcc-frozen')

table('executables.csv',['variant','linked_text_B','sha256'],sizes)
(out/'build.txt').write_text('\n'.join(x.rstrip() for x in '\n'.join(meta).splitlines()).rstrip()+'\n')
