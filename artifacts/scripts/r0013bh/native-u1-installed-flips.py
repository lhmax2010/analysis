"""Bind all retained Product ISA flips to installed Official PERF executables."""

from collections import Counter, defaultdict
import csv
import json
from pathlib import Path, PurePosixPath
import re
import runpy
import struct

HERE = Path(__file__).resolve().parent
lib = runpy.run_path(str(HERE/'native-arm-evidence.py'))
product = runpy.run_path(str(HERE/'native-u1-product-census.py'))
WS = lib['WORKSPACE']
MIRROR = product['MIRROR']
U1 = WS/'temp/pm-dec12-u1.xsEMyc'
PERF = WS/'temp/pm-dec12-perf-census.XuoBKl'
U1_SHA = '2e6290493fe836f435b548a2d57e41c7ea18d1722d2cc9e3e362ba5a44e3edff'
PERF_SHA = 'a560a968abb9e7242746e80eeb276f36ced99eb152625bc9d99e78ff981bfceb'
QB = '38075781'
ERR = (OSError,ValueError,TypeError,KeyError,AttributeError,struct.error)
ISA_METRICS = ('arm_functions','thumb_functions','arm_bytes','thumb_bytes',
               'data_bytes','unknown_bytes','text_bytes','mapped_bytes','symbol_bytes')
SHA = re.compile(r'[a-f0-9]{64}')
SPEC_SET = re.compile(r'(?<![\w+])(?:export\s+)?(CFLAGS|CXXFLAGS)\s*=\s*([^;]+)')
CMAKE_SET = re.compile(
    r'(?i)\bset\s*\(\s*(CMAKE_(?:C|CXX)_FLAGS(?:_\w+)?)\s+([^)]*)|'
    r'(?:^|\s)-D(CMAKE_(?:C|CXX)_FLAGS(?:_\w+)?)(?::\w+)?=([^;]+)')
INHERIT = re.compile(r'(?i)(?:RPM_OPT_FLAGS|%\{[^}]*optflags|\$C(?:XX)?FLAGS|\$\{C(?:XX)?FLAGS\}|\$ENV\{C(?:XX)?FLAGS\})')


def need(ok,message):
    lib['need'](ok,message)


def same_file(path, folder):
    need(product['usable_file'](path,folder),'missing file or unexpected path: '+str(path))
    return path


def manifest(path,folder,expected):
    b=same_file(path,folder).read_bytes()
    need(lib['sha'](b)==expected,'retained JSON SHA-256 mismatch: '+str(path))
    return json.loads(b)


def jsonl(path,folder):
    with same_file(path,folder).open(encoding='utf-8') as src:
        for line in src:
            yield json.loads(line)


def load_flips():
    prior=manifest(U1/'u1_product_isa.json',U1,U1_SHA)
    need(prior['flip_count']==108,'unexpected flip count from retained Product receipt')
    path=same_file(U1/'flipped.jsonl',U1)
    raw=path.read_bytes()
    rows=[json.loads(l) for l in raw.splitlines()]
    need(len(rows)==len({r['package'] for r in rows})==prior['flip_count'],
         'full flip ledger is incomplete or repeats packages')
    need(rows[:len(prior['top_flips'])]==prior['top_flips'],
         'full flip ledger does not agree with the pinned packet prefix')
    matches={}
    for row in jsonl(U1/'matched-product.jsonl',U1):
        if row['status']!='thumb/arm':
            continue
        package=row['package']
        need(package not in matches and len(row['LLVM'])==len(row['GCC'])==1,
             'matched Product join is ambiguous: '+package)
        matches[package]=row
    need(set(matches)=={row['package'] for row in rows},
         'full flip ledger and Product match ledger disagree')
    for row in rows:
        match=matches[row['package']]
        need(row['LLVM']==match['LLVM'][0]['metrics'] and row['GCC']==match['GCC'][0]['metrics']
             and row['srpm']==match['LLVM'][0]['srpm'],
             'Product aggregate mismatch: '+row['package'])
    return prior,rows,matches,raw


