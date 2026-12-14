"""Measure the five largest installed ARM flips in isolated local GBS pairs."""

import argparse
import configparser
import difflib
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import stat
import struct
import subprocess
import sys
import time
import zipfile

HERE = Path(__file__).resolve().parent
lib = runpy.run_path(str(HERE/'native-arm-evidence.py'))
product = runpy.run_path(str(HERE/'native-u1-product-census.py'))
TOP = lib['WORKSPACE'].parent
SRC = product['SOURCE']
BASE = ('http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/'
        'standard/tizen-10.0-base-dev-llvm-standard_20261113.1/')
PUB = ('http://repos.vd.sec.samsung.net/priv/168.219.236.46:81/PRV/builds/b709/19608709/'
       'artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261211.1/')
CONF = TOP/'config/TIZEN_KantSU2E_Clang_14452507.conf'
CONF_SHA = '98690f234ec8b79c728ae624f3ea91b12e6db5d918c70cfacb277d798dc95e03'
TEMPLATE = TOP/'config/gbs_vd_llvm_11.16_qb37777148.conf'
need = lib['need']
SPEC = 'packaging/'
# Each replacement extends an existing flag route. None imports the full optflags.
# Match byte-exact anchors from the retained source scan before editing a private copy.
CASES = {
    'qte-bm': ('PLATFORM/PLATFORM_PORTING/BM/BM_GUI/bm_graphic_base/qte-bm', (
        (SPEC+'qte-bm.spec',
         'export CFLAGS="-O2 -Wall -fno-common -fsigned-char -fno-strict-aliasing -fPIE -pie -Wl,-z,relro,-z,now -fstack-protector-strong -D_FORTIFY_SOURCE=2 -U__ARM_NEON__"',
         'export CFLAGS="'),
        (SPEC+'qte-bm.spec',
         'export CXXFLAGS="-O2 -Wall -fno-common -fsigned-char -fno-strict-aliasing -fPIE -pie -Wl,-z,relro,-z,now -fstack-protector-strong -D_FORTIFY_SOURCE=2 -Wno-enum-constexpr-conversion -U__ARM_NEON__"',
         'export CXXFLAGS="'),
    )),
    'org.tizen.tv-viewer': ('PLATFORM/BROADCAST/Core-app/tv-control/tv-viewer-app', (
        (SPEC+'org.tizen.tv-viewer.spec', 'export CFLAGS=" -DEFL_BETA_API_SUPPORT"', 'export CFLAGS="'),
    )),
    'com.samsung.tv.broadcastingmenu': ('PLATFORM/BROADCAST/Broadcast-app/broadcastingmenu', (
        ('CMakeLists.txt', 'SET(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} ${EXTRA_CFLGAS} -fPIC")',
         'SET(CMAKE_C_FLAGS "'),
    )),
    'org.tizen.pvr-service': ('PLATFORM/BROADCAST/Broadcast-mw/pvr-service', (
        ('CMakeLists.txt', 'SET(CMAKE_CXX_FLAGS "-std=c++0x")', 'SET(CMAKE_CXX_FLAGS "'),
        ('CMakeLists.txt', 'SET(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} ${EXTRA_CFLGAS}")',
         'SET(CMAKE_C_FLAGS "'),
    )),
    'libpisa-ipc': ('PLATFORM/SERVICE/PISA/pisa-ipc', (
        (SPEC+'libpisa-ipc.spec',
         'export CFLAGS="-Wall -Werror -fPIE -Wl,-z,relro -fstack-protector-strong -DTIZEN -D_FORTIFY_SOURCE=2 -O2" LDFLAGS="-pie"',
         'export CFLAGS="'),
        (SPEC+'libpisa-ipc.spec',
         'export CXXFLAGS="-Wall -Werror -fPIE -Wl,-z,relro -fstack-protector-strong -DTIZEN -D_FORTIFY_SOURCE=2 -O2" LDFLAGS="-pie"',
         'export CXXFLAGS="'),
    )),
}
ERRORS = (OSError, ValueError, RuntimeError, KeyError, EOFError, struct.error,
          subprocess.SubprocessError, zipfile.BadZipFile)
