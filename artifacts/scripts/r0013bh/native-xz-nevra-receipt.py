"""Read-only, in-memory package/build evidence for exact G, A′, and C′ products."""
import argparse
import base64
import bz2
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import tarfile
import textwrap
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, ProxyHandler
import xml.etree.ElementTree as ET
import zlib

HOST='repos.vd.sec.samsung.net'
ROOT='http://'+HOST+'/'
PREFIX='TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_'
LANES=(
    ('37564293','20261113.1','20260919.1','products/tv/development/DO_NOT_DELETE/',None),
    ('37992109','20261207.1','20261113.1','priv/168.219.236.63:81/PRV/builds/b630/19558630/artifacts/','19558630'),
    ('37992127','20261207.4','20261118.1','priv/168.219.242.197:81/PRV/builds/b035/19564035/artifacts/','19564035'),
)
OPT=re.compile(r'configure|cmake|CFLAGS|CXXFLAGS|CPPFLAGS|LDFLAGS|CMAKE_.*FLAGS|\b(?:CC|CXX)=|HAVE_.*(?:ASM|CRC|CLMUL)|'
               r'__GNUC__|__clang__|crc(?:32|64)|crcclmul|aarch64|arm64|asm[_=-]|(?:disable|enable)[-_](?:asm|clmul|check)|'
               r'\b(?:clang|gcc)(?:[+-][0-9+.]+)?\s',re.I)
UPSTREAM=re.compile(r'(^|/)(configure\.ac|CMakeLists\.txt|common_w32res\.h|crc[0-9].*\.[chS]|crc.*clmul.*\.[chS]|.*_arm.*\.[chS])$',re.I)
NSM='{http://linux.duke.edu/metadata/repo}'
NSC='{http://linux.duke.edu/metadata/common}'
NSR='{http://linux.duke.edu/metadata/rpm}'
CONF_PIN='98690f234ec8b79c728ae624f3ea91b12e6db5d918c70cfacb277d798dc95e03'
GCC_CONF_PIN='5e78db500271042c3d3d58c5f6933e6ef8365aaf1a039af45b9259bdbba20ba0'
DEADLINE=time.monotonic()+345
CONF_LOCAL=Path('/home1/chengkai/vd-tree/config/TIZEN_KantSU2E_Clang_14452507.conf')
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kw):
        raise ValueError('repository redirect refused')
OPEN=build_opener(ProxyHandler({}),NoRedirect())
def sha(b):
    return hashlib.sha256(b).hexdigest()
def fetch(url,n):
    p=urlsplit(url)
    if p.scheme!='http' or p.netloc!=HOST or p.username or p.query or p.fragment or '/..' in p.path:
        raise ValueError('outside pinned repository')
    budget=DEADLINE-time.monotonic()
    if budget<1:raise ValueError('aggregate reads timed out')
    with OPEN.open(url,timeout=min(12,budget)) as f:
        if f.status!=200: raise ValueError('HTTP '+str(f.status))
        b=f.read(n+1)
    if not 0<len(b)<=n: raise ValueError('response outside size bound')
    return b
def optional(urls,n):
    tried=[]
    for u in urls:
        try:return (u,fetch(u,n)),tried
        except (OSError,ValueError,URLError) as e:tried.append([u,str(e)[:100]])
    return None,tried
def decompress(b,max_output):
    if b[:6]==b'\xfd7zXZ\x00':
        proc=subprocess.run(['xz','--memlimit-decompress=96MiB','-dc'],input=b,capture_output=True,timeout=30,check=True)
        out=proc.stdout
    elif b[:2]==b'\x1f\x8b':
        with gzip.GzipFile(fileobj=io.BytesIO(b)) as f:out=f.read(max_output+1)
    elif b[:3]==b'BZh':
        out=bz2.BZ2Decompressor().decompress(b,max_output+1)
    else:out=b
    if len(out)>max_output:raise ValueError('decompressed output exceeds limit')
    return out

