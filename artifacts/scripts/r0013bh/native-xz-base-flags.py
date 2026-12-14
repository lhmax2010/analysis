"""Read shipped xz and liblzma compile options from the two pinned Base repositories."""

from collections import Counter
import json
import os
from pathlib import Path
import re
import resource
import runpy
import shlex
import shutil
import struct
import subprocess
import xml.etree.ElementTree as ET
import zlib

lib = runpy.run_path(str(Path(__file__).with_name('native-arm-evidence.py')))
ROOT = 'http://repos.vd.sec.samsung.net/'
LANES = {
    'GCC': (ROOT+'base/tizen-10.1-base/standard/tizen-10.1-base-standard_20260919.1/', '1.15'),
    'LLVM': (ROOT+'obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261113.1/', '1.65'),
}
VERSION = '5.8.1'
OBS = ['osc','-A','http://168.219.245.220:80','remotebuildlog',
       'Tizen:10.0:Base:Dev:LLVM','xz','standard','armv7l']
ERRORS = (OSError,ValueError,KeyError,TypeError,AttributeError,struct.error,subprocess.SubprocessError,ET.ParseError,zlib.error)
SOURCE = re.compile(r'(?:^|/)(?:xz|liblzma)-5[.]8[.]1-(1[.](?:15|65))[.]src[.]rpm$')
RUNTIME = re.compile(r'^(?:xz(?:-utils|-libs|-lzma)?|liblzma[0-9]*)$')
CLI_PATH = re.compile(r'(?:^|/)(?:xz|liblzma[.]so(?:[.][\w]+)*)$')
DEBUG_PATH = re.compile(r'(?:^|/)(?:xz|liblzma[.]so(?:[.][\w]+)*)(?:-[\w.+~-]+)?[.]debug$')
DRIVER = re.compile(r'^(?:[\w.-]+-)?(?:clang(?:\+\+)?|gcc|cc)(?:-[0-9.]+)?$')
SOURCE_PATH = re.compile(r'(?:^|/)(?:src/)?(?:liblzma|xz)/[^\s]*[.]c$')


class Reader:
    def __init__(self, data, endian, pos=0, end=None):
        self.data = data
        self.endian = endian
        self.pos = pos
        self.end = len(data) if end is None else end

    def take(self, size):
        lib['need'](self.pos+size <= self.end,'truncated DWARF field')
        raw = self.data[self.pos:self.pos+size]
        self.pos += size
        return raw

    def uint(self, size):
        return int.from_bytes(self.take(size),'little' if self.endian=='<' else 'big')

    def leb(self, signed=False):
        value = 0
        for shift in range(0,70,7):
            byte = self.uint(1)
            value |= (byte&127)<<shift
            if not byte&128:
                if signed and byte&64:
                    value -= 1<<(shift+7)
                return value
        raise ValueError('oversized DWARF LEB128')

    def string(self):
        stop = self.data.find(b'\0',self.pos,self.end)
        lib['need'](stop>=0,'unterminated DWARF string')
        return self.take(stop-self.pos+1)[:-1].decode(errors='replace')


def abbrevs(section, offset, endian):
    r = Reader(section,endian,offset)
    table = {}
    while number := r.leb():
        tag = r.leb()
        r.uint(1)
        fields = []
        while True:
            attr,form = r.leb(),r.leb()
            if not attr and not form:
                break
            fields.append((attr,form,r.leb(True) if form==0x21 else None))
        table[number]=tag,fields
    return table


