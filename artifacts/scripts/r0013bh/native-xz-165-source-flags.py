"""Read the shipped LLVM xz source revision and historical build configuration."""

from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import runpy
import shlex
import shutil
import subprocess
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

HERE=Path(__file__).resolve().parent
lib=runpy.run_path(str(HERE/'native-arm-evidence.py'))
xz=runpy.run_path(str(HERE/'native-xz-base-flags.py'))
WS=lib['WORKSPACE']
PRIOR=WS/'temp/pm-dec12-xz-r2.vFmShW'
PRIOR_SHA='0f2eb58b2832e2383d1126cc61b7a2564b8f37d9459e4760fded7369bd20ac08'
API='http://168.219.245.220:80'
PROJECT='Tizen:10.0:Base:Dev:LLVM'
BUILD=f'/build/{PROJECT}/standard/armv7l/xz'
SOURCE=f'/source/{PROJECT}/xz'
PROJ=f'/source/{PROJECT}/_project'
VERSREL='5.8.1-1.65'
MD5=re.compile(r'[a-f0-9]{32}')
REV=re.compile(r'[0-9]+|[a-f0-9]{32}')
ERR=(OSError,ValueError,KeyError,TypeError,AttributeError,ET.ParseError,subprocess.SubprocessError)
need=lib['need']
SIGNAL=re.compile(
    r'(?i)Optflags:|\b(?:CFLAGS|CPPFLAGS|CXXFLAGS|LDFLAGS|CC|CXX)\b|'
    r'optflags|set_build_flags|__global_cflags|optflags_toolchain|_lto_cflags|%configure|'
    r'cmake|clang.force|gcc.force|toolchain_override|%patch|%autosetup|%autopatch|'
    r'(?<!\w)-(?:O[0-3szg]|marm|mthumb|f(?:no-)?(?:stack-protector|lto|inline|gnu89-inline))')


def xml_rows(raw,tag):
    return [record.attrib | {node.tag.rsplit('}',1)[-1]:(node.text or '').strip()
                           for node in record} for record in ET.fromstring(raw).findall('{*}'+tag)]


class OBS:
    def __init__(self,work):
        need(bool(shutil.which('osc')),'osc is unavailable')
        self.work=work
        self.env={k:v for k,v in os.environ.items() if k.lower() not in
                  ('http_proxy','https_proxy','all_proxy','ftp_proxy','no_proxy')}
        self.env.update(no_proxy='168.219.245.220',NO_PROXY='168.219.245.220')
        self.receipts=[]

    def get(self,name,*args,limit=12*lib['MIB']):
        argv=['osc','-A',API,*args]
        dest=self.work/name
        err=self.work/(name+'.stderr')
        record=dict(argv=argv,file=name)
        self.receipts.append(record)

        def cap_file():
            resource.setrlimit(resource.RLIMIT_FSIZE,(limit,limit))

        try:
            with dest.open('xb') as out,err.open('xb') as errors:
                done=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=out,stderr=errors,
                                    cwd=self.work,env=self.env,timeout=90,preexec_fn=cap_file)
            record.update(exit=done.returncode,sha256=lib['file_sha'](dest))
            need(done.returncode==0,'OSC request failed: '+name)
            raw=dest.read_bytes()
            need(0<len(raw)<=limit,'OSC response empty or oversized: '+name)
            return raw
        except (OSError,ValueError,subprocess.SubprocessError) as error:
            record['hold']=str(error)
            raise ValueError(str(error)) from error

    def api(self,name,path):
        return self.get(name,'api','-X','GET',path)


def prior_receipt():
    path=PRIOR/'xz_base_flags.json'
    need(path.is_file() and path.resolve()==path,'missing Native xz receipt')
    raw=path.read_bytes()
    need(lib['sha'](raw)==PRIOR_SHA,'Native xz receipt SHA-256 differs')
    return json.loads(raw)['lanes']['LLVM']


