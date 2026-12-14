"""Find retained Product RPM members with the same bytes as installed U1 ELFs."""

from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import runpy
import stat
import tempfile
import zipfile
import zlib
import lzma

HERE = Path(__file__).resolve().parent
join = runpy.run_path(str(HERE/'native-u1-installed-flips.py'))
lib, product = join['lib'], join['product']
WS, QB = join['WS'], join['QB']
PRIOR = WS/'temp/pm-dec12-u1-installed.f28qGe'
PRIOR_SHA = 'e3a3192d4f42f827e775cae0a58c6f37def89fed04b7118a45ec0671309cf1bb'
ERR = join['ERR']+(EOFError,zipfile.BadZipFile,zlib.error,lzma.LZMAError)
MIB = lib['MIB']
need = join['need']


def read_prefix(stream,count):
    return lib['read_exact'](stream,min(count,4))


def consume(stream,size,take):
    while size:
        block=lib['read_exact'](stream,min(size,MIB))
        take(block)
        size-=len(block)


def hash_elf(source,prefix=b''):
    digest=hashlib.sha256(prefix)
    for block in iter(lambda:source.read(MIB),b''):
        digest.update(block)
    return digest.hexdigest()


def scan_members(stream, work, callback):
    """Stream newc RPM members. Examine embedded TPK/WGT/ZIP ELFs like the image census."""
    remaining = 16*1024*MIB
    with lib['decompressed'](stream) as payload:
        while True:
            head=lib['read_exact'](payload,110)
            need(head[:6] in (b'070701',b'070702'),'unrecognized RPM CPIO header')
            mode,size,nsize=(int(head[x:x+8],16) for x in (14,54,94))
            need(0<nsize<=8192 and 110+nsize+size<=remaining,'oversized RPM member or payload')
            remaining-=110+nsize+size
            raw=lib['read_exact'](payload,nsize)
            need(raw.endswith(b'\0'),'bad RPM member pathname')
            name=raw[:-1].decode(errors='replace').removeprefix('./').lstrip('/')
            lib['skip'](payload,(-(110+nsize))%4)
            if name=='TRAILER!!!':
                return
            if not stat.S_ISREG(mode):
                lib['skip'](payload,size)
            else:
                head=read_prefix(payload,size)
                left=size-len(head)
                if head==b'\x7fELF':
                    h=hashlib.sha256(head)
                    consume(payload,left,h.update)
                    callback(name,h.hexdigest())
                elif (name.endswith(('.tpk','.wgt','.zip')) and
                      head in (b'PK\x03\x04',b'PK\x05\x06',b'PK\x07\x08')):
                    with tempfile.TemporaryFile(dir=work) as tmp:
                        tmp.write(head)
                        consume(payload,left,tmp.write)
                        tmp.seek(0)
                        with zipfile.ZipFile(tmp) as archive:
                            for item in archive.infolist():
                                if 4<=item.file_size<=1536*MIB:
                                    with archive.open(item) as member:
                                        start=read_prefix(member,item.file_size)
                                        if start==b'\x7fELF':
                                            callback(name+'!'+item.filename,hash_elf(member,start))
                                elif item.file_size>1536*MIB:
                                    need(False,'ZIP member exceeds the shared ELF census bound: '+item.filename)
                else:
                    lib['skip'](payload,left)
            lib['skip'](payload,(-size)%4)