def attr_value(r, form, implicit, offset_size, address_size, version):
    fixed = {0x01:address_size,0x05:2,0x06:4,0x07:8,0x0b:1,0x0c:1,
             0x10:address_size if version==2 else offset_size,
             0x11:1,0x12:2,0x13:4,0x14:8,0x17:offset_size,0x1c:4,
             0x20:8,0x24:8,0x1f01:address_size,0x1f20:offset_size,0x1f21:offset_size}
    if form in fixed:
        return r.uint(fixed[form])
    if form in (0x0e,0x1d,0x1f):
        return (form,r.uint(offset_size))
    if form in (0x1a,0x1f02):
        return (0x1a,r.leb())
    if 0x25<=form<=0x28:
        return (0x1a,r.uint(form-0x24))
    if 0x29<=form<=0x2c:
        return r.uint(form-0x28)
    if form==0x08:
        return r.string()
    if form in (0x0f,0x15,0x1b,0x22,0x23):
        return r.leb()
    if form==0x0d:
        return r.leb(True)
    if form==0x16:
        return attr_value(r,r.leb(),None,offset_size,address_size,version)
    if form==0x19:
        return 1
    if form==0x21:
        return implicit
    if form==0x1e:
        return r.take(16)
    if form in (0x03,0x04,0x09,0x0a,0x18):
        size = {0x03:2,0x04:4,0x0a:1}.get(form)
        return r.take(r.uint(size) if size else r.leb())
    raise ValueError(f'unsupported DWARF form 0x{form:x}')


def cu_producers(elf):
    info = elf.by_name('.debug_info')
    abbreviations = elf.by_name('.debug_abbrev')
    strings = elf.by_name('.debug_str')
    line_strings = elf.by_name('.debug_line_str')
    str_offsets = elf.by_name('.debug_str_offsets')
    tables = {}
    r = Reader(info,elf.endian)
    rows = []
    holds=[]
    while r.pos < r.end:
        cu_offset = r.pos
        initial = r.uint(4)
        if initial==0:
            continue
        offset_size = 8 if initial==0xffffffff else 4
        length = r.uint(8) if offset_size==8 else initial
        end = r.pos+length
        lib['need'](end <= r.end,'DWARF unit exceeds .debug_info')
        unit = Reader(info,elf.endian,r.pos,end)
        r.pos = end
        try:
            version = unit.uint(2)
            lib['need'](2 <= version <= 5,'unsupported DWARF unit version')
            if version>=5:
                unit_type,address_size = unit.uint(1),unit.uint(1)
                at = unit.uint(offset_size)
                if unit_type in (2,6):
                    unit.take(8+offset_size)
                elif unit_type in (4,5):
                    unit.take(8)
            else:
                at,address_size = unit.uint(offset_size),unit.uint(1)
            lib['need'](address_size in (4,8),'unexpected DWARF address size')
            code = unit.leb()
            if not code:
                continue
            if at not in tables:
                tables[at] = abbrevs(abbreviations,at,elf.endian)
            tag, fields = tables[at][code]
            if tag not in (0x11,0x3c,0x4a):
                continue
            values = {attr:attr_value(unit,form,implicit,offset_size,address_size,version)
                      for attr,form,implicit in fields}

            def resolve(value):
                if isinstance(value,str):
                    return value
                if not isinstance(value,tuple):
                    return None
                form,offset = value
                if form==0x0e:
                    return lib['text_at'](strings,offset)
                if form==0x1f:
                    return lib['text_at'](line_strings,offset)
                if form==0x1a and 0x72 in values:
                    address = values[0x72]+offset*offset_size
                    index = Reader(str_offsets,elf.endian,address).uint(offset_size)
                    return lib['text_at'](strings,index)
                return None

            producer = resolve(values.get(0x25))
            # Clang can emit a separate producer-flags attribute alongside a version-only producer.
            apple_flags = resolve(values.get(0x3fe2))
            if producer or apple_flags:
                rows.append(dict(offset=cu_offset,name=resolve(values.get(0x03)),
                                 producer=producer,producer_flags=apple_flags))
        except ERRORS as e:
            holds.append(dict(offset=cu_offset,reason=str(e)[:200]))
    return rows,holds


def arguments(text):
    try:
        return shlex.split(text or '')
    except ValueError:
        return (text or '').split()


def relevant(argv):
    return dict(
        optimization=[x for x in argv if re.fullmatch(r'-O(?:[0123sgz]|fast)?',x)],
        thumb=[x for x in argv if x in ('-mthumb','-marm','-mno-thumb') or x.startswith('-Wa,-mimplicit-it=')],
        ssp=[x for x in argv if re.fullmatch(r'-f(?:no-)?stack-protector(?:-[\w-]+)?',x)],
        lto=[x for x in argv if re.fullmatch(r'-f(?:no-)?(?:lto(?:=[\w-]+)?|fat-lto-objects|whole-program)',x)],
        inline=[x for x in argv if re.fullmatch(r'-f(?:no-)?[\w-]*inline[\w=-]*',x)
                or x.startswith(('inline-threshold=', '-inline-threshold=', '--param=inline-','--param=max-inline-'))],
    )