def rpm_source_receipts(lane,work):
    need(lane['version']+'-'+lane['release']==VERSREL,'LLVM source receipt version differs')
    rows=lane['runtime']
    need(sorted(r['name'] for r in rows)==['liblzma','xz'],'unexpected LLVM binary RPM set')
    result=[]
    for row in rows:
        need(row['version']+'-'+row['release']==VERSREL and row['arch']=='armv7l'
             and row['srpm']=='xz-'+VERSREL+'.src.rpm'
             and row['url'].startswith(xz['LANES']['LLVM'][0]+'repos/base/armv7l/packages/'),
             'RPM does not match pinned LLVM Base release')
        with lib['downloaded'](row,work) as path:
            fields=subprocess.check_output(
                ['rpm','-qp','--qf','%{DISTURL}\n%{BUILDTIME}\n%{SOURCERPM}\n',path],
                timeout=30,text=True).splitlines()
        need(len(fields)==3 and fields[2]==row['srpm'] and fields[1].isdigit(),
             'unexpected shipped RPM identity fields')
        url=urlsplit(fields[0])
        parts=url.path.strip('/').split('/')
        digest=None
        if url.scheme=='obs' and parts[:2]==[PROJECT,'standard'] and len(parts)==3:
            match=re.fullmatch(r'([a-f0-9]{32})-xz',parts[2])
            if match:
                digest=match[1]
        result.append(dict(name=row['name'],rpm_sha256=row['sha256'],disturl=fields[0],
                           source_md5=digest,buildtime=int(fields[1]),source_rpm=fields[2]))
    return result


def exact_history(rows):
    return [r for r in rows
            if r.get('versrel')==VERSREL or
            (r.get('versrel')=='5.8.1-1' and r.get('bcnt')=='65')]


def bind_source(history,rpms):
    matches=exact_history(history)
    dist={row['source_md5'] for row in rpms if row.get('source_md5')}
    need(len(dist)<=1,'shipped xz and liblzma carry distinct OBS source revisions')
    if dist:
        selected=next(iter(dist))
        candidates=[r for r in matches if r.get('srcmd5')==selected]
        need(not matches or candidates,'exact OBS release history conflicts with shipped RPM DISTURL')
        basis='shipped RPM DISTURL with exact release history' if candidates else 'shipped RPM DISTURL'
    else:
        choices={r.get('srcmd5') for r in matches}
        need(len(choices)==1,'cannot bind 5.8.1-1.65 to one OBS source revision')
        selected=next(iter(choices))
        candidates=matches
        basis='exact release build history'
    need(isinstance(selected,str) and MD5.fullmatch(selected),'invalid OBS source MD5')
    return dict(srcmd5=selected,basis=basis,build_history=candidates)


def file_md5(listing,name):
    entry=[e for e in ET.fromstring(listing).findall('{*}entry') if e.get('name')==name]
    need(len(entry)==1 and MD5.fullmatch(entry[0].get('md5','')),'missing OBS file digest for '+name)
    return entry[0].get('md5')


def verify_bytes(raw,expected,name):
    need(hashlib.md5(raw,usedforsecurity=False).hexdigest()==expected,
         'historical OBS file digest differs: '+name)


def historical_config(revisions,start,end):
    dated=[(int(row['time']),row) for row in revisions
           if row.get('time','').isdigit() and REV.fullmatch(row.get('rev',''))]
    ordered=sorted(dated,key=lambda pair:(pair[0],pair[1]['rev']))
    eligible=[(stamp,row) for stamp,row in ordered if stamp<start]
    need(eligible,'project configuration history does not predate the observed build window')
    time,row=eligible[-1]
    need(not any(start<=stamp<=end for stamp,_ in ordered),
         'project metadata changed within the observed build window')
    need(sum(stamp==time for stamp,_ in eligible)==1,'project configuration revisions tie at the build date')
    return row


def build_window(binding,rpms):
    times=[r['buildtime'] for r in rpms]
    candidates=[]
    for row in binding['build_history']:
        when,duration=row.get('time',''),row.get('duration','')
        if when.isdecimal() and duration.isdecimal() and int(duration)>0:
            finish=int(when)
            start=finish-int(duration)
            if all(start<=t<=finish for t in times):
                candidates.append((start,finish))
    if len(set(candidates))==1:
        start,end=candidates[0]
        return start,end,'build-history duration ending at its time, corroborated by RPM build times'
    return min(times),max(times),'RPM build timestamps only; full build interval unproven'


