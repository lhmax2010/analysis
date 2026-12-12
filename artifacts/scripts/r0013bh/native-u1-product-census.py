"""Compare the retained Official and permanent G Product RPMs by ARM ISA."""

from collections import Counter, defaultdict, deque
import json
import os
from pathlib import Path
import re
import runpy
import struct
import xml.etree.ElementTree as ET
import zlib

lib = runpy.run_path(str(Path(__file__).with_name('native-arm-evidence.py')))
W = lib['WORKSPACE']
MIRROR = W/'qb-evidence/38075781-20261211.1/product-armv7l-packages'
G = ('http://repos.vd.sec.samsung.net/products/tv/development/DO_NOT_DELETE/'
     'TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261113.1/repos/product/armv7l/packages/')
SOURCE = W.parent/'src/TIZEN/MAIN/TIZENPROD_Prj/INT'
BASELINE = W/'temp/pm-u1-isa.eil9p5'
BASELINE_SHA = '189504baf0ce76e4e922cfcb6696535bf309f2b1466927231d55ef4a3d622d38'
LIST_SHA = '5906c23cfb978114cb7bd0e2ba34127911709570e7964920399373ec4314c8b3'
SKIP = re.compile(r'-(?:debuginfo|debugsource|devel)(?:-|$)')
FLAGS = re.compile(r'(?i)(?<![\w-])-(?:marm|mthumb|Wa,-mimplicit-it=thumb)\b|'
                   r'%\{[^}]*optflags[^}]*\}|\b(?:RPM_OPT_FLAGS|[C][X]{0,2}FLAGS|'
                   r'CMAKE_(?:TOOLCHAIN_FILE|(?:C|CXX|ASM)_FLAGS(?:_\w+)?|(?:C|CXX)_COMPILER)|'
                   r'add_compile_options|target_compile_options)\b')
DIAGNOSTIC = re.compile(
    r'(?i)\b(?:nothing provides|no provider|failed build dependencies|'
    r'have choice for|unresolvable|no space left|permission denied|'
    r'no such file or directory|command not found|cannot execute|'
    r'failed to (?:download|resolve|create|expand)|fatal error|syntax error|\berror:)\b|'
    r'(?:^|:\s)error:\s|\b(?:rpmbuild|gbs|sudo):\s.*(?:failed|error|required)')
ERRORS = (OSError,ValueError,KeyError,TypeError,AttributeError,struct.error,ET.ParseError,zlib.error)


def write_row(out, row):
    out.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n')


def add_identity(actual, expected):
    for field in ('name','arch','epoch','version','release','srpm'):
        if field=='srpm' and not expected.get(field):
            continue
        lib['need'](actual.get(field)==expected[field],'RPM header differs at '+field)


def scanning(path, expected, out, pin=None):
    with path.open('rb') as stream:
        row = lib['rpm_identity'](stream)
        if expected:
            add_identity(row,expected)
        row.update(origin=str(path) if not expected else expected['url'],
                   rpm_sha256=expected['sha256'] if expected else lib['file_sha'](path))
        if pin and row['rpm_sha256']!=pin:
            return row | dict(status='HOLD',hold='mirror RPM SHA-256 differs from retained list')
        if row['arch'] not in ('armv7l','noarch'):
            return row | {'status':'unsupported RPM arch'}
        if SKIP.search(row['name']):
            return row | {'status':'excluded debug/devel RPM'}
        total = Counter()
        count = 0
        flags = []
        for name,raw in lib['rpm_members'](stream,lambda _:True):
            try:
                elf = lib['ELF'](raw)
                metrics = lib['isa'](elf)
                if metrics is None:
                    continue
                write_row(out,dict(package=row['name'],rpm_sha256=row['rpm_sha256'],
                                   elf=name,**metrics))
                total.update(metrics)
                count += 1
            except ERRORS as e:
                write_row(out,dict(package=row['name'],rpm_sha256=row['rpm_sha256'],elf=name,hold=str(e)))
                flags.append(name)
        return row | dict(status='partial ELF coverage' if flags else 'scanned',
                          errors=flags,linked_arm_elf=count,metrics=dict(total))


def usable_file(path, root):
    return path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(root.resolve())