ALIASES=re.compile(r'^(?:xz|xz-utils|xz-libs|xz-lzma|liblzma(?:[0-9]+)?)$')
SRC=re.compile(r'^(?:xz|liblzma)-[0-9A-Za-z_.+-]+\.src\.rpm$')
RELEASE=re.compile(r'^[A-Za-z0-9_.+~:-]+$')
G_INSTALLED=(('xz','0','5.8.1','1.15','armv7l','xz-5.8.1-1.15.src.rpm'),
             ('liblzma','0','5.8.1','1.15','armv7l','xz-5.8.1-1.15.src.rpm'))

def role(name):
    return 'xz' if name in ('xz','xz-utils') else 'liblzma'

def identity(row):
    return (row['name'],row['epoch'],row['version'],row['release'],row['arch'],row['srpm'])

def package_index(repo):
    raw=fetch(repo+'repodata/repomd.xml',2<<20)
    node=ET.fromstring(raw).find(f'{NSM}data[@type="primary"]')
    loc=node.find(NSM+'location').get('href')
    c=node.find(NSM+'checksum')
    u=urljoin(repo,loc)
    if not u.startswith(repo+'repodata/'):raise ValueError('unbound primary path')
    b=fetch(u,24<<20)
    algo=c.get('type')
    if hashlib.new('sha1' if algo=='sha' else algo,b).hexdigest()!=c.text.strip():raise ValueError('primary checksum mismatch')
    rows=[]
    for p in ET.fromstring(decompress(b,128<<20)).findall(NSC+'package'):
        n=p.findtext(NSC+'name','')
        fmt=p.find(NSC+'format')
        src=fmt.findtext(NSR+'sourcerpm','') if fmt is not None else ''
        arch=p.findtext(NSC+'arch')
        if ALIASES.fullmatch(n) and SRC.fullmatch(src) and arch=='armv7l':
            at=p.find(NSC+'version').attrib
            location=p.find(NSC+'location').get('href')
            url=urljoin(repo,location)
            if not url.startswith(repo):raise ValueError('candidate RPM path escaped repo')
            rows.append(dict(name=n,epoch=at.get('epoch','0'),version=at['ver'],release=at['rel'],arch=arch,srpm=src,
                 vcs=fmt.findtext(NSR+'vcs',at.get('vcs','')),repository=repo,binary_url=url,
                 binary_sha256=p.findtext(NSC+'checksum')))
    return rows,sha(b)

def select(rows,wants):
    wanted={role(t[0]):t for t in wants}
    if len(wants)!=2 or set(wanted)!={'xz','liblzma'}:
        return None,'installed board NEVRA and source RPM required for exactly one CLI and one library'
    chosen=[]
    for k,t in wanted.items():
        exact=[row for row in rows if identity(row)==t]
        hashes={row['binary_sha256'] for row in exact}
        if len(hashes)!=1 or not re.fullmatch('[0-9a-f]{64}',next(iter(hashes),'') or ''):
            return None, ('ambiguous published binary checksums' if len(hashes)>1 else 'no unique exact board match')+' for '+':'.join(t[:-1])
        chosen.append(dict(exact[0],role=k,matching_repositories=sorted({v['repository'] for v in exact})))
    return chosen,None

def installed(raw):
    out={'37564293':list(G_INSTALLED),'37992109':[],'37992127':[]}
    for field in raw:
        q,n,e,v,r,a,src=field.split('|')
        if q not in ('37992109','37992127') or not ALIASES.fullmatch(n) or not e.isdecimal() or not RELEASE.fullmatch(v) or not RELEASE.fullmatch(r) or a!='armv7l' or not SRC.fullmatch(src):
            raise ValueError('invalid installed NEVRA row')
        rec=(n,e,v,r,a,src)
        if rec not in out[q]:out[q].append(rec)
    for q,rows in out.items():
        if len(rows)>2 or len({role(row[0]) for row in rows})!=len(rows):
            raise ValueError('multiple installed rows for same xz role for '+q)
    return out