def relevant_text(raw,kind):
    rows=[]
    frames=[]
    stage=''
    for i,line in enumerate(raw.decode('utf-8',errors='replace').splitlines(),1):
        text=line.strip()
        if re.match(r'^%if(?:arch|narch|os|nos)?\b',text):
            frames.append(text)
            continue
        if re.match(r'^%(?:else|elif)\b',text) and frames:
            frames[-1]=frames[-1]+' → '+text
            continue
        if re.match(r'^%endif\b',text) and frames:
            frames.pop()
            continue
        if re.match(r'^%(?:prep|build|install|check|files)\b',text):
            stage=text
        if SIGNAL.search(text) and not text.startswith('#'):
            optflag=re.match(r'(?i)^Optflags:\s*(\S+)',text)
            if kind=='config' and optflag and optflag[1] not in ('armv7l','armv7hl','armv7hnl'):
                continue
            rows.append(dict(line=i,text=text[:750],conditions=list(frames),stage=stage))
    return rows


def optflags_policy(rows):
    # Resolve simple literal macros only. RPM conditions, expansions and inherited
    # config inputs remain visible in the source, with no macro execution here.
    definitions={}
    duplicates=set()
    for row in rows:
        match=re.fullmatch(r'%(?:define|global)\s+([A-Za-z_][A-Za-z_0-9]*)\s+(.+)',row['text'])
        if match and not row['conditions']:
            name,body=match.groups()
            if name in definitions:
                duplicates.add(name)
            definitions[name]=body
    for name in duplicates:
        definitions.pop(name)
    evidence=[]
    for row in rows:
        match=re.fullmatch(r'(?i)Optflags:\s+(armv7l|armv7hl|armv7hnl)\s+(.+)',row['text'])
        if not match:
            continue
        arch,flags=match.groups()
        for _ in range(8):
            expanded=re.sub(r'%\{([A-Za-z_][A-Za-z_0-9]*)\}',lambda m:definitions.get(m[1],m[0]),flags)
            if flags==expanded:
                break
            flags=expanded
        evidence.append(dict(arch=arch,line=row['line'],conditions=row['conditions'],
                             text=flags,options=xz['relevant'](xz['arguments'](flags)),
                             unresolved_macros='%' in flags))
    return evidence


def recorded_cu_names(lane):
    source=PRIOR/'LLVM-xz-elf.json'
    if not source.is_file() or source.resolve()!=source:
        return dict(hold='retained per-CU file unavailable')
    observed=json.loads(source.read_bytes())
    grouped=[]
    for binary in lane['binaries']:
        for evidence in binary.get('matched_debuginfo',[]):
            matches=[row for row in observed.get('debug',[]) if row.get('sha256')==evidence['sha256']
                     and row.get('build_id')==binary['build_id']]
            if len(matches)!=1:
                continue
            units=matches[0]['compilation_units']
            expected=Counter()
            for group in binary['producer_groups']:
                expected[(group['producer'],group['producer_flags'])]+=group['compile_units']
            actual=Counter((row.get('producer') or '',row.get('producer_flags')) for row in units)
            if actual!=expected:
                continue
            for row in units:
                options=xz['relevant'](xz['arguments'](row.get('producer'))+
                                       xz['arguments'](row.get('producer_flags')))
                if any(options.values()):
                    grouped.append(dict(component=binary['component'],name=row.get('name'),options=options,
                                        producer=row.get('producer'),build_id=binary['build_id']))
    return dict(flag_bearing_units=grouped,source_file_sha256=lib['file_sha'](source),
                binding='debug build ID, debug ELF SHA-256 and observed producer counts')


def log_argv(raw,srcmd5):
    text=raw.decode(errors='replace')
    stamp=re.compile(r"(?m)\bsrcmd5 ['\"]?"+re.escape(srcmd5)+r"\b")
    release=re.compile(r'(?m)^.*\bWrote:\s+\S*/xz-'+re.escape(VERSREL)+r'\.armv7l\.rpm\s*$')
    if not stamp.search(text) or not release.search(text):
        return dict(hold='OBS log lacks both source MD5 and exact shipped binary output')
    commands=[]
    for i,line in enumerate(text.splitlines(),1):
        if ' -c ' not in line:
            continue
        try:
            argv=shlex.split(re.sub(r'^\[\s*\d+(?:\.\d+)?s?\]\s*','',line))
        except ValueError:
            continue
        at=next((j for j,arg in enumerate(argv) if xz['DRIVER'].fullmatch(Path(arg).name)),None)
        if at is None or '-c' not in argv[at+1:]:
            continue
        files=[a for a in argv[at+1:] if not a.startswith('-') and a.endswith('.c')]
        output=next((a for a in argv[at+1:] if a.endswith('.o')),'')
        roles=set()
        if 'liblzma_la-' in output or any(re.search(r'(^|/)liblzma/',a) for a in files):
            roles.add('liblzma')
        if re.search(r'(^|/)xz-[^/]+\.o$',output) or any(re.search(r'(^|/)xz/',a) for a in files):
            roles.add('xz')
        if len(roles)==1:
            commands.append(dict(line=i,component=next(iter(roles)),sources=files,
                                 argv=argv[at:],flags=xz['relevant'](argv[at:])))
    groups=Counter((r['component'],json.dumps(r['flags'],sort_keys=True)) for r in commands)
    if not commands:
        return dict(hold='exact OBS log found but its xz/liblzma compile argv are absent or unassigned')
    return dict(compile_argv_count=len(commands),groups=[
        dict(component=role,flags=json.loads(flags),commands=count)
        for (role,flags),count in groups.items()],examples=commands[:16])