def mirror_inventory():
    lib['need'](MIRROR.is_dir() and not MIRROR.is_symlink(),'retained LLVM mirror missing')
    rpms = sorted(p for p in MIRROR.rglob('*.rpm') if usable_file(p,MIRROR))
    found = None
    # The published receipt specifies the digest but not the list filename.
    directories = (MIRROR,MIRROR.parent,MIRROR/'repodata')
    for dirpath in directories:
        if not dirpath.is_dir():
            continue
        for p in sorted(dirpath.iterdir()):
            if (p.suffix!='.rpm' and usable_file(p,MIRROR.parent)
                and p.stat().st_size <= 16*lib['MIB'] and lib['file_sha'](p)==LIST_SHA):
                found = p
                break
        if found:
            break
    pins = {}
    if found:
        for line in found.read_text(errors='replace').splitlines():
            # Accept standard sha256sum and name|...|hash ledgers without assuming columns.
            fields = re.split(r'[\s|,\t]+',line.strip())
            names = {Path(f.strip('*"')).name for f in fields if f.strip('*"').endswith('.rpm')}
            hashes = {f.lower() for f in fields if re.fullmatch(r'[0-9a-fA-F]{64}',f)}
            if len(names)==len(hashes)==1:
                name,digest = next(iter(names)),next(iter(hashes))
                lib['need'](name not in pins or pins[name]==digest,'conflicting RPM list hashes')
                pins[name]=digest
    identity = dict(path=str(MIRROR),expected_rpm_count=5880,observed_rpm_count=len(rpms),
                    reported_list_sha256=LIST_SHA,list_digest_matched=bool(found),
                    list_file=str(found) if found else None,individual_rpm_pins=len(pins))
    return rpms,pins,identity


def stream_lane(lane, work, products):
    completed = []
    with (work/(lane+'-elf.jsonl')).open('x') as elfs, (work/(lane+'-rpm.jsonl')).open('x') as packages:
        for item in products:
            try:
                if lane=='LLVM':
                    path,pin = item
                    row = scanning(path,None,elfs,pin)
                else:
                    if SKIP.search(item['name']):
                        row = dict(item,status='excluded debug/devel RPM')
                    else:
                        with lib['downloaded'](item,work) as path:
                            row = scanning(path,item,elfs)
            except ERRORS as e:
                row = dict(status='HOLD',hold=str(e)[:280],input=str(item)[:550])
            write_row(packages,row)
            completed.append(row)
    return completed


def mode(row):
    m = row['metrics']
    a,t,u = (m.get(k,0) for k in ('arm_bytes','thumb_bytes','unknown_bytes'))
    # Count a dominant mode only if unknown executable bytes cannot reverse it.
    return 'arm' if a > t+u else 'thumb' if t > a+u else 'mixed_or_unresolved'


def aggregate(rows):
    states = Counter(r['status'] for r in rows)
    total = Counter()
    named = defaultdict(list)
    for row in rows:
        if row['status'] in ('scanned','partial ELF coverage'):
            total.update(row['metrics'])
            total['linked_arm_elf'] += row['linked_arm_elf']
            if row['linked_arm_elf']:
                named[row['name']].append(row)
    return dict(status_counts=dict(states),totals=dict(total)),named


def compare(named, work):
    flips, both_arm = [],[]
    status = Counter()
    with (work/'matched-product.jsonl').open('x') as out:
        for name in sorted(named['GCC'].keys() | named['LLVM'].keys()):
            g,l = (named[lane].get(name,[]) for lane in ('GCC','LLVM'))
            row = dict(package=name,GCC=g,LLVM=l)
            if len(g)==len(l)==1:
                a,b = g[0],l[0]
                row['modes'] = [mode(a),mode(b)]
                if 'partial ELF coverage' in (a['status'],b['status']):
                    bucket = 'partial'
                else:
                    bucket = '/'.join(row['modes'])
                    summary = dict(package=name,srpm=b['srpm'],
                                   GCC=a['metrics'],LLVM=b['metrics'])
                    if bucket=='thumb/arm':
                        flips.append(summary)
                    elif bucket=='arm/arm':
                        both_arm.append(summary)
            else:
                bucket = 'unpaired' if not g or not l else 'ambiguous package name'
            row['status']=bucket
            status[bucket]+=1
            write_row(out,row)
    order = lambda r:(-r['LLVM']['arm_bytes'],r['package'])
    return sorted(flips,key=order),sorted(both_arm,key=order),dict(status)