def cpio(raw):
    pos=0
    while pos+110<=len(raw):
        if raw[pos:pos+6] not in (b'070701',b'070702'):raise ValueError('unexpected cpio member')
        n=int(raw[pos+94:pos+102],16)
        size=int(raw[pos+54:pos+62],16)
        end=pos+110+n
        name=raw[pos+110:end-1].decode(errors='replace')
        pos=(end+3)&~3
        if name=='TRAILER!!!':return
        if pos+size>len(raw):raise ValueError('truncated cpio member')
        yield name,raw[pos:pos+size]
        pos=(pos+size+3)&~3
    raise ValueError('missing cpio trailer')
def excerpt(raw,limit):
    picked=[]
    for i,l in enumerate(raw.decode(errors='replace').splitlines(),1):
        if OPT.search(l) or l.startswith(('%prep','%build','Source','Patch')):
            picked.append([i,l.strip()[:360]])
    return dict(sha256=sha(raw),matches=len(picked),selected=picked[:limit])
def inspect_srpm(body):
    items=list(cpio(subprocess.run(['rpm2cpio','-'],input=body,capture_output=True,timeout=30,check=True).stdout))
    name,spec=next((n,b) for n,b in items if n.rstrip('/').endswith('/xz.spec') or n=='xz.spec')
    rec=dict(spec=dict(name=name,**excerpt(spec,55)),patches=[],upstream_files=[])
    for n,b in items:
        if n.endswith(('.patch','.diff')):
            x=excerpt(b,6)
            if x['matches']:rec['patches'].append(dict(name=n,**x))
        elif re.search(r'(^|/)xz-[^/]+\.tar\.(?:xz|gz|bz2)$',n):
            rec['source_archive']=dict(name=n,sha256=sha(b))
            tar=decompress(b,64<<20)
            with tarfile.open(fileobj=io.BytesIO(tar),mode='r:') as t:
                for f in t:
                    if f.isfile() and f.size<=512<<10 and UPSTREAM.search(f.name):
                        x=excerpt(t.extractfile(f).read(),10)
                        if x['matches']:
                            rec['upstream_files'].append(dict(name=f.name,**x))
                        if len(rec['upstream_files'])>=14:break
    return rec
def collect(q,release,base,parent,job,expected):
    url=ROOT+parent+PREFIX+release+'/'
    x=dict(qb=q,release=release,product_url=url)
    try:
        raw=fetch(url+'builddata/build.xml',2<<20)
        xml=ET.fromstring(raw)
        if xml.findtext('id')!=PREFIX+release or (job and xml.findtext('quickbuild')!=job):
            raise ValueError('build.xml identity mismatch')
        xb=xml.findtext('base_repo','')
        if xb and base not in xb:raise ValueError('build.xml Base mismatch')
        x.update(build_xml_sha256=sha(raw),base=xb,buildconf_version=xml.findtext('buildconf_version'))
        token=xml.findtext('buildconf','')
        if re.fullmatch(r'[0-9a-f]+-build\.conf',token):
            try:
                conf=fetch(url+'builddata/'+token,3<<20)
                h=sha(conf)
                x['buildconf']=dict(sha256=h,expected_sha256=GCC_CONF_PIN if q=='37564293' else CONF_PIN,
                    excerpts=[[i,l[:420]] for i,l in enumerate(conf.decode(errors='replace').splitlines(),1)
                       if re.match(r'%.*(?:optflags_toolchain_|global_(?:c|cxx|ld)flags|__spec_(?:prep|build)_pre)',l)][:24])
                if q=='37992109' and h==CONF_PIN:
                    x['_exact_u1_conf']=base64.b64encode(zlib.compress(conf,9)).decode()
            except (OSError,ValueError) as ex:
                x['buildconf_hold']=str(ex)
        repos=[url+'repos/product/armv7l/packages/']
        if xb.startswith(ROOT):
            repos.append(xb.rstrip('/')+'/repos/base/armv7l/packages/')
        rows=[]; metadata=[]
        for repo in repos:
            try:
                part,d=package_index(repo)
                rows.extend(part)
                metadata.append(dict(repo=repo,primary_sha256=d,candidates=len(part)))
            except (OSError,ValueError,ET.ParseError,AttributeError) as ex:
                metadata.append(dict(repo=repo,hold=str(ex)[:150]))
        x.update(metadata=metadata,candidates=rows[:36],
                 candidate_total=len(rows),expected_installed=[list(v) for v in expected])
        picked,hold=select(rows,expected)
        if not picked:
            x['hold']=hold
            return x
        x['armv7l_packages']=picked
        x['sources']=[]
        for src in sorted({row['srpm'] for row in picked}):
            r=dict(source_rpm=src)
            neighbors={row['repository'] for row in picked if row['srpm']==src}
            roots=sorted({url,xb.rstrip('/')+'/'})
            urls=list(dict.fromkeys([z+s+src for z in roots for s in (
              'repos/product/source/','repos/product/source/packages/','repos/base/source/','repos/base/source/packages/')] +
              [z+s+src for z in sorted(neighbors) for s in ('source/','SRPMS/','')]))
            got,err=optional([u for u in urls if u.startswith(ROOT)],16<<20)
            if got:
                u,b=got
                r.update(srpm_url=u,srpm_sha256=sha(b))
                try:r['srpm_evidence']=inspect_srpm(b)
                except (OSError,ValueError,subprocess.SubprocessError,StopIteration) as ex:r['srpm_hold']=str(ex)[:180]
            else:r['srpm_holds']=err
            stem=src.removesuffix('.src.rpm')
            locs=[z+p+stem+'/log.txt' for z in roots for p in (
              'repos/product/armv7l/logs/success/','repos/base/armv7l/logs/success/','logs/armv7l/success/','logs/success/')]
            recent,err=optional([u for u in locs if u.startswith(ROOT)],12<<20)
            if recent:
                u,b=recent
                if b'rpmbuild' in b or b'%build' in b or b'liblzma' in b:
                    r.update(log_url=u,log=excerpt(b,55))
                else:r['log_hold']='log does not identify an xz build'
            else:r['log_holds']=err
            x['sources'].append(r)
    except (OSError,ValueError,subprocess.SubprocessError,ET.ParseError,AttributeError,StopIteration) as e:
        x['hold']=f'{type(e).__name__}: {e}'
    return x
