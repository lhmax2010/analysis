"""Run the r0013i installed executable census on the three retained PERF images."""

from collections import Counter
from contextlib import contextmanager
import csv
import json
from pathlib import Path
import runpy
import shutil
import signal
import struct
import subprocess
import sys
import tarfile
import tempfile

WORK = Path(__file__).resolve().parent
WORKSPACE = Path('/home1/chengkai/vd-tree/workspace')
GCC = '37564293'
PRODUCT = 'TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_'
TARGET = 'T-KSU2EJAKUC-0101-PERF'
ARCHIVES = {
    '38075781': ('20261211.1', '997107460a61a679333ac0a627035ed948c88ec79042a5d19bf4a439f2cac03d'),
    '38075783': ('20261211.4', 'a6b455d80b76c0403208686c708859bb7aa9c5359d340b86cdcb993146f55132'),
}
SIZES = ('platform.img', 'data.img', 'systemrw.img')
PARTITIONS = ('platform', 'prd')
METRICS = ('elfs', 'exec_bytes', 'a32_est_bytes', 'unclassified')
GCC_REFERENCE = dict(zip(METRICS, (4796, 735633578, 276117548, 159)))
OLD_PIN = '30eb2a3fc30450a6eb1eefe4973bc1c46182e484'


def load(name):
    return runpy.run_path(str(WORK/(name+'.py.txt')))


def need(condition, message):
    if not condition:
        raise ValueError(message)


def retained_file(path):
    need(path.is_file() and path.resolve(strict=True)==path, 'missing/noncanonical input: '+str(path))
    return path


def stage_reader(libs):
    images, repo, scan, tree, _, _, _ = libs
    base, digest = images['PINS'][GCC]
    url = base + images['BIN'] + images['RPM']
    name = Path(images['RPM']).name
    known_copies = (
        WORKSPACE/'temp/pm0013-bce.qp4O4m'/(digest[:16]+'-'+name),
        WORKSPACE/('qb-evidence/'+GCC+'-'+PRODUCT+'20261113.1')/(digest[:16]+'-'+name),
    )
    local = next((p for p in known_copies if p.is_file() and p.resolve()==p
                  and tree['sha'](p)==digest), None)
    rpm = WORK/name
    if local:
        shutil.copyfile(local,rpm)
    else:
        rpm.write_bytes(repo['fetch'](url,32*1024**2))
    need(tree['sha'](rpm)==digest,'reviewed vendor reader RPM SHA-256 mismatch')
    ident = subprocess.check_output(
        ['rpm','-qp','--qf','%{NAME}-%{VERSION}-%{RELEASE}.%{ARCH}',rpm],
        text=True,timeout=30)
    need(ident==name.removesuffix('.rpm'),'reviewed vendor reader RPM identity mismatch')
    tools = {}
    with subprocess.Popen(['rpm2cpio',rpm],stdout=subprocess.PIPE) as proc:
        for guest,data in scan['cpio_entries'](proc.stdout):
            key = Path(guest).name
            if key not in ('fsck.erofs','dump.erofs'):
                continue
            need(key not in tools,'ambiguous vendor reader executable: '+key)
            path = WORK/key
            path.write_bytes(data)
            path.chmod(0o700)
            tools[key] = str(path)
        proc.stdout.read()
        need(proc.wait(timeout=30)==0,'unable to read verified vendor reader CPIO')
    need(set(tools)=={'fsck.erofs','dump.erofs'},'vendor reader RPM lacks fsck/dump')
    info = dict(rpm=ident,rpm_sha256=digest,origin=str(local) if local else url,
                files={k:tree['sha'](Path(v)) for k,v in tools.items()})
    return tools,info


def canonical_name(member):
    return 'data.img' if member=='do_not_use.img' else member