def evidence_groups(rows):
    groups=Counter()
    for row in rows:
        pair=(row.get('producer') or '',row.get('producer_flags') or '')
        groups[pair]+=1
    return [dict(producer=p,producer_flags=f or None,compile_units=n,
                 flags=relevant(arguments(p)+arguments(f)))
            for (p,f),n in groups.most_common()]


def has_optimization(group):
    return any(row['flags']['optimization'] for row in group)


def recorded_notes(elf):
    comments = [s.decode(errors='replace') for s in elf.by_name('.comment').split(b'\0') if s]
    switch_strings = []
    structured = []
    for section in ('.GCC.command.line','.llvmcmd'):
        for entry in elf.by_name(section).split(b'\0'):
            if entry:
                line = entry.decode(errors='replace')
                switch_strings.append(dict(section=section,text=line,flags=relevant(arguments(line))))
    for name,typ,data in elf.notes():
        # Retain printable GNU build-attribute evidence. Build-ID and ABI notes contain no argv.
        if typ in (0x100,0x101) and name.startswith(b'GA'):
            # GCC's annobin GNU build attributes encode named properties, not an argv.
            printable = [b.decode() for b in re.findall(rb'[ -~]{3,}',name+b'\0'+data)]
            if printable:
                structured.append(dict(note_type=typ,text=' '.join(printable)[:350]))
    return dict(comment=comments,recorded_switches=switch_strings,gnu_build_attributes=structured[:40])


def debug_rpms(rows,release):
    return [r for r in rows if r['arch']=='armv7l' and r['version']==VERSION
            and r['release']==release and r['name'].endswith('-debuginfo')
            and SOURCE.search(r.get('srpm') or '') and SOURCE.search(r['srpm'])[1]==release]


def chosen_rpms(rows, release):
    source=lambda r: SOURCE.search(r.get('srpm') or '')
    same=[r for r in rows if r['arch']=='armv7l' and r['version']==VERSION and r['release']==release
          and source(r) and source(r)[1]==release]
    runtime=[r for r in same if RUNTIME.fullmatch(r['name'])]
    debug=debug_rpms(same,release)
    lib['need'](runtime,'expected exact armv7l runtime RPMs are absent')
    lib['need'](len({r['name'] for r in runtime+debug})==len(runtime+debug),
                'ambiguous runtime or debug package by name')
    return runtime,debug


def collect_package(row, work, debug=False):
    entries=[]
    with lib['downloaded'](row,work) as p, p.open('rb') as f:
        ident=lib['rpm_identity'](f)
        lib['need'](all(ident[k]==row[k] for k in ('name','epoch','version','release','arch','srpm')),
                    'RPM header differs from pinned package metadata')
        def select(path):
            if debug:
                return bool(DEBUG_PATH.search(path)) or path.startswith('usr/lib/debug/.build-id/')
            return bool(CLI_PATH.search(path))
        for path,raw in lib['rpm_members'](f,select):
            elf=lib['ELF'](raw)
            if elf.machine!=40 or elf.bits!=1:
                continue
            base = dict(path=path,sha256=lib['sha'](raw),build_id=elf.build_id(),rpm=row['name'])
            if debug:
                producers,holds=cu_producers(elf)
                base.update(compilation_units=producers,dwarf_holds=holds,notes=recorded_notes(elf))
            else:
                base['notes']=recorded_notes(elf)
            entries.append(base)
    return entries


def role(path):
    return 'liblzma' if re.search(r'(^|/)liblzma[.]so',path) else 'xz'


