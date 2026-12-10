"""Prepare and verify the isolated U1 TEST build.conf. Native workspace only."""
import argparse
import base64
import configparser
import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import shlex
import shutil
import subprocess
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlsplit
import xml.etree.ElementTree as ET
import zlib

TOP=Path('/home1/chengkai/vd-tree')
WS=TOP/'workspace/temp'
SRC=TOP/'src/TIZEN/MAIN/TIZENPROD_Prj/INT'
A_QB='37992109'
PRE=TOP/'config/TIZEN_KantSU2E_Clang_14452507.conf'
OLD=WS/'u1-20261210-122208/TIZEN_KantSU2E_Clang_build.conf'
TEMPLATE=TOP/'config/gbs_vd_llvm_11.16_qb37777148.conf'
CANON='TIZEN_KantSU2E_Clang_build.conf'
NEWNAME='TIZEN_KantSU2E_Clang_U1_build.conf'
DEPOT='//SHARED/[TizenBuild_Prj]/[INT]/buildconf/tizen/TEST/migration/10.0/TV/'
BASE='http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261113.1/'
BASEREPO=BASE+'repos/base/armv7l/packages/'
PRE_SHA='98690f234ec8b79c728ae624f3ea91b12e6db5d918c70cfacb277d798dc95e03'
LEGACY_SHA='3a518bc75e55fcd7198711a63225c0d5295b4e89044796e40a7bb4a8d557e4f4'
PATCH_SHA='6438b421b3db60672988c2dec0a533bb2271222441893e703856f4485595a95d'
MACRO_SHA='be0ea0c35c820d0e06694e1ee3a0a6b11f14315c6febc10c661b231945dbab79'
BASE_RPM_SHA='e77adc57c675bd3adc88b61e526a918811bb3bb0208fa5d3436d9c8166e28df3'
FORCE_RPM_SHA='f1159b50f626e21eeb1811d11095345e47ba68ccd20533d44b05585988ef2fec'
ARM_HEAVY=('ffmpeg','openssl','libjpeg-turbo','pixman','libvpx','zlib')
KBUILD=re.compile(r'\bkbuild\b|%kernel_module_package\b|/lib/modules/[^\n]*/build|\bKERNEL_SRC\b|\bKDIR\b|\bmake\b[^\n]*\s-C\s[^\n]*\bM\s*=|'
                  r'BuildRequires\s*:[^\n]*(?:kernel(?:-perf)?-(?:devel|headers)|tztv-kernel)',re.I)
ASM=re.compile(rb'\b(?:__asm__?|asm)\s*(?:(?:__)?volatile(?:__)?\s*)?\(.{0,900}?(?:\b(?:ldrex|strex|dmb|dsb|umull|smull|vld1|vst1|vmul|neon|aarch32|armv7)\b|__arm__)',re.I|re.S)
POSITIVE_OUTLINE=re.compile(rb'(?<![\w-])-moutline(?![\w-])|(?<![\w-])--?enable-machine-outliner(?![\w-])')
SKIP={'.git','.hg','.svn','.repo','.p4config','__pycache__','node_modules','build','BUILD-ROOTS'}
CALL='%{?clang_force_incompatible}'
STATES=('PASS','FAIL','HOLD','SKIP')
MAX_NET=24<<20

def sha(data): return hashlib.sha256(data).hexdigest()
def need(ok,why):
    if not ok:raise ValueError(why)
def defSpans(data,name):
    lines=data.splitlines(keepends=True)
    rx=re.compile(r'^\s*%(?:(?:define|global)\s+)?'+re.escape(name)+r'(?:\s|$)')
    rows=[]
    for i,l in enumerate(lines):
        if rx.match(l):
            j=i
            while lines[j].rstrip('\r\n').rstrip().endswith('\\'):
                j+=1
                need(j<len(lines),'unterminated macro: '+name)
            rows.append((i,j+1,lines[i:j+1]))
    return rows
def body(lines,name):
    prefix=r'^\s*%(?:(?:define|global)\s+)?'+re.escape(name)+r'\b\s*'
    s=re.sub(prefix,'',lines[0],count=1)+''.join(lines[1:])
    return noback(s)
def noback(s):
    return ' '.join(s.replace('\\\n',' ').replace('\\\r\n',' ').split())
def diff(before,after):
    return ''.join(difflib.unified_diff(before.splitlines(keepends=True),after.splitlines(keepends=True),
                fromfile='a/'+CANON,tofile='b/'+CANON,n=3))
def stats(p):
    l=p.splitlines()
    return [sum(x.startswith('+') and not x.startswith('+++') for x in l),
            sum(x.startswith('-') and not x.startswith('---') for x in l)]
def compose(before,legacy,base_macro):
    src=defSpans(before,'__spec_prep_pre')
    orig=defSpans(legacy,'__spec_prep_pre')
    br=defSpans(base_macro,'__spec_prep_pre')
    need(len(src)==len(br)==1 and len(orig)==2,'expected one original/Base and two legacy prep definitions')
    i,j,block=src[0]
    need(i+1==237,'preimage prep definition did not start on expected line 237')
    need(CALL not in ''.join(block) and CALL in ''.join(orig[0][2]),'unexpected Clang-force hook baseline')
    a=legacy.splitlines(keepends=True)
    x,y,_=orig[0]
    del a[x:y]
    merged=''.join(a)
    row=defSpans(merged,'__spec_prep_pre')
    need(len(row)==1 and row[0][2]==block,'unrelated prep change in legacy input')
    i,j,_=row[0]
    if block[-1].strip()=='%{nil}' and len(block)>1:
        ending='\r\n' if block[-1].endswith('\r\n') else '\n'
        a.insert(j-1,'  '+CALL+' '+chr(92)+ending)
    else:
        raise ValueError('unexpected exact prep terminator; preserve body and get PM review')
    new=''.join(a)
    prs=defSpans(new,'__spec_prep_pre')
    need(len(prs)==1,'duplicate prep hook in corrected config')
    prep=prs[0][2]
    need(len(prep)==len(block)+1 and prep[-2].strip()==CALL+' '+chr(92)
         and prep[:-2]+prep[-1:]==block and ''.join(prep).count(CALL)==1,
         'line-237 prep not preserved byte for byte with one insertion before the terminator')
    old_build=defSpans(before,'__spec_build_pre')
    new_build=defSpans(new,'__spec_build_pre')
    need(len(old_build)<=1 and len(old_build)==len(new_build) and [x[2] for x in old_build]==[x[2] for x in new_build],
         'build hook was added, redefined, or had ambiguous preimage')
    if old_build:
        need(CALL in ''.join(old_build[0][2]),'existing build.conf build hook masks Clang-force; PM review needed')
    delta=diff(before,new)
    need(stats(delta)==[6,2],'unexpected corrected hunk counts: '+str(stats(delta)))
    return new,delta,block,br[0][2],prep