def staged_gcc(sha, expected):
    root = WORKSPACE/'usb'/GCC
    for directory in (root/'updateSU2E',root):
        image = directory/'platform.img'
        if image.is_file() and image.resolve()==image and sha(image)==expected:
            break
    else:
        raise ValueError('staged GCC platform.img missing or differs from r0013i SHA-256')
    data = [p for filename in ('data.img','do_not_use.img') if (p:=directory/filename).is_file()]
    need(len(data)==1,'need one staged GCC data image')
    files = [image,data[0],directory/'systemrw.img']
    sizes = {canonical_name(p.name):retained_file(p).stat().st_size for p in files}
    return image,dict(source=str(directory),image_bytes=sizes,platform_sha256=expected)


def extract_platform(archive, path, room):
    sizes = {}
    members = {}
    with tarfile.open(archive,mode='r|gz') as stream:
        for member in stream:
            name = member.name.removeprefix('./')
            key = canonical_name(name)
            if key not in SIZES:
                continue
            need(key not in sizes and member.isfile() and member.size>0,
                 'duplicate, empty or nonregular archive member: '+name)
            sizes[key] = member.size
            members[key] = name
            if key=='platform.img':
                room(path.parent,member.size)
                with stream.extractfile(member) as source, path.open('xb') as output:
                    shutil.copyfileobj(source,output,1024**2)
                need(path.stat().st_size==member.size,'short platform.img archive member')
    need(set(sizes)==set(SIZES),'archive did not contain all three named image members')
    return sizes,members


@contextmanager
def image_input(qb, tree, verify):
    if qb==GCC:
        yield staged_gcc(tree['sha'],verify['IMAGES'][qb])
        return
    release, expected = ARCHIVES[qb]
    capture = WORKSPACE/'qb-evidence'/(qb+'-'+release)
    archive = retained_file(capture/f'{PRODUCT}{release}_{TARGET}.tar.gz')
    need(tree['sha'](archive)==expected,'PERF archive SHA-256 mismatch: '+qb)
    with tempfile.TemporaryDirectory(prefix='archive-'+qb+'.',dir=WORK) as stage:
        platform = Path(stage)/'platform.img'
        sizes,members = extract_platform(archive,platform,tree['room'])
        yield platform,dict(source=str(archive),archive_sha256=expected,image_bytes=sizes,
                            members=members,platform_sha256=tree['sha'](platform))


@contextmanager
def readable_image(raw, tree):
    with raw.open('rb') as stream:
        head = stream.read(28)
    if head[:4]!=bytes.fromhex('3aff26ed'):
        yield raw
        return
    need(len(head)==28,'truncated Android sparse image header')
    block,count = struct.unpack_from('<II',head,12)
    need(block and count,'empty Android sparse image')
    tree['room'](WORK,block*count)
    with tempfile.TemporaryDirectory(prefix='expanded.',dir=WORK) as stage:
        expanded = Path(stage)/'expanded'
        tree['command']('simg2img',raw,expanded)
        need(expanded.stat().st_size==block*count,'expanded size differs from sparse header')
        yield expanded


def check_samples(qb, label, files, verify, pilot, sha):
    result = {}
    for path,digest in verify['SAMPLES'].get((qb,label),{}).items():
        item = pilot['root_file'](files,'/'+path)
        need(item.is_file() and item.resolve(strict=True).is_relative_to(files),
             'historic sample outside extracted tree: '+path)
        actual = sha(item)
        need(not digest or actual==digest,'historic sample SHA-256 mismatch: '+path)
        result[path] = actual
    return result