def obs_build_log(work, release, last_success=False):
    if not shutil.which('osc'):
        return dict(hold='osc not available for the LLVM fallback')
    # Keep authentication configuration readable. All proxy overrides are disabled for the OBS request.
    env = {k:v for k,v in os.environ.items() if k.lower() not in
           ('http_proxy','https_proxy','all_proxy','ftp_proxy','no_proxy')}
    env.update(NO_PROXY='168.219.245.220',no_proxy='168.219.245.220')
    tag = 'last-success' if last_success else 'current'
    target = work/('llvm-obs-remotebuildlog-'+tag+'.txt')
    argv = OBS[:4]+['--lastsucceeded']+OBS[4:] if last_success else OBS

    def limit():
        resource.setrlimit(resource.RLIMIT_FSIZE,(96*lib['MIB'],96*lib['MIB']))

    with target.open('xb') as f:
        try:
            proc = subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,
                                  env=env,timeout=120,preexec_fn=limit)
        except subprocess.TimeoutExpired:
            return dict(hold='OBS log request timed out')
    receipt=dict(argv=argv,log=target.name,exit=proc.returncode,sha256=lib['file_sha'](target))
    if proc.returncode:
        return receipt | dict(hold='OBS log command failed')
    text=target.read_text(errors='replace')
    exact = re.compile(r'(?<![\w.])xz[-_]5[.]8[.]1-'+re.escape(release)+
                       r"(?=(?:[.]src[.]rpm|[.]armv7l[.]rpm)?(?:[\s\"']|$))")
    artifact = re.compile(r'\bwrote:|\b(?:building|built|rpmbuild)\b',re.I)
    references = [(i,line[:330]) for i,line in enumerate(text.splitlines(),1)
                  if exact.search(line) and artifact.search(line)]
    receipt['nevra_evidence']=references[:12]
    if not references:
        return receipt | dict(hold=tag+' OBS log lacks a build/output line for the shipped source version-release')
    evidence=[]
    counts=Counter()
    directory_components={}
    for i,line in enumerate(text.splitlines(),1):
        directory=re.search(r"make(?:\[(\d+)\])?: (Entering|Leaving) directory ['`]+([^'`]+)['`]",line)
        if directory:
            depth=int(directory[1] or 0)
            if directory[2]=='Leaving':
                directory_components.pop(depth,None)
            else:
                directory_components[depth]=next((name for name in ('liblzma','xz')
                    if directory[3].rstrip('/').endswith('/src/'+name)),None)
        if ' -c ' not in line:
            continue
        argv=arguments(re.sub(r'^\[\s*\d+(?:[.]\d+)?s?\]\s*','',line))
        try:
            begin=next(j for j,arg in enumerate(argv) if DRIVER.fullmatch(Path(arg).name))
        except StopIteration:
            continue
        sources=[arg for arg in argv[begin+1:] if not arg.startswith('-') and arg.endswith('.c')]
        if not sources or '-c' not in argv[begin+1:]:
            continue
        direct={('liblzma' if re.search(r'(^|/)liblzma/',arg) else 'xz')
                for arg in sources if SOURCE_PATH.search(arg)}
        if len(direct)>1:
            continue
        package=next(iter(direct),None)
        if not package:
            outputs=[arg for arg in argv[begin+1:] if re.search(r'(?:^|/)(?:liblzma_la-|xz-).*[.]o$',arg)]
            if outputs:
                package='liblzma' if 'liblzma_la-' in outputs[0] else 'xz'
            elif directory_components:
                package=directory_components[max(directory_components)]
        if not package:
            continue
        flags=relevant(argv[begin:])
        key=json.dumps(flags,sort_keys=True)
        counts[(package,key)]+=1
        if counts[(package,key)]==1:
            evidence.append(dict(line=i,component=package,source=sources,argv=argv[begin:],flags=flags))
    receipt.update(groups=[dict(component=package,flags=json.loads(k),commands=n)
                           for (package,k),n in counts.items()],representative_compile_argv=evidence[:20])
    if not evidence:
        receipt['hold']='OBS log has no qualifying xz/liblzma compile argv'
    return receipt


def obs_log(work,release):
    attempts=[]
    for last_success in (True,False):
        result=obs_build_log(work,release,last_success)
        if not result.get('hold'):
            result['prior_attempts']=attempts
            return result
        attempts.append(result)
        if result['hold']=='osc not available for the LLVM fallback':
            break
    return dict(hold='No release-bound OBS compile argv found in the logs queried',
                attempts=attempts)