def config():
    try:
        b=CONF_LOCAL.read_bytes()
        h=sha(b)
        if h!=CONF_PIN:return dict(hold='exact config hash mismatch',actual=h)
        return dict(sha256=h,bytes=len(b),zlib_b64=base64.b64encode(zlib.compress(b,9)).decode())
    except OSError as e:
        return dict(hold=str(e))
def packet(data):
    enc=lambda x:base64.b64encode(zlib.compress(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode(),9)).decode()
    s=enc(data)
    if len(s)>80*296:
        for item in data['lanes']:
            item['candidates']=item.get('candidates',[])[:12]
            for src in item.get('sources',[]):
                if 'srpm_evidence' in src:src['srpm_evidence'].pop('upstream_files',None)
                if 'log' in src:src['log']['selected']=src['log']['selected'][:25]
        data['packet_trimming']='upstream excerpts omitted; build argv excerpt shortened'
        s=enc(data)
    if len(s)>80*296 and 'zlib_b64' in data['u1_buildconf']:
        del data['u1_buildconf']['zlib_b64']
        data['u1_buildconf']['hold']='full config omitted to meet terminal packet cap'
        s=enc(data)
    if len(s)>80*296:raise RuntimeError('packet cap exceeded')
    return s
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--installed',action='append',default=[],help='QB|name|epoch|version|release|arch|source.rpm')
    args=ap.parse_args()
    inputs=installed(args.installed)
    cfg=config()
    lanes=[collect(*lane,inputs[lane[0]]) for lane in LANES]
    for row in lanes:
        conf=row.pop('_exact_u1_conf',None)
        if conf and 'zlib_b64' not in cfg:
            cfg=dict(sha256=CONF_PIN,zlib_b64=conf,source='A′ Product published build.conf')
    data=dict(lanes=lanes,u1_buildconf=cfg)
    v=packet(data)
    print('XZ_BUILD_RECEIPT_ZLIB_B64_BEGIN',sha(v.encode()))
    print('\n'.join(textwrap.wrap(v,80)))
    print('XZ_BUILD_RECEIPT_ZLIB_B64_END')
