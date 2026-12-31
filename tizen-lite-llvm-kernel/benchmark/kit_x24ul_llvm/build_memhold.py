"""Build memhold offline from the kit's SHA-pinned Ubuntu Noble archives."""

import argparse
import hashlib
import os
from pathlib import Path
import shlex
import subprocess
from tempfile import TemporaryDirectory

KIT = Path(__file__).resolve().parent
FLAGS = '-O2 -static -march=armv7-a -mfloat-abi=hard -mfpu=vfpv3-d16 -s -Wall -Wextra -Werror'.split()


def sha256(path):
    with path.open('rb') as stream:
        digest = hashlib.sha256()
        for block in iter(lambda: stream.read(1024*1024), b''):
            digest.update(block)
    return digest.hexdigest()


def pinned_archives(debs):
    paths = []
    for line in (KIT/'toolchain.sha256').read_text().splitlines():
        expected, name = line.split()
        path = debs/Path(name).name
        if not path.is_file():
            raise SystemExit(f'Pinned toolchain archive missing: {path.name}')
        if sha256(path) != expected:
            raise SystemExit(f'Pinned toolchain archive hash mismatch: {path.name}')
        paths.append(path)
    return paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('debs', type=Path, help='directory containing the eight pinned .deb files')
    parser.add_argument('output', type=Path, help='new output path on the workstation')
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists() or output.is_symlink():
        parser.error('output path already exists')
    archives = pinned_archives(args.debs.resolve())
    with TemporaryDirectory(prefix='memhold-build-', dir=output.parent) as directory:
        work = Path(directory)
        tc, scratch = work/'toolchain', work/'cache'
        tc.mkdir()
        scratch.mkdir()
        for archive in archives:
            subprocess.run(['dpkg-deb', '-x', archive, tc], check=True)
        cc = tc/'usr/bin/arm-linux-gnueabihf-gcc-13'
        expected = (KIT/'build.txt').read_text().splitlines()[1].split()[0]
        if sha256(cc) != expected:
            raise SystemExit('Pinned compiler binary hash mismatch')
        env = dict(os.environ, TMPDIR=str(scratch), LC_ALL='C', SOURCE_DATE_EPOCH='1704067200',
                   LD_LIBRARY_PATH=str(tc/'usr/lib/x86_64-linux-gnu'))
        built = work/'memhold'
        command = [str(cc), '-B'+str(cc.parent)+'/', '--sysroot='+str(tc),
                   *FLAGS, str(KIT/'memhold.c'), '-o', str(built)]
        print('TMPDIR='+shlex.quote(str(scratch)),
              'LD_LIBRARY_PATH='+shlex.quote(env['LD_LIBRARY_PATH']),
              'SOURCE_DATE_EPOCH=1704067200 LC_ALL=C', shlex.join(command), flush=True)
        subprocess.run(command, env=env, check=True)
        info = subprocess.check_output(['readelf', '-hAld', built], text=True, env=env)
        if (not all(field in info for field in ('ELF32', 'ARM', 'VFP registers', 'Tag_CPU_arch: v7'))
                or 'INTERP' in info or 'NEEDED' in info):
            raise SystemExit('Built memhold did not match the kit static ARM ELF checks')
        print(sha256(KIT/'memhold.c'), 'memhold.c')
        print(sha256(built), 'memhold')
        built.rename(output)


if __name__ == '__main__':
    main()