EXCLUDE = re.compile(r'-(?:debuginfo|debugsource)(?:-|$)')
OUTLINE = re.compile(r'(?<![\w-])-moutline\b|(?<![\w-])--?enable-machine-outliner\b')
PROGRESS = re.compile(r"^\s*\[\d+/\d+\]\s*")
DRIVER = re.compile(r'(?:^|[ /])(?:[\w.-]+-)?(?:clang(?:\+\+)?|gcc|g\+\+|cc|c\+\+)(?:-[0-9]+)?(?=[ \t"]|$)')
ISA_FLAG = re.compile(r'(?<![\w-])-m(?:thumb|arm)\b')
MAX_ELF = 256<<20


def write_json(path, row):
    path.write_text(json.dumps(row, indent=2, sort_keys=True)+'\n')


def command(args, cwd):
    return subprocess.check_output(args, cwd=cwd, text=True, timeout=120).strip()


def stage(source, dest):
    need(source.is_dir() and source.resolve().is_relative_to(SRC.resolve()),
         'missing source folder or path outside the P4 tree')
    shutil.copytree(source, dest, symlinks=True, ignore=shutil.ignore_patterns(
        '.git', '.hg', '.svn', '.p4config', '.gbs.conf', 'node_modules'))
    for prefix, dirs, files in os.walk(dest, followlinks=False):
        folder = Path(prefix)
        folder.chmod(folder.stat().st_mode | stat.S_IRWXU)
        for name in dirs+files:
            p = folder/name
            if p.is_symlink():
                need(p.resolve().is_relative_to(dest), 'external source link: '+str(p.relative_to(dest)))
            elif p.is_file():
                p.chmod(p.stat().st_mode | stat.S_IRUSR | stat.S_IWUSR)


def edit(project, edits):
    changed = {}
    for rel, original, front in edits:
        path = project/rel
        need(path.is_file() and path.resolve() == path, 'missing or symlinked flag file: '+rel)
        if rel not in changed:
            before = path.read_bytes()
        else:
            before = changed[rel][1]
        lines = before.splitlines(keepends=True)
        positions = [i for i,line in enumerate(lines) if line.strip() == original.encode()]
        need(len(positions) == 1, 'expected one exact flag anchor in '+rel+': '+original)
        pos = positions[0]
        need(original.startswith(front) and not ISA_FLAG.search(original), 'unexpected ISA in flag anchor')
        replacement = ('-mthumb ' if not original[len(front):].startswith(' ') else '-mthumb')
        lines[pos] = lines[pos].replace(front.encode(), (front+replacement).encode(), 1)
        changed[rel] = (changed.get(rel, (before,))[0], b''.join(lines))
    parts = []
    for rel, (before, after) in changed.items():
        (project/rel).write_bytes(after)
        parts.extend(difflib.unified_diff(before.decode().splitlines(True),after.decode().splitlines(True),
                                          'a/'+rel,'b/'+rel))
    return ''.join(parts)


def git_fixture(project):
    git = ['git','-c','core.hooksPath=/dev/null']
    command(git+['init','-q'],project)
    return git


def commit_tree(git, project, label):
    command(git+['add','-f','-A','--','.'],project)
    command(git+['-c','user.name=PM U1 fixture','-c','user.email=fixture@invalid',
                 '-c','commit.gpgsign=false','commit','-qm',label],project)
    return command(git+['rev-parse','HEAD^{tree}'],project)