def source_name(srpm):
    if not srpm:
        return ''
    parts = srpm.removesuffix('.src.rpm').rsplit('-',2)
    return parts[0] if len(parts)==3 else ''


def searchable_lines(path):
    if path.stat().st_size > 2*lib['MIB']:
        return
    joined = ''
    start = 1
    with path.open(errors='replace') as stream:
        for lineno,line in enumerate(stream,1):
            line=line.rstrip()
            if not joined:
                start=lineno
            if line.endswith('\\'):
                joined += line[:-1]+' '
                continue
            line = (joined+line).strip()
            joined=''
            if line and not line.startswith('#') and FLAGS.search(line):
                text=line[:400]
                classes=[]
                for tag, pattern in (
                    ('explicit ARM',r'(?<![\w-])-marm\b'),('explicit Thumb',r'(?<![\w-])-mthumb\b'),
                    ('standard optflags reference',r'(?i)optflags|RPM_OPT_FLAGS'),
                    ('CMake toolchain',r'CMAKE_TOOLCHAIN_FILE'),
                    ('flag assignment',r'(?i)\b(?:CFLAGS|CXXFLAGS|CMAKE_[\w_]*FLAGS)[^=]{0,8}=')):
                    if re.search(pattern,line):
                        classes.append(tag)
                yield dict(path=str(path.relative_to(SOURCE)),line=start,text=text,indications=classes)


def inspect_sources(top):
    names = {n for r in top for n in (r['package'],source_name(r['srpm'])) if n}
    specs = defaultdict(set)
    if not SOURCE.is_dir():
        return {r['package']:dict(hold='local P4 source tree unavailable') for r in top}
    skip = {'.git','.repo','.svn','node_modules','BUILD','BUILD-ROOTS','build'}
    for directory,dirs,files in os.walk(SOURCE,followlinks=False):
        base = Path(directory)
        dirs[:] = sorted(d for d in dirs if d not in skip and not d.startswith('.') and not (base/d).is_symlink())
        for file in sorted(files):
            if not file.endswith('.spec'):
                continue
            p = base/file
            if not usable_file(p,SOURCE) or p.stat().st_size>2*lib['MIB']:
                continue
            labels = {p.stem}
            with p.open(errors='replace') as stream:
                for _,line in zip(range(100),stream):
                    match = re.match(r'^Name:\s*([\w.+-]+)',line,re.I)
                    if match:
                        labels.add(match[1])
                        break
            for name in labels & names:
                specs[name].add(p)
    by_package = {}
    for r in top:
        name = r['package']
        src = source_name(r['srpm'])
        paths = sorted(specs.get(src,set()) or specs.get(name,set()))
        evidence = []
        candidates = [str(p.relative_to(SOURCE)) for p in paths]
        entry = dict(srpm=r['srpm'],spec_candidates=candidates,
                     source_binding='local P4 tree, exact shipped revision unverified')
        by_package[name] = entry
        if len(paths)!=1:
            entry['hold']='missing or ambiguous local spec'
            continue
        spec = paths[0]
        root=spec.parent.parent if spec.parent.name=='packaging' else spec.parent
        target = [spec]
        cap=700
        for directory,dirs,files in os.walk(root,followlinks=False):
            base = Path(directory)
            dirs[:] = sorted(d for d in dirs if d not in skip and not d.startswith('.') and not (base/d).is_symlink())
            for file in sorted(files):
                if (file in ('CMakeLists.txt','Makefile','GNUmakefile','Makefile.am','Makefile.in','meson.build')
                    or file.endswith(('.cmake','.mk','.spec')) or 'toolchain' in file.lower()):
                    p=base/file
                    if p!=spec and usable_file(p,root):
                        target.append(p)
                        if len(target)>=cap:
                            break
            if len(target)>=cap:
                entry['scan_capped']=True
                break
        for p in target:
            try:
                evidence.extend(searchable_lines(p))
            except OSError as e:
                entry.setdefault('unreadable',[]).append(str(e)[:200])
        entry['files_examined']=len(target)
        entry['evidence']=evidence
        entry['indications']=sorted({tag for item in evidence for tag in item['indications']})
        entry['interpretation']=('Review actual argv to distinguish inherited, replaced or unused optflags.'
                                 if evidence else 'No flag-setting lines found in the inspected local files.')
    return by_package