def macro_blocks(conf):
    """Keep each Macros body and RPM precedence exactly as it appears in the file."""
    blocks=[]
    body_lines=None
    start=None
    for number,line in enumerate(conf.splitlines(keepends=True),1):
        marker=line.strip()
        if marker=='Macros:':
            need(body_lines is None,'nested Macros start at file line '+str(number))
            body_lines=[]
            start=number
        elif marker==':Macros':
            need(body_lines is not None,'Macros end without start at file line '+str(number))
            blocks.append((start,number,''.join(body_lines)))
            body_lines=None
        elif body_lines is not None:
            body_lines.append(line)
    need(body_lines is None,'unterminated Macros block')
    need(bool(blocks),'no GBS Macros blocks')
    names=re.compile(r'^\s*%(?:(?:define|global)\s+)?(__spec_prep_pre|clang_force_[A-Za-z0-9_]+)(?:\s|$)')
    definitions=[]
    ranges=[]
    for index,(start,end,content) in enumerate(blocks,1):
        ranges.append(dict(block=index,start_line=start,end_line=end))
        for line_number,line in enumerate(content.splitlines(),start+1):
            m=names.match(line)
            if m:
                definitions.append(dict(name=m[1],block=index,line=line_number))
    location=dict(block_count=len(blocks),blocks=ranges,definitions=definitions)
    need(any(row['name']=='__spec_prep_pre' for row in definitions),'effective prep is not inside any Macros block')
    return ''.join(b[2] for b in blocks),location

def onlymacros(conf):
    return macro_blocks(conf)[0]

def wrapper_table(macro_file,exempts,build_macro):
    def eval_cmd(t,*defs):
        args=['rpm','--macros','/usr/lib/rpm/macros:/usr/lib/rpm/macros.d/macros.*:'+str(macro_file)]
        for x in defs:args += ['--define',x]
        return subprocess.check_output(args+['--eval',t],text=True,timeout=20).strip()
    need(eval_cmd('%{lua:print("LUA_OK")}')=='LUA_OK','RPM Lua support unavailable')
    perf=next((n for n in exempts if n=='vdlinux-usb-modules-perf'),None)
    need(perf is not None and 'tztv-kernel' in exempts,'expected kernel/exempt probes missing')
    cases=(('normal','zlib','armv7l',0,'/usr/bin/clang-force-options -mthumb'),
           ('kernel','tztv-kernel','armv7l',0,'/usr/bin/clang-unforce-options'),
           ('exempt-perf',perf,'armv7l',0,'/usr/bin/clang-unforce-options'),
           ('other-arch','zlib','x86_64',0,'/usr/bin/clang-unforce-options'),
           ('disabled','zlib','armv7l',1,'/usr/bin/clang-unforce-options'))
    results=[]
    for case,n,c,disable,want in cases:
        out=eval_cmd('%{clang_force_incompatible}',f'name {n}',f'_target_cpu {c}',f'clang_force_disable {disable}')
        results.append(dict(case=case,name=n,arch=c,disabled=disable,selected=out,expected=want,ok=out==want))
    return results
def effective_prep_probe(macro_file):
    common=['rpm','--macros','/usr/lib/rpm/macros:/usr/lib/rpm/macros.d/macros.*:'+str(macro_file)]
    # Controlled tool names make this an expansion test, not a toolchain lookup or shell execution.
    controls=('___build_pre echo U1_PREP_PROBE_BUILD_PRE','__ar u1-probe-ar','__ranlib u1-probe-ranlib',
              '__cc u1-probe-cc','__cxx u1-probe-cxx','_target_cpu armv7l','clang_force_disable 0')
    expected_prefix=['echo U1_PREP_PROBE_BUILD_PRE',
                     'export AR=u1-probe-ar RANLIB=u1-probe-ranlib;',
                     'export CC=u1-probe-cc CXX=u1-probe-cxx;']
    results=[]
    for case,package,wrapper in (
        ('normal','zlib','/usr/bin/clang-force-options -mthumb'),
        ('exempt','tztv-kernel','/usr/bin/clang-unforce-options')):
        argv=common.copy()
        for d in (*controls,'name '+package):
            argv+=['--define',d]
        out=subprocess.check_output(argv+['--eval','%{__spec_prep_pre}'],text=True,timeout=20).strip()
        lines=[' '.join(l.split()) for l in out.splitlines() if l.strip()]
        results.append(dict(case=case,name=package,expansion=out,expected=expected_prefix+[wrapper],
                            ok=lines==expected_prefix+[wrapper]))
    return results

def srpm_source(srpm):
    s=srpm.removesuffix('.src.rpm').rsplit('-',2)
    return s[0] if len(s)==3 else ''