def target_paths():
    prior=join['manifest'](PRIOR/'u1_installed_flips.json',PRIOR,PRIOR_SHA)
    need(prior['qb']==QB and prior['source_u1_sha256']==join['U1_SHA']
         and prior['source_perf_sha256']==join['PERF_SHA'],'unexpected prior installed join')
    _,flips,matches,raw=join['load_flips']()
    need(prior['original_flip_sha256']==lib['sha'](raw),'prior flip ledger does not match')
    _,image,hashes=join['perf_paths']()
    need(hashes==prior['perf_ledger_sha256'],'prior PERF ledger digests changed')
    members=join['product_elf_index'](matches)
    previous={r['package']:r for r in prior['installed_join']}
    need(set(previous)==set(matches),'installed join package roster differs from flips')
    paths={}
    per_package={}
    for row in flips:
        package=row['package']
        prior_row=previous[package]
        expected={name:join['exact_candidates'](name,image) for name in members[package]}
        expected={name:items for name,items in expected.items() if items}
        need(len(expected)==prior_row.get('candidate_elfs'),
             'prior path census does not reconcile: '+package)
        per_package[package]={'previous_status':prior_row['status'],
                              'candidate_image_paths':sorted({r['path'] for items in expected.values() for r in items})}
        for items in expected.values():
            for record in items:
                current=paths.setdefault(record['path'],dict(record,flip_packages=set()))
                current['flip_packages'].add(package)
    for record in paths.values():
        record['flip_packages']=sorted(record['flip_packages'])
    return paths,per_package,hashes


def scan_mirror(targets,work):
    rpms,pins,identity=product['mirror_inventory']()
    need(len(rpms)==len(pins)==identity['expected_rpm_count']==5880 and
         identity['list_digest_matched'] and {p.name for p in rpms}==set(pins),
         'RPM mirror does not match the verified 5,880-member roster')
    wanted={v['sha256'] for v in targets.values()}
    found=defaultdict(list)
    covered=0
    entries=0
    errors=[]
    for rpm in rpms:
        try:
            digest=lib['file_sha'](rpm)
            need(digest==pins[rpm.name],'RPM SHA-256 differs from the retained list')
            with rpm.open('rb') as stream:
                ident=lib['rpm_identity'](stream)
                receipt=dict(ident,rpm=str(rpm.relative_to(product['MIRROR'])),rpm_sha256=digest)

                def match(name,elf_sha):
                    nonlocal entries
                    entries+=1
                    if elf_sha in wanted:
                        found[elf_sha].append(dict(receipt,member=name))

                scan_members(stream,work,match)
            covered+=1
        except ERR as exc:
            errors.append([rpm.name,str(exc)[:300]])
    return found,dict(identity=identity,scanned_rpms=covered,hashed_elf_members=entries,holds=errors)


def breakdown(targets,found,complete):
    buckets=defaultdict(Counter)
    providers=defaultdict(Counter)
    modes=defaultdict(Counter)
    for path in sorted(targets):
        row=targets[path]
        matches=found.get(row['sha256'],[])
        names=sorted({match['name'] for match in matches})
        same=set(names)&set(row['flip_packages'])
        if len(names)>1:
            status='multiple provider packages'
        elif same:
            status='flipped package provides identical bytes'
        elif names:
            status='different package provides identical bytes'
        elif complete:
            status='no provider in this repo'
        else:
            status='provider unresolved, RPM scan incomplete'
        row.update(providers=matches,provider_packages=names,provider_status=status)
        counts=dict(paths=1,exec_bytes=row['exec_bytes'],a32_est_bytes=row['a32_est_bytes'])
        buckets[status].update(counts)
        modes[row['mode']].update(counts)
        for name in names:
            providers[name].update(counts)
    return dict(provider_breakdown=buckets,by_provider_name=providers,by_image_mode=modes,
                unique_image_paths=len(targets),
                installed_a32_est_bytes=sum(r['a32_est_bytes'] for r in targets.values()),
                installed_exec_bytes=sum(r['exec_bytes'] for r in targets.values()))


def main():
    work=lib['work_directory']()
    try:
        targets,packages,hashes=target_paths()
        found,coverage=scan_mirror(targets,work)
        summary=breakdown(targets,found,coverage['scanned_rpms']==5880)
        report=dict(qb=QB,prior_join_sha256=PRIOR_SHA,perf_ledger_sha256=hashes,
                    coverage=coverage,summary=summary,packages=packages,paths=targets)
        lib['packet']('U1_IMAGE_PROVIDERS',report,work)
        return 2 if coverage['holds'] else 0
    except ERR as error:
        lib['packet']('U1_IMAGE_PROVIDERS',dict(status='HOLD',reason=str(error)[:800]),work)
        return 2


if __name__=='__main__':
    raise SystemExit(main())