def collect_lane(lane, work):
    base,release = LANES[lane]
    meta,problems = {},[]
    rows,meta=lib['repository'](base+'repos/base/armv7l/packages/')
    runtime,debuginfo=chosen_rpms(rows,release)
    debug_repo_attempts=[]
    if not debuginfo:
        for suffix in ('debug/','debug/packages/','debuginfo/'):
            url=base+'repos/base/armv7l/'+suffix
            try:
                entries,details=lib['repository'](url)
                debuginfo=debug_rpms(entries,release)
                debug_repo_attempts.append(dict(details,matching=len(debuginfo)))
                if debuginfo:
                    break
            except ERRORS as e:
                debug_repo_attempts.append(dict(url=url,hold=str(e)[:220]))
    binaries=[]
    debug_elf=[]
    for is_debug, packages, target in ((False,runtime,binaries),(True,debuginfo,debug_elf)):
        for pkg in packages:
            try:
                target.extend(collect_package(pkg,work,is_debug))
            except ERRORS as e:
                problems.append(dict(rpm=pkg['name'],reason=str(e)[:330]))
    (work/(lane+'-xz-elf.json')).write_text(json.dumps(dict(runtime=binaries,debug=debug_elf),indent=2)+'\n')
    evidence=[]
    for deployed in binaries:
        matched=[d for d in debug_elf if d['build_id'] and d['build_id']==deployed['build_id']]
        unique={}
        for item in matched:
            unique[item['sha256']]=item
        matched=list(unique.values())
        rec = dict(component=role(deployed['path']),path=deployed['path'],rpm=deployed['rpm'],
                   build_id=deployed['build_id'],notes=deployed['notes'],
                   matched_debuginfo=[dict(path=d['path'],rpm=d['rpm'],build_id=d['build_id'],
                                          sha256=d['sha256'],dwarf_holds=len(d['dwarf_holds']))
                                      for d in matched])
        rec['producer_groups']=evidence_groups(matched[0]['compilation_units']) if len(matched)==1 else []
        need_log=not has_optimization(rec['producer_groups']) and not has_optimization(deployed['notes']['recorded_switches'])
        rec['flag_evidence']='DW_AT_producer' if has_optimization(rec['producer_groups']) else (
            'ELF recorded switches' if not need_log else 'optimization unknown')
        evidence.append(rec)
    record=dict(base=base,version=VERSION,release=release,metadata=meta,runtime=runtime,
                debug_repository_attempts=debug_repo_attempts,
                debuginfo=debuginfo,problems=problems,binaries=evidence)
    unknown=set()
    for component in ('xz','liblzma'):
        groups=[group['flags'] for r in evidence if r['component']==component
                for group in r['producer_groups']+r['notes']['recorded_switches']]
        missing=[k for k in ('optimization','thumb','ssp','lto','inline')
                 if not any(g[k] for g in groups)]
        if missing:
            unknown.add(component)
            record.setdefault('unrecorded_categories',{})[component]=missing
    if lane=='LLVM' and unknown:
        record['obs_fallback']=obs_log(work,release)
        record['obs_fallback_components']=sorted(unknown)
    elif unknown:
        record['missing_compile_flags']=sorted(unknown)
    return record


def main():
    work=lib['work_directory']()
    report=dict(lanes={},interpretation=(
        'An empty flag category is unrecorded. Only GNU-build-ID-bound debug or a release-identified '
        'OBS argv can be assigned to the shipped binary. Compiler version and build ID are provenance.'))
    for lane in LANES:
        try:
            report['lanes'][lane]=collect_lane(lane,work)
        except ERRORS as e:
            report['lanes'][lane]=dict(hold=str(e)[:550])
            if lane=='LLVM':
                try:
                    report['lanes'][lane]['obs_fallback']=obs_log(work,LANES[lane][1])
                except ERRORS as err:
                    report['lanes'][lane]['obs_fallback']=dict(hold=str(err)[:550])
    lib['packet']('XZ_BASE_FLAGS',report,work)


if __name__=='__main__':
    main()