def product_url(raw):
    raw=raw.strip()
    u=urlsplit(raw)
    need(u.scheme=='http' and u.netloc=='repos.vd.sec.samsung.net' and bool(u.path)
         and u.path!='/' and not (u.query or u.fragment)
         and not re.search(r'[\s%\\]',raw) and '/..' not in u.path,
         'expected an HTTP Product publication URL on repos.vd.sec.samsung.net, without query or credentials')
    return raw.rstrip('/')+'/'

def a_xml_identity(blob):
    xml=ET.fromstring(blob)
    release=xml.findtext('id','').strip()
    job=xml.findtext('quickbuild','').strip()
    base=xml.findtext('base_repo','').strip()
    rev=xml.findtext('buildconf_version','').strip()
    need(bool(release) and bool(job),'publication build.xml is missing its release or job')
    need(base.rstrip('/')+'/'==BASE and rev.endswith(CANON+'@14452507'),
         'publication build.xml Base or config revision mismatch')
    return release,job,BASE,rev,xml.findtext('buildconf','').strip()

def primary_roster(helper,repo):
    raw=helper['fetch'](repo+'repodata/repomd.xml',2<<20)
    primary=ET.fromstring(raw).find("{*}data[@type='primary']")
    need(primary is not None,'no primary entry')
    href=primary.find('{*}location').get('href')
    url=urljoin(repo,href)
    need(url.startswith(repo+'repodata/'),'primary location outside the selected repository')
    payload=helper['fetch'](url,MAX_NET)
    check=primary.find('{*}checksum')
    algorithm=check.get('type')
    need(hashlib.new('sha1' if algorithm=='sha' else algorithm,payload).hexdigest()==check.text.strip(),
         'primary metadata checksum mismatch')
    root=ET.fromstring(helper['decompress'](payload,128<<20))
    rows={}
    for node in root:
        if node.findtext('{*}arch') not in ('armv7l','noarch'):
            continue
        v=node.find('{*}version')
        item=dict(name=node.findtext('{*}name',''),arch=node.findtext('{*}arch',''),
             epoch=v.get('epoch','0'),version=v.get('ver',''),release=v.get('rel',''),
             srpm=node.findtext('{*}format/{*}sourcerpm',''),sha256=node.findtext('{*}checksum',''),
             repository=repo)
        need(all(item[k] for k in ('name','version','release')),'incomplete binary NEVRA in Primary metadata')
        key=tuple(item[k] for k in ('name','arch','epoch','version','release'))
        need(key not in rows or rows[key]==item,'conflicting publications for the same binary NEVRA')
        rows[key]=item
    need(bool(rows),'no armv7l/noarch rows in Primary metadata')
    meta=dict(repo=repo,repomd_sha256=sha(raw),primary_sha256=sha(payload),rows=len(rows))
    return list(rows.values()),meta

def merge_a_roster(product,base):
    # Apply the same Product-before-Base order used in the generated GBS profile.
    # Retain all versions in the selected repository for full source/exempt coverage.
    product_keys={(r['name'],r['arch']) for r in product}
    return product+[r for r in base if (r['name'],r['arch']) not in product_keys]

def check_published_conf(helper,url,token):
    if not token:
        return dict(status='UNAVAILABLE',reason='build.xml did not advertise a published build.conf')
    need(bool(re.fullmatch(r'[0-9a-f]+-build[.]conf',token)),'unexpected published build.conf reference')
    location=url+'builddata/'+token
    try:
        blob=helper['fetch'](location,3<<20)
    except (HTTPError,URLError,TimeoutError,ConnectionError) as exc:
        return dict(status='UNAVAILABLE',url=location,reason=str(exc)[:220])
    return dict(status='MATCH' if sha(blob)==PRE_SHA else 'MISMATCH',url=location,sha256=sha(blob))

def a_identity(helper,work,product):
    xml_url=product+'builddata/build.xml'
    meta=dict(qb=A_QB,build_xml_url=xml_url,product=product,ordered_primary=[])
    try:
        blob=helper['fetch'](xml_url,2<<20)
    except (OSError,ValueError,subprocess.SubprocessError) as err:
        meta['hold']='cannot read the supplied Product build.xml: '+str(err)[:250]
        return meta,None,None
    meta['build_xml_sha256']=sha(blob)
    try:
        release,job,base,rev,token=a_xml_identity(blob)
    except (ValueError,ET.ParseError) as err:
        meta['failure']=str(err)
        return meta,None,None
    meta.update(release=release,job=job,base=base,buildconf_version=rev)
    groups=[]
    # This order is also enforced by stage_config when building the GBS profile.
    for label,repo in (('Product',product+'repos/product/armv7l/packages/'),
                       ('Base',base+'repos/base/armv7l/packages/')):
        try:
            rows,received=primary_roster(helper,repo)
            meta['ordered_primary'].append(dict(role=label,**received))
            groups.append(rows)
        except (OSError,ValueError,ET.ParseError,AttributeError,KeyError,subprocess.SubprocessError) as err:
            meta['ordered_primary'].append(dict(role=label,repo=repo,hold=str(err)[:350]))
            groups.append(None)
    if any(g is None for g in groups):
        return meta,None,None
    product_rows,base_rows=groups
    need(len(product_rows)>500,'A′ Product roster is incomplete')
    # The local preimage and in-place composition are independent mandatory checks.
    meta['published_buildconf']=check_published_conf(helper,product,token)
    merged=merge_a_roster(product_rows,base_rows)
    meta['merged_rows']=len(merged)
    (work/'A-prime-build.xml').write_bytes(blob)
    (work/'A-prime-resolved-roster.json').write_text(json.dumps(merged,indent=2)+'\n')
    meta['merged_roster_sha256']=sha((work/'A-prime-resolved-roster.json').read_bytes())
    return meta,product_rows,merged