def stage_config(folder, mirror):
    cfg = configparser.ConfigParser(interpolation=None)
    cfg.read_string(TEMPLATE.read_text())
    profile = cfg['general']['profile']
    repos = [name.strip() for name in cfg[profile]['repos'].split(',')]
    need(len(repos) == 2 and cfg[repos[1]]['url'].rstrip('/')+'/' == BASE,
         'expected Product followed by the published 20261113.1 LLVM Base')
    # GBS supports an absolute local RPM directory. The retained Product mirror
    # survives private publication expiry. Each of its RPMs is verified below.
    cfg[repos[0]]['url'] = str(mirror)+'/'
    for option in ('user','passwd','password'):
        cfg.remove_option(repos[0],option)
    root = folder/'gbs-root'
    cfg['general']['buildroot'] = str(root)
    for section in cfg.sections():
        for option, dest in (('buildroot',root),('tmpdir',folder/'tmp')):
            if option in cfg[section]:
                cfg[section][option] = str(dest)
    target = folder/'gbs.conf'
    with target.open('x') as stream:
        cfg.write(stream)
    return target, root


def verify_mirror():
    paths,pins,identity = product['mirror_inventory']()
    need(len(paths) == len(pins) == 5880 and identity['list_digest_matched']
         and {p.name for p in paths} == set(pins), 'Product RPM roster differs from the pinned mirror')
    references = {name: [] for name in CASES}
    for path in paths:
        need(lib['file_sha'](path) == pins[path.name], 'Product RPM digest mismatch: '+path.name)
        with path.open('rb') as stream:
            rpm = lib['rpm_identity'](stream)
        name = product['source_name'](rpm['srpm'])
        if name in references and rpm['arch'] in ('armv7l','noarch') and not EXCLUDE.search(rpm['name']):
            references[name].append((path,rpm,pins[path.name]))
    return references, identity


def elf_row(name, raw):
    elf = lib['ELF'](raw)
    if elf.bits != 1 or elf.machine != 40 or elf.kind not in (2,3):
        return None
    flags = lib['isa'](elf)
    if flags is None:
        mode = 'no executable section'
        flags = dict(arm_bytes=0,thumb_bytes=0,unknown_bytes=0)
    else:
        arm,thumb,unknown = (flags[x] for x in ('arm_bytes','thumb_bytes','unknown_bytes'))
        mode = ('ARM-dominant' if arm > thumb+unknown else 'Thumb-dominant' if thumb > arm+unknown
                else 'mixed' if arm and thumb and not unknown else 'unresolved')
    return dict(path=name, file_bytes=len(raw), text_bytes=elf.names.get('.text',(0,)*6)[5],
                mode=mode, build_id=elf.build_id(), sha256=lib['sha'](raw), **{
                    key:flags[key] for key in ('arm_bytes','thumb_bytes','unknown_bytes')})


def rpm_rows(path, work):
    # Stream the RPM and each app archive. Buffer only one bounded ELF at a time.
    rows = {}
    read = lib['read_exact']
    skip = lib['skip']
    with path.open('rb') as stream:
        rpm = lib['rpm_identity'](stream)
        if rpm['arch'] not in ('armv7l','noarch') or EXCLUDE.search(rpm['name']):
            return rpm,[]
        def collect(name, raw):
            row = elf_row(name,raw)
            if row:
                need(name not in rows, 'duplicate ELF member: '+name)
                rows[name] = row
        with lib['decompressed'](stream) as data:
            remaining = 16<<30
            while True:
                head = read(data,110)
                need(head[:6] in (b'070701',b'070702'),'invalid CPIO header')
                mode,size,nsize = (int(head[i:i+8],16) for i in (14,54,94))
                need(0 < nsize <= 8192 and size+110+nsize <= remaining, 'oversized CPIO record')
                remaining -= size+110+nsize
                rawname = read(data,nsize)
                need(rawname.endswith(b'\0'),'invalid CPIO name')
                name = rawname[:-1].decode(errors='replace').removeprefix('./').lstrip('/')
                skip(data, (-(110+nsize))%4)
                if name == 'TRAILER!!!':
                    break
                if not stat.S_ISREG(mode) or size < 4:
                    skip(data,size+(-size)%4)
                    continue
                magic = read(data,4)
                if magic == b'\x7fELF':
                    need(size <= MAX_ELF,'oversized ELF: '+name)
                    collect(name, magic+read(data,size-4))
                elif name.endswith(('.tpk','.wgt','.zip')) and magic[:2] == b'PK':
                    copy = work/'embedded-package.zip'
                    try:
                        with copy.open('xb') as f:
                            f.write(magic)
                            left = size-4
                            while left:
                                piece = read(data,min(left,1<<20))
                                f.write(piece)
                                left -= len(piece)
                        with zipfile.ZipFile(copy) as archive:
                            for member in archive.infolist():
                                if member.is_dir() or member.file_size < 4:
                                    continue
                                with archive.open(member) as sub:
                                    start = read(sub,4)
                                    if start == b'\x7fELF':
                                        need(member.file_size <= MAX_ELF,'oversized app ELF: '+member.filename)
                                        collect(name+'!'+member.filename,start+read(sub,member.file_size-4))
                    finally:
                        copy.unlink(missing_ok=True)
                else:
                    skip(data,size-4)
                skip(data,(-size)%4)
    return rpm, list(rows.values())