def perf_paths():
    report=manifest(PERF/'perf-image-census.json',PERF,PERF_SHA)
    need(report['gcc_method_check']['status']=='PASS'
         and report['gcc_method_check']['observed']['exec_bytes']==735633578,'GCC PERF gate not recorded')
    lane=report['images'][QB]
    need(lane['status']=='PASS' and set(lane['partitions'])=={'platform','prd'},
         'Official image census does not have both verified parts')
    paths={}
    receipts={}
    for part,details in lane['partitions'].items():
        path=same_file(PERF/f'files-{QB}-{part}.tsv',PERF)
        digest=lib['file_sha'](path)
        need(digest==details['ledger_sha256'],'PERF ledger SHA-256 mismatch: '+part)
        counters=Counter()
        with path.open(newline='') as src:
            reader=csv.DictReader(src,delimiter='\t')
            need(reader.fieldnames==['qb','path','sha256','mode','basis','exec_bytes','a32_est_bytes'],
                 'unexpected PERF ELF ledger columns')
            for row in reader:
                name=row['path']
                need(row['qb']==QB and name.startswith('/') and name not in paths
                     and SHA.fullmatch(row['sha256']),'invalid or repeated installed path: '+name)
                size,arm=int(row['exec_bytes']),int(row['a32_est_bytes'])
                need(0<=arm<=size,'unexpected installed ELF executable/A32 byte counts')
                paths[name] = dict(path=name,partition=part,sha256=row['sha256'],
                                   exec_bytes=size,a32_est_bytes=arm,basis=row['basis'],mode=row['mode'])
                counters.update(dict(elfs=1,exec_bytes=size,a32_est_bytes=arm,
                                     unclassified=int(row['basis']=='none')))
        need(counters==details['census'],'PERF ledger totals do not match '+part)
        receipts[part]=digest
    need(len(paths)==lane['totals']['elfs'],'Official ledger count differs from receipt')
    return lane['totals'],paths,receipts


def source_guest(name):
    # Reject path aliases other than the known flat root and optional ./ prefix.
    path=PurePosixPath(name.removeprefix('./').lstrip('/'))
    need(path.parts and '..' not in path.parts,'noncanonical RPM member path')
    return '/'+str(path)


def exact_candidates(name,installed):
    path=source_guest(name)
    candidates=[path]
    if not path.startswith('/prd/'):
        candidates.append('/prd'+path)
    return [installed[key] for key in candidates if key in installed]


def product_elf_index(matches):
    ledger=defaultdict(dict)
    for row in jsonl(U1/'LLVM-elf.jsonl',U1):
        name=row['package']
        if name not in matches:
            continue
        pkg=matches[name]['LLVM'][0]
        elf=row['elf']
        need(row['rpm_sha256']==pkg['rpm_sha256'] and elf not in ledger[name] and not row.get('hold'),
             'invalid or repeated Product ELF in '+name)
        ledger[name][elf]=row
    for name,row in matches.items():
        rpm=row['LLVM'][0]
        elfs=ledger[name]
        cumulative={metric:sum(item[metric] for item in elfs.values()) for metric in ISA_METRICS}
        need(len(elfs)==rpm['linked_arm_elf'] and all(
            cumulative[k]==rpm['metrics'][k] for k in ISA_METRICS),
            'Product ELF ledger does not reconcile: '+name)
    return ledger


def rpm_join(name,rpm,elfs,installed):
    paths={elf:exact_candidates(elf,installed) for elf in elfs}
    relevant={elf:options for elf,options in paths.items() if options}
    output=dict(package=name,rpm_sha256=rpm['rpm_sha256'],srpm=rpm['srpm'],
                product_elfs=len(elfs),candidate_elfs=len(relevant),hits=[],mismatches=[])
    if not relevant:
        output['status']='No installed ELF path match'
        return output
    origin=same_file(Path(rpm['origin']),MIRROR)
    need(lib['file_sha'](origin)==rpm['rpm_sha256'],'mirror RPM SHA-256 differs: '+name)
    seen=set()
    with origin.open('rb') as source:
        product['add_identity'](lib['rpm_identity'](source),rpm)
        for elf,raw in lib['rpm_members'](source,lambda path:path in relevant):
            need(elf not in seen,'duplicate ELF in pinned RPM: '+elf)
            seen.add(elf)
            digest=lib['sha'](raw)
            metrics=lib['isa'](lib['ELF'](raw))
            need(metrics is not None and all(metrics[k]==elfs[elf][k] for k in ISA_METRICS),
                 'RPM ELF classification differs from original ledger: '+elf)
            for match in relevant[elf]:
                if match['sha256']==digest:
                    output['hits'].append(dict(match,rpm_member=elf,arm_bytes=metrics['arm_bytes'],
                                               thumb_bytes=metrics['thumb_bytes'],
                                               unknown_bytes=metrics['unknown_bytes']))
                else:
                    output['mismatches'].append(dict(path=match['path'],rpm_member=elf,
                        rpm_elf_sha256=digest,image_elf_sha256=match['sha256']))
    need(seen==set(relevant),'some Product ELF members are missing in the pinned RPM: '+name)
    output['status']='Verified installed ELF' if output['hits'] else 'Paths present with different ELF bytes'
    return output