def fetch_base(xz,work):
    raw=xz['fetch'](BASEREPO+'repodata/repomd.xml',2<<20)
    node=ET.fromstring(raw).find("{*}data[@type='primary']")
    location=urljoin(BASEREPO,node.find('{*}location').get('href'))
    need(location.startswith(BASEREPO+'repodata/'),'Base metadata path escaped')
    b=xz['fetch'](location,MAX_NET)
    c=node.find('{*}checksum')
    algo=c.get('type')
    need(hashlib.new('sha1' if algo=='sha' else algo,b).hexdigest()==c.text.strip(),'Base primary digest mismatch')
    ps=ET.fromstring(xz['decompress'](b,128<<20))
    rows={}
    for name,ver,rel,expected in (('gcc-warning-build-env','14.2.0','4.1',BASE_RPM_SHA),
                                  ('clang-force-options','1.0.0','1.1',FORCE_RPM_SHA)):
        entries=[p for p in ps if p.findtext('{*}name')==name and p.findtext('{*}arch')=='armv7l']
        ids={(p.find('{*}version').get('epoch','0'),p.find('{*}version').get('ver'),
              p.find('{*}version').get('rel'),p.findtext('{*}checksum')) for p in entries}
        need(ids=={('0',ver,rel,expected)},'unexpected eligible Base version(s) for '+name+': '+str(ids)[:500])
        link=urljoin(BASEREPO,entries[0].find('{*}location').get('href'))
        need(link.startswith(BASEREPO),'unexpected Base package path')
        blob=xz['fetch'](link,MAX_NET)
        need(sha(blob)==expected,'Base RPM digest mismatch: '+name)
        rows[name]=dict(epoch='0',version=ver,release=rel,arch='armv7l',sha256=expected,url=link)
        if name=='gcc-warning-build-env':
            cpio=subprocess.run(['rpm2cpio','-'],input=blob,capture_output=True,timeout=25,check=True).stdout
            found=[v for n,v in xz['cpio'](cpio) if n.rsplit('/',1)[-1]=='macros.gcc_warning_force']
            need(len(found)==1 and sha(found[0])==MACRO_SHA,'unexpected macro payload from Base RPM')
            macro=found[0]
    (work/'macros.gcc_warning_force').write_bytes(macro)
    return macro.decode(),rows
def names_file(path,text):
    n=re.search(r'(?mi)^\s*Name:\s+([A-Za-z0-9_.+~-]+)\s*$',text)
    return n[1] if n else path.stem
def source_index(roster_rows):
    need(SRC.is_dir(),'A product source spec tree is unavailable')
    binaries={r['name'] for r in roster_rows}
    packages={srpm_source(r['srpm']) for r in roster_rows}
    packages.discard('')
    specs={}; kernel=[]; problems=[]; scanned=0
    for prefix,dirs,files in os.walk(SRC,followlinks=False):
        here=Path(prefix)
        dirs[:]=[d for d in dirs if d not in SKIP and not d.startswith('.') and not (here/d).is_symlink()]
        for f in files:
            if not f.endswith('.spec'):continue
            p=here/f
            if p.is_symlink():problems.append(str(p));continue
            scanned+=1
            if p.stat().st_size>2<<20:problems.append(str(p));continue
            raw=p.read_text(errors='replace')
            name=names_file(p,raw)
            unwrapped=raw.replace(chr(92)+'\n',' ')
            matches=[l.strip()[:210] for l in unwrapped.splitlines() if not l.lstrip().startswith('#') and KBUILD.search(l)]
            if matches:
                kernel.append(dict(name=name,path=str(p.relative_to(SRC)),evidence=matches[:6]))
            if name in packages|binaries or p.stem in packages:
                specs.setdefault(name,[]).append(p)
    by_path={p.stem for group in specs.values() for p in group}
    unresolved=sorted(packages-set(specs)-by_path)
    return specs,kernel,unresolved,scanned,problems,packages|binaries
def spec_sources(p):
    # A source root holds packaging/ or the direct source spec, not the Product tree.
    q=p.parent.parent if p.parent.name=='packaging' else p.parent
    need(q.is_relative_to(SRC) and q!=SRC and q!=SRC.parent,'ambiguous package source root')
    return q
def src_has_arm_asm(root):
    count=0; used=0
    for p,ds,fs in os.walk(root,followlinks=False):
        d=Path(p);ds[:]=[s for s in ds if s not in SKIP and not s.startswith('.') and not (d/s).is_symlink()]
        for f in fs:
            q=d/f
            if q.suffix not in ('.c','.h','.cc','.cpp','.s','.S') or q.is_symlink():continue
            sz=q.stat().st_size
            if sz>4<<20:continue
            count+=1; used+=sz
            if count>3000 or used>48<<20:return None
            if ASM.search(q.read_bytes()):return str(q.relative_to(root))
    return False