def lane_elfs(paths, source, work):
    rows = {}
    rpms = []
    for path in sorted(paths):
        if path.name.endswith('.src.rpm') or not path.is_file() or path.is_symlink():
            continue
        with path.open('rb') as stream:
            rpm = lib['rpm_identity'](stream)
        if product['source_name'](rpm['srpm']) != source or EXCLUDE.search(rpm['name']):
            continue
        rpm, members = rpm_rows(path,work)
        rpms.append(dict(**rpm,file=path.name,sha256=lib['file_sha'](path)))
        for row in members:
            key = rpm['name']+' / '+row['path']
            need(key not in rows,'duplicate output ELF key: '+key)
            rows[key] = row
    return rows, rpms


def logs_for(root, log):
    files = sorted(set((root/'local/repos').rglob('log.txt')))
    for entry in (root/'local/BUILD-ROOTS').glob('scratch.armv7l.*'):
        files.extend(entry.glob('.build.log'))
        files.extend(entry.glob('home/abuild/rpmbuild/BUILD/**/compile_commands.json'))
        files.extend(entry.glob('home/abuild/rpmbuild/BUILD/**/CMakeFiles/*/flags.make'))
    return [log,*[p for p in files if p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(root)]]


def build_trace(root, log, folder):
    result = dict(compile_lines=0,thumb_compile_lines=0,arm_compile_lines=0,
                  thumb_flag_files=0,outline_hits=[],compile_examples=[],log_sha256={})
    signatures = {}
    with (folder/'compile-evidence.jsonl').open('x') as evidence:
        for path in logs_for(root,log):
            result['log_sha256'][str(path.relative_to(folder))] = lib['file_sha'](path)
            with path.open(errors='replace') as stream:
                for line in stream:
                    if OUTLINE.search(line) and len(result['outline_hits']) < 12:
                        result['outline_hits'].append(line.strip()[:480])
                    if path.name == 'flags.make' and ISA_FLAG.findall(line)[-1:] == ['-mthumb']:
                        result['thumb_flag_files'] += 1
                    if not is_compile_line(line):
                        continue
                    options = ISA_FLAG.findall(line)
                    result['compile_lines'] += 1
                    normalized = PROGRESS.sub('',line.strip()).replace(str(folder),'$LANE')
                    normalized = re.sub(r'(?<!\S)-mthumb(?=\s|$)\s*','',normalized)
                    digest = lib['sha'](normalized.encode())
                    signatures.setdefault(digest,set()).add(options[-1] if options else 'default')
                    if options[-1:] == ['-mthumb']:
                        result['thumb_compile_lines'] += 1
                    if options[-1:] == ['-marm']:
                        result['arm_compile_lines'] += 1
                    evidence.write(json.dumps(dict(file=str(path.relative_to(folder)),command=line.strip()))+'\n')
                    if len(result['compile_examples']) < 6:
                        result['compile_examples'].append(line.strip()[:600])
    write_json(folder/'compile-signatures.json',{k:sorted(v) for k,v in signatures.items()})
    return result


