"""Export the completed r0013ap results and K4 caller evidence without taking a build lock."""
import argparse
import base64
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zlib

TEMP = Path('/home1/chengkai/vd-tree/workspace/temp')
PINS = {
    'kernel': ('pm0013ap-kernel.', 'build.py.txt', '9370739f3e8636a5fdc19be514828e431fef92baad861c01318b9fd2f1eb279b'),
    'fixture': ('pm0013ac-read.', 'fixture.sh.txt', '120679758fabdbd2ca04acd5235e92bdf4860a83400217fba75cb9f46a8d07d8'),
    'pkg': ('pm0013-pkg.', 'pkg.py.txt', '3fb6e903601905f02acc00c50f47e8c3394abc12a1fbd9a3514180c8fc465e37'),
}
SYMBOL = 'asm_store_regs_values'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def checked(run, kind):
    prefix, filename, digest = PINS[kind]
    if run is None:
        runs = [d for d in TEMP.glob(prefix+'*') if (d/filename).is_file() and sha((d/filename).read_bytes()) == digest]
        if len(runs) != 1:
            return None, f'{len(runs)} matching directories; supply --{kind} with its reported WORKDIR'
        run = runs[0]
    run = run.resolve(strict=True)
    if run.parent != TEMP or not run.name.startswith(prefix) or sha((run/filename).read_bytes()) != digest:
        raise ValueError(f'{kind} run identity {run}')
    return run, str(run)


def read_result(run, name, result):
    p = run/name
    if p.is_file():
        raw = p.read_bytes()
        result[name] = {'sha256':sha(raw), 'data':raw.decode()}
    else:
        result[name] = {'status':'unavailable'}


def caller_context(lines):
    """Keep named callers/veneers and their bodies through the next symbol."""
    block = []
    for line in lines:
        if re.match(r'^\s*[0-9a-fA-F]+ <.+>:$', line.rstrip()) or line.startswith('Disassembly of section '):
            if any(SYMBOL in x for x in block):
                yield ''.join(block)
            block = []
        block.append(line)
    if any(SYMBOL in x for x in block):
        yield ''.join(block)


def kernel(run, result):
    for n in ('prebuild.json','identity.json','K1-unpatched/measurement.json',
              'K1-patched/measurement.json','K4/measurement.json','K5/measurement.json'):
        read_result(run,n,result)
    lane = run/'K4'
    for name in ('source-xrefs.txt','object-xrefs.txt','dump-callers.tsv','dump-body.tsv','static.json',
                 'restore-paths.tsv','reference-review.tsv','overflow-callers.tsv'):
        read_result(run,'K4/'+name,result)
    dis = lane/'disassembly.txt'
    if dis.is_file():
        with dis.open(errors='replace') as f:
            result['disassembly_named_callers_and_veneers'] = list(caller_context(f))
    src = lane/'vdlinux/linux-6.12/arch/arm/kernel/entry-armv.S'
    if src.is_file():
        lines = src.read_text().splitlines()
        result['entry-armv.S'] = {'sha256':sha(src.read_bytes()),
                                  'macro_body':[f'{i}: {lines[i-1]}' for i in range(222,370)]}
    m = lane/'measurement.json'
    if m.is_file():
        measurement=json.loads(m.read_bytes())
        elf=(Path(measurement['tree'])/'vmlinux').resolve(strict=True)
        if not elf.is_relative_to(lane) or sha(elf.read_bytes()) != measurement['elf']:
            raise ValueError('K4 vmlinux measurement mismatch')
        symbols=subprocess.check_output(['readelf','-sW',elf],text=True)
        result['K4_ELF']={'sha256':measurement['elf'],
                          'symbols':[l for l in symbols.splitlines() if SYMBOL in l],
                          'notes':subprocess.check_output(['readelf','-nW',elf],text=True)}
    for label in ('K4','K5'):
        m=run/label/'measurement.json'
        ref=run/'identity.json'
        if m.is_file() and ref.is_file():
            row=json.loads(m.read_bytes()); receipt=json.loads(ref.read_bytes())
            if not receipt.get('pass') or receipt['inputs']['prebuild']!=sha((run/'prebuild.json').read_bytes()):
                raise ValueError('fresh control receipt missing or inconsistent')
            result[label+'_delta_vs_receipt']={k:row[k]-receipt['reference'][k] for k in ('text','helpers','Image','zImage','uImage')}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for k in PINS:
        ap.add_argument('--'+k,type=Path)
    args=ap.parse_args()
    whole={}
    for kind in PINS:
        run,msg=checked(getattr(args,kind),kind)
        print('RUN',kind,msg)
        result=whole[kind]={'run':msg}
        if run is None:
            continue
        if kind=='kernel':
            kernel(run,result)
        if kind=='fixture':
            for name in ('phase2.tsv','fixture.summary','partial-phase2.tsv.summary'):
                read_result(run,name,result)
            if (run/'phase2.tsv').is_file():
                with (run/'phase2.tsv').open() as f:
                    rows=list(csv.DictReader(f,delimiter='\t'))
                print('FIXTURE_ROWS',len(rows),'routes',len({r['route'] for r in rows}))
        if kind=='pkg':
            read_result(run,'000-N5-org.tizen.webserver/p4-source-proof.json',result)
            log=run/'pkg.log'
            if log.is_file():
                with log.open(errors='replace') as f:
                    result['canary_lines']=[l.strip() for l in f if l.startswith(('PKG_SOURCE_EQUIV','PKG_STOP','PKG_CANARY','SHELVES_VERIFIED','PM_WRAPPER_TRANSPARENCY'))][:16]
    # This small read also retrieves the libir results if the terminal scrollback was lost.
    libir=Path(__file__).with_name('libir.py')
    if not libir.is_file() or sha(libir.read_bytes()) != '0554dd2d06aeec550043a7fc7c9c44856b27501dce8070186d6ff65c2a5fd1ed':
        whole['libir']={'status':'pinned reader unavailable'}
    else:
        proc=subprocess.run([sys.executable,'-B',str(libir)],capture_output=True,text=True)
        whole['libir']={'rc':proc.returncode,'stdout':proc.stdout,'stderr':proc.stderr}
    out=Path(tempfile.mkdtemp(prefix='pm0013aq-read.',dir=TEMP))
    data=json.dumps(whole,sort_keys=True).encode()
    packet=base64.b64encode(zlib.compress(data,9)).decode()
    (out/'evidence.json').write_bytes(data)
    lines=[f'PART {i//12000+1} {packet[i:i+12000]}' for i in range(0,len(packet),12000)]
    (out/'packet.txt').write_text('\n'.join(lines)+'\n')
    print('EVIDENCE',out,sha(data),'parts',len(lines))
    if len(lines)<=35:
        print('\n'.join(lines))
    else:
        print('READ_PART sed -n \'1p\'',out/'packet.txt')


if __name__=='__main__':
    main()
