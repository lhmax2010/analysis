"""One offline build in a NEW output directory. Inputs and layout in PROTOCOL.md."""
import hashlib
import os
from pathlib import Path
import subprocess as sp
import sys

kit = Path(__file__).resolve().parent
root = Path(sys.argv[1]).resolve()
tc = root / 'toolchain'
src = root / 'source'
work = root / 'cache'
out = root / 'bin'
cc = tc / 'usr/bin/arm-linux-gnueabihf-gcc-13'
env = dict(os.environ, TMPDIR=str(work), LD_LIBRARY_PATH=str(tc / 'usr/lib/x86_64-linux-gnu'),
           SOURCE_DATE_EPOCH='1704067200', LC_ALL='C')
flags = '-O2 -static -march=armv7-a -mfloat-abi=hard -mfpu=vfpv3-d16 -s'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(name, files, options=(), libs=()):
    path = out / name
    sp.run([cc, '-B'+str(cc.parent)+'/', '--sysroot='+str(tc), *flags.split(), *options,
            *files, *libs, '-o', path], env=env, check=True)
    info = sp.check_output(['readelf', '-hAld', path], text=True, env=env)
    if not all(k in info for k in ('ELF32', 'ARM', 'VFP registers', 'Tag_CPU_arch: v7')) or \
            'INTERP' in info or 'NEEDED' in info:
        raise RuntimeError(info)
    print(sha(path), name, flush=True)


def netlib(name, digest):
    path = src / name
    if sha(path) != digest:
        raise ValueError(name)
    return path.read_text()


core = src / 'coremark'
commit = sp.check_output(['git', '-C', core, 'rev-parse', 'HEAD'], text=True).strip()
if commit != '96a71e474305e2ba177bcc5427a46f5429582bc8' or sp.check_output(
        ['git', '-C', core, 'status', '--porcelain']):
    raise ValueError('CoreMark checkout')
archive = netlib('dhry-c', '038a7e9169787125c3451a6c941f3aca5db2d2f3863871afcdce154ef17f4e3e')
w = netlib('whetstone.c', '333e4ceca042c146f63eec605573d16ae8b07166cbc44a17bec1ea97c6f1efbf')
for f in ('dhry.h', 'dhry_1.c', 'dhry_2.c'):
    body = archive.split('sed >'+f+' ', 1)[1].split('\n', 1)[1].split('//GO.SYSIN DD '+f, 1)[0]
    body = '\n'.join(line.removeprefix('-') for line in body.splitlines()) + '\n'
    body = body.replace('extern char     *malloc ();', '').replace('extern  int     times ();', '')
    body = body.replace('\nmain ()', '\nint main ()').replace('\n}\n\n\nProc_1 (', '\n  return 0;\n}\n\n\nProc_1 (')
    (work / f).write_text('#include <stdlib.h>\n#include <string.h>\n' + body)
w = w.replace('long startsec, finisec;', 'double startsec, finisec;').replace(
    'Duration: %ld', 'Duration: %.6f').replace('time(0)', 'seconds()')
w = w.replace('#include <time.h>', '''#include <time.h>
static double seconds(void) {
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t)) exit(2);
    return t.tv_sec + t.tv_nsec * 1e-9;
}''')
# Retain the module endpoints without printing from the timed region.
w = w[:w.index('printf("%7ld')] + 'static volatile double sink;\n\tsink=N+J+K+X1+X2+X3+X4;\n}\n#endif\n'
(work / 'whetstone.c').write_text(w)
out.mkdir()
print(sp.check_output([cc, '--version'], env=env, text=True).splitlines()[0])
print(sha(cc), cc.name)
print(flags)
build('coremark', [core / f for f in ('core_main.c', 'core_state.c', 'core_matrix.c',
                                      'core_list_join.c', 'core_util.c', 'posix/core_portme.c')],
      ['-I'+str(core), '-I'+str(core/'posix'), '-DITERATIONS=0', '-DPERFORMANCE_RUN=1',
       '-DFLAGS_STR="'+flags+'"'])
build('dhry', [work / 'dhry_1.c', work / 'dhry_2.c'], ['-std=gnu89', '-DHZ=100'])
build('whet', [work / 'whetstone.c'], ['-DPRINTOUT'], ['-lm'])
build('micro', [kit / 'micro.c'], ['-Wall', '-Wextra', '-Werror'])