def compare_commands(a,b):
    control = json.loads((a/'compile-signatures.json').read_text())
    thumb = json.loads((b/'compile-signatures.json').read_text())
    shared = control.keys() & thumb.keys()
    return dict(control_signatures=len(control),thumb_signatures=len(thumb),shared=len(shared),
                control_only=len(control.keys()-thumb.keys()),thumb_only=len(thumb.keys()-control.keys()),
                newly_thumb=sum('-mthumb' in thumb[k] and '-mthumb' not in control[k] for k in shared))


def is_compile_line(line):
    return ' -c ' in line and bool(DRIVER.search(line)) and 'conftest.' not in line


def build(folder, project, source, spec, buildconf, mirror, expires, cap):
    need(shutil.disk_usage(folder).free >= 50<<30,'need 50 GiB free before each fresh build')
    cfg, root = stage_config(folder,mirror)
    env = dict(os.environ, VERBOSE='1', V='1', TMPDIR=str(folder/'tmp'))
    (folder/'tmp').mkdir()
    cpu = min(os.sched_getaffinity(0))
    args = ['nice','-n','15','taskset','-c',str(cpu),'gbs','-c',str(cfg),'build','-A','armv7l',
            '-B',str(root),'-D',str(buildconf),'--threads','1','--spec',spec]
    remaining = min(cap,int(expires-time.monotonic()))
    need(remaining > 0,'global GBS budget exhausted')
    log = folder/'gbs.log'
    print(f'GBS START {source} {folder.name}; log {log}',flush=True)
    with log.open('xb') as out:
        code = subprocess.run(args,cwd=project,env=env,stdout=out,stderr=subprocess.STDOUT,
                              timeout=remaining).returncode
    trace = build_trace(root,log,folder)
    trace['argv'] = args
    trace['exit'] = code
    if code:
        with log.open(errors='replace') as stream:
            symptom = next((line.strip()[:600] for line in stream if product['DIAGNOSTIC'].search(line)),None)
        trace['first_diagnostic'] = symptom
        return {}, [], trace
    elfs,rpms = lane_elfs((root/'local/repos').rglob('*.rpm'),source,folder)
    return elfs,rpms,trace


def paired_rows(control, thumb, shipped):
    rows = []
    for key in sorted(control.keys()|thumb.keys()):
        before, after, publication = control.get(key), thumb.get(key), shipped.get(key)
        row = dict(elf=key, control=before, thumb=after, product=publication)
        if before and after:
            row.update(text_delta=after['text_bytes']-before['text_bytes'],
                       file_delta=after['file_bytes']-before['file_bytes'],
                       build_id_pair=identity(before,after))
        if before and publication:
            row['control_product_build_id'] = identity(before,publication)
        rows.append(row)
    return rows


def identity(one, two):
    if not one['build_id'] or not two['build_id']:
        return 'unrecorded'
    return 'same' if one['build_id'] == two['build_id'] else 'different'