def scan_partition(qb, label, image, extent, tools, libs):
    images, _, scan, tree, verify, review, pilot = libs
    with tempfile.TemporaryDirectory(prefix=qb+'-'+label+'.',dir=WORK) as temp:
        directory = Path(temp)
        files = directory/'extracted'
        skipped = {}

        def command(*args):
            if any(str(arg).startswith('--extract=') for arg in args):
                args = tuple('--no-preserve-perms' if arg=='--preserve-perms' else arg for arg in args)
                out = review['rootless_extract'](args,files,tools['dump.erofs'],directory/'partition',skipped)
                review['normalize'](files)
                return out
            return tree['command'](*args)

        try:
            api = dict(tree,command=command,verified_specials=skipped)
            row = verify['check_partition'](api,tools,image,*extent,directory,{})
            row['reference_sample_sha256'] = check_samples(qb,label,files,verify,pilot,tree['sha'])
            ledger = WORK/('files-'+qb+'-'+label+'.tsv')
            with ledger.open('x') as output:
                writer = csv.writer(output,delimiter='\t',lineterminator='\n')
                writer.writerow(('qb','path','sha256','mode','basis','exec_bytes','a32_est_bytes'))
                counts = images['census'](files,qb,label,scan,writer)
            row['census'] = {k:counts.get(k,0) for k in METRICS}
            row['ledger_sha256'] = tree['sha'](ledger)
            return row
        finally:
            extraction_log = directory/'fsck-output.txt'
            if extraction_log.is_file():
                shutil.copyfile(extraction_log,WORK/('fsck-'+qb+'-'+label+'.txt'))


def emit(kind,qb,row):
    print(kind,qb,json.dumps(row,sort_keys=True,separators=(',',':')),flush=True)


def census(qb, report, tools, libs):
    _,_,_,tree,verify,_,_ = libs
    row = report['images'].setdefault(qb,dict(status='HOLD',partitions={}))
    with image_input(qb,tree,verify) as (raw,identity):
        row.update(identity)
        emit('IMAGE_BYTES',qb,row['image_bytes'])
        with readable_image(raw,tree) as image:
            layout = tree['partitions'](image)
            need(set(layout)==set(PARTITIONS),'need GPT platform and prd slices: '+qb)
            for label in PARTITIONS:
                row['partitions'][label] = scan_partition(qb,label,image,layout[label],tools,libs)
    totals = Counter()
    for result in row['partitions'].values():
        totals.update(result['census'])
    row.update(status='PASS',totals={k:totals[k] for k in METRICS})
    emit('IMAGE_CENSUS',qb,row['totals'])
    return row['totals']


def run(report, tools, libs):
    gcc = census(GCC,report,tools,libs)
    matched = gcc['exec_bytes']==GCC_REFERENCE['exec_bytes']
    gate = dict(reference=GCC_REFERENCE,observed=gcc,status='PASS' if matched else 'HOLD',
                all_reference_fields_match=gcc==GCC_REFERENCE)
    report['gcc_method_check'] = gate
    emit('GCC_METHOD_CHECK',GCC,gate)
    need(matched,'GCC executable-byte reference did not reproduce')
    for qb in ARCHIVES:
        try:
            census(qb,report,tools,libs)
        except (OSError,ValueError,subprocess.SubprocessError,tarfile.TarError,struct.error) as error:
            report['images'].setdefault(qb,dict(status='HOLD'))['reason'] = str(error)
            emit('IMAGE_HOLD',qb,dict(reason=str(error)[:700]))
    return 0 if all(row['status']=='PASS' for row in report['images'].values()) else 2


def on_signal(signum, frame):
    raise KeyboardInterrupt(f'interrupted by signal {signum}')


def main():
    need(WORK.parent==WORKSPACE/'temp' and WORK.name.startswith('pm-dec12-perf-census.'),
         'run inside the launcher-created Native workdir')
    signal.signal(signal.SIGTERM,on_signal)
    signal.signal(signal.SIGHUP,on_signal)
    libs = tuple(load(n) for n in ('images','image-repo-lib','image_mode_scan','image-tree',
                                    'verify-reader','review','pilot'))
    report = dict(method_commit=OLD_PIN,images={})
    rc = 2
    try:
        tools,report['reader'] = stage_reader(libs)
        emit('EROFS_READER',GCC,report['reader'])
        rc = run(report,tools,libs)
    except (OSError,ValueError,subprocess.SubprocessError,tarfile.TarError,struct.error,KeyboardInterrupt) as error:
        report['hold'] = str(error)
        emit('CENSUS_HOLD',GCC,dict(reason=str(error)[:700]))
    finally:
        path = WORK/'perf-image-census.json'
        path.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
        print('NATIVE_RESULT',libs[3]['sha'](path),path,flush=True)
    return rc


if __name__=='__main__':
    sys.exit(main())