def choose(specs,kernel,prod):
    plan={}; problems=[]; asm_hits={}
    def add(tag,aliases,expected,required=True):
        candidates=sorted({p for n in aliases for p in specs.get(n,())})
        if len(candidates)!=1:
            if required:problems.append(dict(case=tag,aliases=list(aliases),candidates=[str(x) for x in candidates[:10]]))
        else:plan[tag]=(candidates[0],expected)
    for opts in (('expat',),('libxml2',),('libpng',)):
        if len(specs.get(opts[0],()))==1:
            add('normal',opts,'Thumb');break
    else:problems.append(dict(case='normal',reason='none of expat, libxml2, libpng resolves uniquely'))
    prep_candidates=[]
    for label in ('bluetooth-frwk','bluetooth-frwk-service'):
        for p in specs.get(label,()):
            chunks=re.split(r'(?mi)^%prep(?:\s|$)',p.read_text(errors='replace'),maxsplit=1)
            if len(chunks)==2:
                phase=re.split(r'(?mi)^%(?:build|install|check)(?:\s|$)',chunks[1],maxsplit=1)[0]
                if re.search(r'\b(?:make|gcc|clang|cmake|ninja)\b|%make_build',phase):prep_candidates.append(p)
    if len(set(prep_candidates))==1:plan['prep-compiling']=(prep_candidates[0],'Thumb')
    else:problems.append(dict(case='prep-compiling',reason='need one observed compiling %prep spec',candidates=[str(x) for x in prep_candidates]))
    add('tv-viewer',('org.tizen.tv-viewer',),'Thumb')
    for n in ('vdlinux-usb-modules-perf','vdlinux-usb-modules','ecryptfs-perf','acm-modules-perf'):
        if len(specs.get(n,()))==1:
            add('exempt', (n,), 'ARM');break
    else:problems.append(dict(case='exempt',reason='need one allowlisted module source spec'))
    for n in ARM_HEAVY:
        add(n,(n,),'Thumb',n in prod)
    selected={p for p,_ in plan.values()}
    uncertain=[]
    # Limit reading each source project, but do not silently turn capped scans into coverage.
    for name,c in sorted(specs.items()):
        if len(c)!=1 or c[0] in selected:continue
        p=c[0]
        h=src_has_arm_asm(spec_sources(p))
        if h is None:uncertain.append(name)
        if h:
            asm_hits[name]=h
            plan['asm-'+name]=(p,'Thumb')
    if uncertain:problems.append(dict(case='asm scan coverage',capped_packages=uncertain))
    return plan,problems,asm_hits

def stage_config(a_url,work):
    seed=TEMPLATE.read_text()
    c=configparser.ConfigParser(interpolation=None)
    c.read_string(seed)
    general=c['general']
    profile=general['profile']
    names=[r.strip() for r in c[profile]['repos'].split(',')]
    need(len(names)==2,'GBS profile must have Product and Base only')
    need(c[names[1]]['url'].rstrip('/')+'/'==BASE,'GBS Base differs')
    c[names[0]]['url']=a_url
    for name in c.sections():
        for key in ('buildroot','tmpdir'):
            if key in c[name]:c[name][key]=str(work/'gbs-root')
    c['general']['buildroot']=str(work/'gbs-root')
    p=work/'gbs-u1.conf'
    with p.open('w') as f:c.write(f)
    return p
def stage_project(p,folder):
    src=spec_sources(p)
    project=folder/'src'
    need(not project.exists(),'private source destination already exists')
    need(shutil.disk_usage(folder).free>=50<<30,'less than 50 GiB free for one isolated GBS root')
    shutil.copytree(src,project,symlinks=True,ignore=shutil.ignore_patterns('.git','.hg','.svn','node_modules'))
    # Refuse a source link that leaves the bounded private copy, including copied links to the real checkout.
    for r,ds,fs in os.walk(project,followlinks=False):
        for n in ds+fs:
            q=Path(r)/n
            if q.is_symlink():need(q.resolve().is_relative_to(project),'external source symlink: '+q.name)
    git=['git','-c','core.hooksPath=/dev/null']
    subprocess.run(git+['init','-q'],cwd=project,check=True,timeout=25)
    subprocess.run(git+['add','-A','--','.'],cwd=project,check=True,timeout=90)
    subprocess.run(git+['-c','user.name=PM U1 fixture','-c','user.email=fixture@invalid',
        '-c','commit.gpgsign=false','commit','-qm','Private U1 GBS source fixture'],cwd=project,check=True,timeout=120)
    commit=subprocess.check_output(git+['rev-parse','HEAD'],cwd=project,text=True).strip()
    return project,commit
def isa(path):
    data=path.open('rb').read(20)
    if len(data)<20 or data[:4]!=b'\x7fELF':return None
    order={1:'little',2:'big'}.get(data[5])
    if not order or int.from_bytes(data[18:20],order)!=40:return None
    proto=subprocess.check_output(['readelf','-sW',str(path)],timeout=12,text=True,errors='replace')
    tags=set(re.findall(r'(?m)\$([at])(?:[.\s]|$)',proto))
    if tags=={'a'}:return 'ARM'
    if tags=={'t'}:return 'Thumb'
    if tags=={'a','t'}:return 'Mixed'
    attrs=subprocess.check_output(['readelf','-AW',str(path)],timeout=12,text=True,errors='replace')
    sections=subprocess.check_output(['readelf','-SW',str(path)],timeout=12,text=True,errors='replace')
    has_code=any(int(re.split(r'\s+',l.strip())[-6],16)>0
                 for l in sections.splitlines() if re.search(r'\bAX\b',l)
                 and len(l.split())>=10 and re.fullmatch(r'[a-fA-F0-9]+',l.split()[-6]))
    return 'Unknown-code' if has_code or ('Tag_ARM_ISA_use:' in attrs and 'AX' in sections) else 'Data-only'