def run_case(name, work, buildconf, mirror, inventory, expires, cap, prepare_only):
    source,edits = CASES[name]
    home = work/name
    home.mkdir()
    spec = name+'.spec'
    control,thumb = home/'control',home/'thumb'
    for folder in (control,thumb):
        folder.mkdir()
    project = control/'src'
    stage(SRC/source,project)
    need((project/SPEC/spec).is_file(), 'expected primary spec is missing')
    candidate = thumb/'src'
    stage(project,candidate)
    control_git, thumb_git = git_fixture(project),git_fixture(candidate)
    control_tree = commit_tree(control_git,project,'Private unmodified source')
    need(commit_tree(thumb_git,candidate,'Private unmodified source') == control_tree,
         'staged sources differ before treatment')
    patch = edit(candidate,edits)
    (home/'thumb.patch').write_text(patch)
    thumb_tree = commit_tree(thumb_git,candidate,'Private ISA flag route test')
    report = dict(package=name,source=str(SRC/source),patch=patch,control_tree=control_tree,
                  thumb_tree=thumb_tree,product_srpms=sorted({r['srpm'] for _,r,_ in inventory}))
    need(len(report['product_srpms']) == 1, 'ambiguous or missing Product source RPM')
    if prepare_only:
        return report | dict(status='STAGED')
    paths = [path for path,_,_ in inventory]
    shipped, rpm_refs = lane_elfs(paths,name,home)
    report['product_rpms'] = rpm_refs
    before,before_rpms,a = build(control,project,name,spec,buildconf,mirror,expires,cap)
    after,after_rpms,b = build(thumb,candidate,name,spec,buildconf,mirror,expires,cap)
    argv_comparison = compare_commands(control,thumb)
    report.update(control=dict(trace=a,rpms=before_rpms),thumb=dict(trace=b,rpms=after_rpms),
                  observed_compile_comparison=argv_comparison,rows=paired_rows(before,after,shipped))
    if a['exit'] or b['exit'] or a['outline_hits'] or b['outline_hits']:
        report['status'] = 'FAIL'
    elif not before or not after or not argv_comparison['newly_thumb'] or set(before) != set(after):
        report['status'] = 'HOLD · incomplete ELF or compile command coverage'
    elif not any(row['control']['mode'] == 'ARM-dominant' and row['thumb']['mode'] == 'Thumb-dominant'
                 for row in report['rows']):
        report['status'] = 'HOLD · packaged ISA change unconfirmed'
    elif argv_comparison['control_only'] or argv_comparison['thumb_only']:
        report['status'] = 'HOLD · extra or unmatched observed compile commands'
    else:
        report['status'] = 'MEASURED'
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work', type=Path)
    parser.add_argument('--prepare-only',action='store_true',help='verify inputs and stage the five pairs without invoking GBS')
    args = parser.parse_args()
    work = args.work.resolve(strict=True)
    need(sys.version_info[:2] == (3,12) and work.parent == lib['WORKSPACE']/'temp'
         and work.name.startswith('pm-dec14b-u1-pairs.'), 'expected Native Python 3.12 and a fresh workspace')
    report = dict(qb='38075781',publication=PUB,base=BASE,buildconf_sha256=CONF_SHA,packages=[])
    try:
        need(os.access(TEMPLATE,os.R_OK) and lib['file_sha'](CONF) == CONF_SHA,
             'published build.conf preimage or GBS profile unavailable')
        buildconf = work/'TIZEN_KantSU2E_Clang_build.conf'
        shutil.copyfile(CONF,buildconf)
        need(lib['file_sha'](buildconf) == CONF_SHA,'staged build.conf digest differs')
        refs,report['product_mirror'] = verify_mirror()
        # The in-image rank 15 was outside the earlier Product top-20 evidence packet.
        sources = product['inspect_sources']([
            dict(package='webapi-unipicture-plugin',srpm='webapi-unipicture-plugin-1.0.0-0.src.rpm')])
        write_json(work/'rank-15-build-files.json',sources)
        row = sources['webapi-unipicture-plugin']
        lines = row.get('evidence',[])
        report['rank_15_build_files'] = dict(row,evidence=lines[:15],evidence_total=len(lines))
        deadline = time.monotonic()+10*3600
        for name in CASES:
            try:
                row = run_case(name,work,buildconf,product['MIRROR'],refs[name],deadline,
                               3600,args.prepare_only)
            except subprocess.TimeoutExpired as error:
                report['packages'].append(dict(package=name,status='HOLD',reason=str(error)[:500]))
                report['hold'] = 'GBS timed out. Stop the matrix and check the last build before any retry.'
                break
            except ERRORS as error:
                row = dict(package=name,status='HOLD',reason=str(error)[:500])
            report['packages'].append(row)
            write_json(work/'pairs-progress.json',report)
    except ERRORS as error:
        report['hold'] = str(error)[:500]
    lib['packet']('U1_THUMB_PAIRS',report,work)
    allowed = {'STAGED'} if args.prepare_only else {'MEASURED'}
    return int(bool(report.get('hold') or len(report['packages'])!=len(CASES)
                    or any(row['status'] not in allowed for row in report['packages'])))


if __name__ == '__main__':
    raise SystemExit(main())
