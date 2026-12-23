"""0016 D workstation size check. Run in the checkout with the 0015 build tree intact.
python3.10 -B sizeproxy.py PATH_TO_CLANG PATH_TO_RESOURCE_DIR OUTPUT_DIR
No device connection or staging. Only .text is reported as size.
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
common='-static -march=armv7-a -mfloat-abi=hard -mfpu=vfpv3-d16 -s'.split()
rows=[]
def measure(path,name,cc,flags,base=None):
    elf=read('readelf','-hAl',path)
    assert 'hard-float ABI' in elf and 'ELF32' in elf and 'INTERP' not in elf
    assert 'Tag_CPU_arch: v7' in elf and 'Tag_ABI_VFP_args: VFP registers' in elf
    report=read('size','-A',path)
    meta.append(report)
    text=int(re.search(r'(?m)^\.text\s+(\d+)',report)[1])
    rows.append([name,cc,flags,text,text-base if base else '',
                 f'{100*(text-base)/base:+.4f}' if base else '',sha(path)])
    return text
for name, files in sources.items():
    for opt in ['-O2','-Os']:
        base=None
        for no in [False,True]:
            flags=[opt]+(['-mno-movt'] if no else [])+common
            opts=['-std=gnu89','-DHZ=100'] if name=='dhry' else [
                '-I'+str(core),'-I'+str(core/'posix'),'-DITERATIONS=0','-DPERFORMANCE_RUN=1',
                '-DFLAGS_STR="'+' '.join(flags)+'"']
            obj=out/(name+opt+('-no-movt' if no else ''))
            argv=[clang,*target,*flags,*opts,*files,'-o',obj]
            meta.append(shlex.join([str(k) for k in argv]))
            sp.run(argv,check=True,env=env)
            n=measure(obj,name,'clang',opt+(' -mno-movt' if no else ''),base)
            if not no:
                base=n
    frozen=a/'bin'/name
    assert sha(frozen)+' '+name in (kit/'build.txt').read_text().splitlines()
    measure(frozen,name,'GCC 13.3.0 frozen','-O2')
with (out/'D-text.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['program','driver','options','text_bytes','delta_B','delta_pct','sha256'])
    w.writerows(rows)
(out/'D-build.txt').write_text('\n'.join(x.rstrip() for x in '\n'.join(meta).splitlines()).rstrip()+'\n')
print(rows)