def run(work,report):
    lane=prior_receipt()
    report['prior_debug_cus']=recorded_cu_names(lane)
    rpm_rows=rpm_source_receipts(lane,work)
    report['rpm_sources']=rpm_rows
    obs=OBS(work)
    report['osc_requests']=obs.receipts
    try:
        history=xml_rows(obs.api('xz-build-history.xml',BUILD+'/_history?limit=500'),'entry')
    except ERR:
        history=[]
    binding=bind_source(history,rpm_rows)
    report['source_binding']=binding
    digest=binding['srcmd5']
    try:
        revisions=xml_rows(obs.api('xz-source-history.xml',SOURCE+'/_history'),'revision')
        binding['source_history']=[r for r in revisions if r.get('srcmd5')==digest]
    except ERR as error:
        binding['source_history_hold']=str(error)
    try:
        listing=obs.api('xz-source-list.xml',SOURCE+'?rev='+digest)
        expected=file_md5(listing,'xz.spec')
        try:
            spec=obs.get('osc-cat-xz.spec','cat','-r',digest,PROJECT,'xz','xz.spec')
            verify_bytes(spec,expected,'xz.spec')
        except ERR:
            spec=obs.api('xz.spec',SOURCE+'/xz.spec?rev='+digest)
            verify_bytes(spec,expected,'xz.spec')
        report['spec']=dict(sha256=lib['sha'](spec),obs_md5=expected,lines=relevant_text(spec,'spec'))
    except ERR as error:
        report['spec']=dict(hold=str(error))
    try:
        start,end,basis=build_window(binding,rpm_rows)
        report['build_window']=dict(start=start,end=end,basis=basis)
        confhist=xml_rows(obs.api('project-meta-history.xml',PROJ+'/_history?meta=1'),'revision')
        revision=historical_config(confhist,start,end)
        listing=obs.api('historical-project-meta.xml',PROJ+'?meta=1&rev='+revision['rev'])
        expected=file_md5(listing,'_config')
        try:
            cfg=obs.get('osc-meta-prjconf.txt','meta','prjconf','-r',revision['rev'],PROJECT)
            verify_bytes(cfg,expected,'project _config')
        except ERR:
            cfg=obs.api('historical-prjconf.txt',f'/source/{PROJECT}/_config?rev='+revision['rev'])
            verify_bytes(cfg,expected,'project _config')
        lines=relevant_text(cfg,'config')
        report['project_config']=dict(revision=revision,sha256=lib['sha'](cfg),obs_md5=expected,
              basis='historical root project config as of the observed build window; inherited settings may be separate',
              lines=lines,arm_optflags_policy=optflags_policy(lines))
    except ERR as error:
        report['project_config']=dict(hold=str(error))
    try:
        raw=obs.api('xz-last-finished.log',BUILD+'/_log?last=1&nostream=1')
        report['recorded_argv']=log_argv(raw,digest)
    except ERR as error:
        report['recorded_argv']=dict(hold=str(error))
    report['status']='HOLD' if report['spec'].get('hold') or report['project_config'].get('hold') else 'SOURCE_CONFIG_BOUND'


def main():
    work=lib['work_directory']()
    report=dict(project=PROJECT,version_release=VERSREL,arch='armv7l',
                prior_receipt_sha256=PRIOR_SHA)
    try:
        run(work,report)
    except ERR as error:
        report.update(status='HOLD',hold=str(error)[:850])
    lib['packet']('XZ_165_SOURCE_FLAGS',report,work)
    return 2 if report['status']=='HOLD' else 0


if __name__=='__main__':
    raise SystemExit(main())