def classification(source):
    modes=defaultdict(list)
    for item in source.get('evidence',[]):
        text=item['text']
        file=Path(item['path']).name
        if file.endswith('.spec'):
            for match in SPEC_SET.finditer(text):
                flag,value=match.groups()
                if not INHERIT.search(value):
                    modes['Spec overwrites CFLAGS/CXXFLAGS'].append(item)
                    break
        for match in CMAKE_SET.finditer(text):
            flag,value=match.groups()[:2] if match[1] else match.groups()[2:]
            restores = INHERIT.search(value) or ('${'+flag+'}') in value
            if not restores:
                modes['CMake replaces flags'].append(item)
                break
    if not modes:
        modes['Other / no direct overwrite evidenced'] = source.get('evidence',[])
    return [dict(route=route,evidence=lines[:8],lines_found=len(lines))
            for route,lines in modes.items()]


def aggregate(result):
    owners=defaultdict(set)
    for row in result:
        for hit in row['hits']:
            owners[hit['path']].add(row['package'])
    unique_hits={}
    for row in result:
        per_path={}
        for hit in row['hits']:
            per_path[hit['path']]=hit
            unique_hits[hit['path']]=hit
        row['installed_elf_count']=len(per_path)
        row['installed_arm_bytes']=sum(x['arm_bytes'] for x in per_path.values())
        row['historical_a32_est_bytes']=sum(x['a32_est_bytes'] for x in per_path.values())
        row['shared_install_paths']=sorted(p for p in per_path if len(owners[p])>1)
    return dict(packages_with_verified_elfs=sum(r['installed_elf_count']>0 for r in result),
                unique_installed_ELFs=len(unique_hits),
                arm_bytes=sum(v['arm_bytes'] for v in unique_hits.values()),
                historical_a32_est_bytes=sum(v['a32_est_bytes'] for v in unique_hits.values()),
                shared_install_paths=sum(len(v)>1 for v in owners.values()),
                statuses=dict(Counter(r['status'] for r in result)))


def run(work):
    prior,flips,matches,raw=load_flips()
    original,installed,ledger_hashes=perf_paths()
    elfs=product_elf_index(matches)
    result=[]
    (work/'flipped.jsonl').write_bytes(raw)
    for row in flips:
        name=row['package']
        try:
            item=rpm_join(name,matches[name]['LLVM'][0],elfs[name],installed)
        except ERR as error:
            item=dict(package=name,status='HOLD',reason=str(error)[:500],hits=[],mismatches=[])
        result.append(item)
    counts=aggregate(result)
    present={x['package'] for x in result if x['installed_elf_count']}
    try:
        source=product['inspect_sources']([x for x in flips if x['package'] in present])
    except ERR as error:
        source={name:dict(hold=str(error)[:500]) for name in present}
    for row in result:
        if row['package'] in present:
            evidence=source.get(row['package'],{})
            row['optflags_classification']=classification(evidence)
            row['source_provenance']={k:v for k,v in evidence.items() if k!='evidence'}
    result.sort(key=lambda r:(-r['installed_arm_bytes'],r['package']))
    (work/'installed-flips-ledger.json').write_text(json.dumps(result,indent=2)+'\n')
    (work/'optflags-source-evidence.json').write_text(json.dumps(source,indent=2)+'\n')
    # Return the complete original flip ledger and all exact installed matches. The
    # unabridged local ledger retains file-hash mismatch details.
    compact=[dict({k:v for k,v in r.items() if k!='mismatches'},
                  mismatch_count=len(r['mismatches']),mismatch_examples=r['mismatches'][:2])
             for r in result]
    return dict(qb=QB,source_u1_sha256=U1_SHA,source_perf_sha256=PERF_SHA,
                perf_ledger_sha256=ledger_hashes,product_census_totals={
                    lane:record.get('totals') for lane,record in prior['lanes'].items()},
                perf_totals=original,flip_count=len(flips),
                original_flip_sha256=lib['sha'](raw),original_flip_jsonl=raw.decode('utf-8'),
                installed_totals=counts,installed_join=compact)


def main():
    work=lib['work_directory']()
    try:
        packet=run(work)
    except ERR as error:
        lib['packet']('U1_INSTALLED_FLIPS',dict(status='HOLD',reason=str(error)[:650]),work)
        return 2
    lib['packet']('U1_INSTALLED_FLIPS',packet,work)
    return 2 if packet['installed_totals']['statuses'].get('HOLD') else 0


if __name__=='__main__':
    raise SystemExit(main())