def prior_driver_failure():
    outcome = {}
    p = BASELINE/'u1-isa-followup.json'
    try:
        lib['need'](usable_file(p,BASELINE) and lib['file_sha'](p)==BASELINE_SHA,
                    'retained baseline report missing or SHA-256 differs')
        report = json.loads(p.read_bytes())
        lib['need'](report.get('phase')=='baseline','unexpected prior phase')
        for lane in ('LLVM','GCC'):
            folder=BASELINE/lane/'driver'
            driver=report['lanes'].get(lane,{}).get('driver',{})
            logs = [(folder/'gbs.log',None)]
            for log in driver.get('logs',[]):
                logs.append((folder/log['log'],log.get('sha256')))
            root=folder/'gbs-root/local/repos'
            if root.is_dir():
                logs.extend((f,None) for f in sorted(root.rglob('log.txt'))[:16])
            rows=[]
            for path,pin in dict(logs).items():
                if not usable_file(path,folder) or path.stat().st_size>128*lib['MIB']:
                    continue
                digest = lib['file_sha'](path)
                if pin and pin!=digest:
                    rows.append(dict(log=str(path.relative_to(folder)),hold='log digest mismatch'))
                    continue
                tail=deque(maxlen=5)
                hits=[]
                with path.open(errors='replace') as log:
                    for idx,line in enumerate(log,1):
                        item=[idx,line.rstrip()[:500]]
                        if DIAGNOSTIC.search(line) and len(hits)<7:
                            hits.append(dict(match=item,preceding=list(tail)))
                        tail.append(item)
                rows.append(dict(log=str(path.relative_to(folder)),sha256=digest,
                                 packet_digest_matched=digest==pin,diagnostics=hits,tail=list(tail)))
            outcome[lane]=dict(exit=driver.get('exit'),hold=driver.get('hold'),logs=rows)
    except ERRORS as e:
        outcome['hold']=str(e)[:320]
    return outcome


def main():
    work = lib['work_directory']()
    diagnostic = prior_driver_failure()
    (work/'retained-driver-diagnostics.json').write_text(json.dumps(diagnostic,indent=2)+'\n')
    compact = {}
    for lane,entry in diagnostic.items():
        if isinstance(entry,dict):
            logs=entry.get('logs',[])
            ranked=sorted(logs,key=lambda row:(not bool(row.get('diagnostics')), not row.get('packet_digest_matched')))
            compact[lane]=dict(entry,logs=[dict(log,diagnostics=log.get('diagnostics',[])[:3])
                                           for log in ranked[:3]],available_logs=len(logs))
        else:
            compact[lane]=entry
    report = dict(scope='Product RPMs only',lanes={},prior_driver_failure=compact)
    for lane in ('LLVM','GCC'):
        try:
            if lane=='LLVM':
                rpms,pins,identity=mirror_inventory()
                if len(rpms)!=identity['expected_rpm_count']:
                    identity['coverage_hold']='retained RPM count differs from operator receipt'
                products=[(p,pins.get(p.name)) for p in rpms]
            else:
                products,identity=lib['repository'](G)
            report['lanes'][lane]=dict(identity=identity,**aggregate(stream_lane(lane,work,products))[0])
        except ERRORS as e:
            report['lanes'][lane]=dict(hold=str(e)[:550])
    named={}
    for lane in ('LLVM','GCC'):
        p=work/(lane+'-rpm.jsonl')
        rows=[json.loads(l) for l in p.open()] if p.is_file() else []
        named[lane]=aggregate(rows)[1]
    flips,both,status=compare(named,work)
    try:
        reports=inspect_sources(flips[:20])
    except OSError as e:
        reports={'source_scan':dict(hold=str(e)[:300])}
    (work/'source-flags.json').write_text(json.dumps(reports,indent=2,ensure_ascii=False)+'\n')
    for file,rows in (('flipped.jsonl',flips),('both-arm.jsonl',both)):
        with (work/file).open('x') as f:
            for row in rows:
                write_row(f,row)
    report.update(match_counts=status,flip_count=len(flips),both_arm_count=len(both),
                  top_flips=flips[:40],top_both_arm=both[:30],
                  top20_sources={n:dict(r,evidence=r.get('evidence',[])[:9],
                                          evidence_count=len(r.get('evidence',[])))
                                 for n,r in reports.items()})
    lib['packet']('U1_PRODUCT_ISA',report,work)


if __name__=='__main__':
    main()