def build_case(tag,p,expect,work,url,conf,expires):
    need(time.monotonic()<expires,'verification build budget exhausted')
    folder=work/('case-'+tag)
    folder.mkdir()
    cfg=stage_config(url,folder)
    project,src_commit=stage_project(p,folder)
    log=folder/'gbs.log'
    root=folder/'gbs-root'
    cpu=min(os.sched_getaffinity(0))
    args=['nice','-n','15','taskset','-c',str(cpu),'gbs','-c',str(cfg),'build','-A','armv7l',
          '-B',str(root),'-D',str(conf),'--threads','1','--spec',p.name]
    remaining=min(2550,int(expires-time.monotonic()))
    need(remaining>0,'verification build budget exhausted')
    # No direct sudo; the already approved GBS workflow owns any needed privilege.
    with log.open('wb') as f:
        b=subprocess.run(args,cwd=project,stdout=f,stderr=subprocess.STDOUT,timeout=remaining)
    candidates=[log]
    output_root=root/'local/BUILD-ROOTS'
    product_dirs=[p for p in output_root.glob('scratch.armv7l.*/home/abuild/rpmbuild/BUILD') if p.is_dir()]
    objects=[]
    for q in product_dirs:
        for p in q.rglob('*.o'):
            if not p.is_file() or p.is_symlink() or not p.resolve().is_relative_to(root):continue
            mode=isa(p)
            if mode:objects.append(dict(path=str(p.relative_to(root)),isa=mode))
    for p in (root/'local/repos').rglob('log.txt'):
        if p.is_file() and p.resolve().is_relative_to(root):
            candidates.append(p)
    argv=[]; outline=[]; seen_src=set(); compiled=set(); digests={}; link_args=0; opaque_responses=0
    driver=re.compile(rb'(?:^|[ /])(?:[\w.-]+-)?(?:clang(?:\+\+)?|gcc|g\+\+|cc)(?:-[0-9.]+)?(?: |$)')
    out_arg=re.compile(rb"(?:^|\s)-o\s+[\x22\x27]?([^\s\x22\x27]+)")
    for f in candidates[:36]:
        if f.stat().st_size>96<<20:continue
        raw=f.read_bytes()
        digests[str(f.relative_to(folder))]=sha(raw)
        for line in raw.splitlines():
            if POSITIVE_OUTLINE.search(line):outline.append(line[-400:].decode(errors='replace'))
            if driver.search(line) and b'conftest.' not in line:
                if re.search(rb'(?:^|\s)@[^\s]+',line):opaque_responses+=1
                o=out_arg.search(line)
                if b' -c ' in line and o:
                    seen_src.add(sha(line))
                    compiled.add(Path(o[1].decode(errors='replace')).name)
                elif o and b' -E ' not in line and b' -S ' not in line:
                    link_args+=1
                if len(argv)<20:argv.append(line[-440:].decode(errors='replace'))
    cfg_opts={}
    for scratch in output_root.glob('scratch.armv7l.*'):
        for suffix in ('usr/bin/clang.cfg','usr/bin/clang++.cfg'):
            path=scratch/suffix
            if path.is_file():
                buf=path.read_bytes()
                cfg_opts[suffix]=dict(sha256=sha(buf),thumb=bool(re.search(rb'(?m)^\s*-mthumb\s*$',buf)))
                if POSITIVE_OUTLINE.search(buf):outline.append(suffix+' contains an outline flag')
    obj_names=[Path(o['path']).name for o in objects if o['isa']!='Data-only']
    unknown_argv=sorted(set(obj_names)-compiled)
    duplicate_objects=len(obj_names)-len(set(obj_names))
    packaged_elf=False
    for buildroot in output_root.glob('scratch.armv7l.*/home/abuild/rpmbuild/BUILDROOT'):
        for o in buildroot.rglob('*'):
            if not o.is_file() or o.is_symlink():continue
            with o.open('rb') as f: header=f.read(20)
            if header.startswith(b'\x7fELF') and len(header)>=20 and header[5]==1 and int.from_bytes(header[16:18],'little') in (2,3) and int.from_bytes(header[18:20],'little')==40:
                packaged_elf=True
                break
    counts={k:sum(o['isa']==k for o in objects) for k in sorted({o['isa'] for o in objects})}
    # A missing retained .o roster or silent build log is a coverage hold, not an ISA pass.
    good=counts.get(expect,0)
    mismatch=sum(v for k,v in counts.items() if k in {'ARM','Thumb','Mixed'}-{expect})
    (folder/'objects.json').write_text(json.dumps(objects,indent=2)+'\n')
    out=dict(case=tag,source_fixture_git=src_commit,build_exit=b.returncode,expected=expect,object_counts=counts,
             compile_line_count=len(seen_src),link_line_count=link_args,opaque_response_args=opaque_responses,
             objects_without_matching_compile_argv=unknown_argv,ambiguous_object_basenames=duplicate_objects,
             packaged_arm_elf=packaged_elf,driver_configs=cfg_opts,
             explicit_outline_hits=outline[:15],argv_excerpt=argv,log_hashes=digests)
    if b.returncode or mismatch or outline:
        out.update(status='FAIL',next='Inspect exact failing compiler/object and choose a reviewed package exemption or clang_force_disable only if supported.')
    elif (not good or counts.get('Unknown-code') or not argv or unknown_argv or opaque_responses
          or duplicate_objects or (packaged_elf and not link_args)):
        out.update(status='HOLD',next='Missing object or effective argv coverage; use a verbose isolated rebuild with captured response files.')
    else:out.update(status='PASS',scope='retained target objects and visible argv/config; evidence attached')
    return out

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--product-url',required=True,type=product_url)
    p.add_argument('--legacy-patch',type=Path,required=True)
    p.add_argument('--repo-helper',type=Path,required=True)
    p.add_argument('--work',type=Path,required=True)
    p.add_argument('--build-budget-seconds',type=int,default=10800)
    a=p.parse_args()
    w=a.work.resolve(strict=True)
    need(w.parent==WS and w.name.startswith('pm-u1-audit.'),'new private workspace directory required')
    need(a.legacy_patch.resolve().parent==w and a.repo_helper.resolve().parent==w,'helper paths must remain private')
    out=[]; details={}; config=None; corrected=None; delta=None
    def note(k,status,why):
        out.append(dict(check=k,status=status,detail=why))
        if len(out)<=250:
            print('|',k,'|',status,'|',str(why).replace('|','/')[:650],'|',flush=True)
        elif len(out)==251:
            print('| Remaining checks | see packet | Full table is in u1-verification.json |',flush=True)
    print('| Check | Status | Evidence |\n| --- | --- | --- |',flush=True)
    cutoff=time.monotonic()+a.build_budget_seconds
    try:
        raw=PRE.read_bytes()
        need(sha(raw)==PRE_SHA,'original line-237 build.conf preimage digest mismatch')
        pt=a.legacy_patch.read_bytes()
        need(sha(pt)==PATCH_SHA and stats(pt.decode())==[10,2],'legacy patch SHA or hunk counts disagree')
        old=OLD.read_bytes()
        need(sha(old)==LEGACY_SHA,'operator legacy copy SHA-256 differs from restored file')
        private=w/CANON;private.write_bytes(raw)
        for opts in (['--dry-run'],[]):
            subprocess.run(['patch','--batch','--fuzz=0','-p1',*opts,'-i',str(a.legacy_patch)],
                     cwd=w,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=20,check=True)
        need(private.read_bytes()==old,'operator legacy patched file is not the exact approved 10+/2− output')
        note('1a. Original and legacy exact file','PASS',dict(preimage=sha(raw),operator_legacy_sha256=sha(old),legacy_changed=[10,2]))
    except (ValueError,OSError,subprocess.SubprocessError) as exc:
        note('1a. Original and legacy exact file','FAIL',str(exc)); raw=old=None
    xz=runpy.run_path(str(a.repo_helper))
    try:
        base_macro,base_pkgs=fetch_base(xz,w)
        effective=defSpans(base_macro,'__spec_build_pre')
        need(len(effective)==1 and CALL in ''.join(effective[0][2]),'Base effective build hook missing Clang-force')
        details['base_rpms']=base_pkgs
        note('4. Base wrapper availability','PASS',base_pkgs['clang-force-options'])
    except (ValueError,OSError,AttributeError,subprocess.SubprocessError,ET.ParseError) as exc:
        base_macro=None
        note('4. Base wrapper availability','FAIL',str(exc))
    if raw and base_macro:
        try:
            preline=defSpans(raw.decode(),'__spec_prep_pre')
            baselines=defSpans(base_macro,'__spec_prep_pre')
            for name,src in (('ORIGINAL_PREP',preline),('BASE_PREP',baselines)):
                if len(src)==1:
                    print(name,'start_line',src[0][0]+1,flush=True)
                    print(''.join(src[0][2]),end='',flush=True)
            corrected,delta,orig,basep,prep=compose(raw.decode(),old.decode(),base_macro)
            print('CORRECTED_PREP\n'+''.join(prep),end='',flush=True)
            config=w/NEWNAME
            config.write_bytes(corrected.encode())
            (w/'U1-in-place.patch').write_text(delta)
            details['config_sha256']=sha(config.read_bytes()); details['diff_counts']=stats(delta)
            note('1b. Corrected in-place hook','PASS',dict(sha256=details['config_sha256'],diff_counts=stats(delta),
                old_hook_line=preline[0][0]+1,one_definition=True,build_hook_unchanged=True,
                effective_hook_preserved=True,insertion=CALL))
        except (ValueError,OSError) as exc:note('1b. Corrected in-place hook','FAIL',str(exc))
    else:note('1b. Corrected in-place hook','HOLD','exact input and Base macro required')
    excludes=[]
    if config:
        try:
            macro,locations=macro_blocks(corrected)
            details['rpm_macros_blocks']=locations
            print('U1_MACROS_BLOCKS',json.dumps(locations,separators=(',',':')),flush=True)
            lst,=defSpans(macro,'clang_force_incompatible_pkgs')
            excludes=body(lst[2],'clang_force_incompatible_pkgs').split()
            need(excludes and len(excludes)==len(set(excludes)), 'empty or duplicate exempt list')
            mf=w/'u1-effective.macros'; mf.write_text(base_macro+'\n'+macro)
            probes=wrapper_table(mf,excludes,base_macro)
            details['rpm_eval']=probes
            for v in probes:note('2. rpm --eval '+v['case'],'PASS' if v['ok'] else 'FAIL',v['selected'])
            effective=effective_prep_probe(mf)
            details['rpm_eval_effective_prep']=effective
            for row in effective:
                print('EFFECTIVE_PREP_RPM_EVAL',row['case'],row['name'],flush=True)
                print(row['expansion'],flush=True)
                note('2b. rpm --eval effective prep '+row['case'],'PASS' if row['ok'] else 'FAIL',
                     'build-pre, both exports and wrapper retained in order' if row['ok'] else 'effective prep output differs')
        except (ValueError,OSError,subprocess.SubprocessError) as exc:note('2. rpm --eval','FAIL',str(exc))
    try:
        meta,product_rows,rows=a_identity(xz,w,a.product_url)
        details['a_publication']=meta
        aurl=meta['product']
        details['a_product_url']=aurl
        print('U1_PRODUCT_IDENTITY',json.dumps({k:meta[k] for k in
              ('product','release','job','build_xml_sha256','base','buildconf_version') if k in meta},
              separators=(',',':')),flush=True)
        if rows is None:
            note('3a. A′ publication and ordered roster','FAIL' if 'failure' in meta else 'HOLD',
                 meta.get('failure') or meta.get('hold') or meta['ordered_primary'])
            raise ValueError('validated Product build.xml and readable Product and Base Primary metadata required')
        check=meta['published_buildconf']
        note('3a. A′ publication and ordered roster','FAIL' if check['status']=='MISMATCH' else 'PASS',
             dict(published_buildconf=check,rows=len(rows),ordered_primary=meta['ordered_primary']))
        need('gbs' in {n for n in ('gbs',) if shutil.which(n)},'gbs not installed')
        specs,kernel,unresolved,scanned,problems,prod=source_index(rows)
        # Preserve the previous completeness rule for A Product sources under TIZENPROD.
        # Base-only names are still available to the scan and GBS matrix, but the Product tree
        # is not the checkout of the entire Base distro.
        product_sources={srpm_source(r['srpm']) for r in product_rows if r['srpm']}
        unresolved_base=sorted(set(unresolved)-product_sources)
        unresolved=[n for n in unresolved if n in product_sources]
        eligible={v['name'] for v in kernel}
        gaps=sorted(eligible-set(excludes)) if excludes else sorted(eligible)
        details['exempt_scan']=dict(spec_count=scanned,missing_allowlist=gaps,kernel_candidates=kernel,
            unmatched_a_source_count=len(unresolved),unmatched_a_sources=unresolved,
            base_only_sources_without_product_tree_spec=unresolved_base,unreadable=problems)
        products={n:v for n,v in details.get('base_rpms',{}).items()}
        conflicts=[r for r in product_rows if r['name'] in products and
            (r.get('sha256')!=products[r['name']]['sha256'] or (r.get('epoch'),r.get('version'),r.get('release'))!= tuple(products[r['name']][k] for k in ('epoch','version','release')))]
        note('4. A′ Product cannot shadow Base wrapper','FAIL' if conflicts else 'PASS',
             dict(conflicts=conflicts[:10],base_release='20261113.1'))
        note('3. Kernel/exempt completeness','FAIL' if gaps else 'HOLD' if unresolved or problems else 'PASS',
             dict(kernel_candidates=len(eligible),not_exempt=gaps[:25],missing_spec_count=len(unresolved),specs=scanned,
                  next='Confirm each candidate builds kernel objects, add missing confirmed names to the exempt list, and rerun.' if gaps else None))
    except (OSError,ValueError,ET.ParseError) as exc:
        specs=None; gaps=[]; note('3. Kernel/exempt completeness','HOLD',str(exc))
    if config and specs and all(x['status']!='FAIL' for x in out if not x['check'].startswith('3.')):
        plan,holds,asm=choose(specs,kernel,prod)
        details['build_matrix']=dict(plan={k:str(v[0]) for k,v in plan.items()},extra_arm_asm_candidates=asm,holds=holds)
        if holds:note('5. Package matrix coverage','HOLD',holds[:13])
        if not plan:note('5. Local GBS matrix','HOLD','no complete pinned package cases')
        for tag,(spec,expected) in plan.items():
            if names_file(spec,spec.read_text(errors='replace')) in gaps:
                note('5. GBS '+tag,'HOLD','package is a kernel candidate not in the exemption list'); continue
            try:r=build_case(tag,spec,expected,w,aurl,config,cutoff)
            except (ValueError,OSError,subprocess.SubprocessError) as exc:r=dict(case=tag,status='HOLD',reason=str(exc))
            details.setdefault('gb_results',[]).append(r)
            status=r['status']
            note('5. GBS '+tag,status,
                 {k:v for k,v in r.items() if k not in ('argv_excerpt','log_hashes')})
    else:
        note('5. Local GBS matrix','HOLD','fix earlier file, wrapper, Base or exempt gate failure first')
    mandatory=['1a.','1b.','2. rpm','2b. rpm','3a.','3.','4. Base','4. A′ Product','5. GBS']
    ready=bool(config) and all(x['status']=='PASS' for x in out) and all(any(x['check'].startswith(k) for x in out) for k in mandatory)
    result=dict(destination=DEPOT+NEWNAME,clone_qb=A_QB,clone_product=a.product_url,hq_ready=ready,checks=out,details=details,
                reason='All verification rows passed, subject to PM review. No HQ submission.' if ready else 'Hold for missing or failed evidence. No HQ submission.',
                config_packet=base64.b64encode(zlib.compress(config.read_bytes(),9)).decode() if config else None,
                corrected_diff=delta)
    (w/'u1-verification.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    if ready:
        lines=['# Draft HQ request · U1 isolated test profile', '', 'Destination: '+result['destination'],
               'Patched file SHA-256: '+details['config_sha256'], '',
               'Clone source: Official A′ QB '+A_QB+' rebuild ('+details['a_publication']['release']+'), Base 20261113.1.',
               'Product: '+a.product_url, '',
               'Purpose: test-only build.conf for one QB. The production/shared file is unchanged. '
               'This profile adds Thumb-2 forcing for compatible armv7l userspace and leaves the existing hooks '
               'and exemptions intact. No tv-viewer spec change or outlining.', '',
               'Attach '+NEWNAME+', U1-in-place.patch, and u1-verification.json.', '',
               '| Check | Status | Evidence |', '| --- | --- | --- |']
        lines.extend('| '+z['check']+' | '+z['status']+' | '+str(z['detail']).replace('|','/')+' |' for z in out)
        (w/'hq-request-draft.md').write_text('\n'.join(lines)+'\n')
    packet=base64.b64encode(zlib.compress(json.dumps(result,ensure_ascii=False).encode(),9)).decode()
    # Full local files are kept. Send one compact all-state receipt, plus the exact corrected file when it fits.
    if len(packet)>15000:
        brief=dict(result,details={k:v for k,v in details.items() if k in ('config_sha256','diff_counts','rpm_eval','rpm_eval_effective_prep','rpm_macros_blocks','a_product_url','a_publication')})
        brief['checks']=[dict(check=x['check'],status=x['status'],detail=str(x['detail'])[:280]) for x in result['checks']]
        packet=base64.b64encode(zlib.compress(json.dumps(brief,ensure_ascii=False).encode(),9)).decode()
    if len(packet)>15000:
        brief.pop('config_packet',None)
        brief.pop('corrected_diff',None)
        packet=base64.b64encode(zlib.compress(json.dumps(brief,ensure_ascii=False).encode(),9)).decode()
    if len(packet)>15000:
        brief['checks']=[dict(check=x['check'],status=x['status']) for x in result['checks']]
        packet=base64.b64encode(zlib.compress(json.dumps(brief,ensure_ascii=False).encode(),9)).decode()
    print('U1_VERIFICATION_ZLIB_B64',sha(packet.encode()),packet)
    print('NATIVE_WORKDIR',w)
    print('HQ_STATUS', 'PASS_PENDING_PM_REVIEW' if ready else 'HOLD', '· No submission')
if __name__=='__main__':
    main()
