"""Read the old S12 kernel and the already downloaded PERF RPMs; print a bounded receipt."""
import csv
import hashlib
import json
from pathlib import Path
import re
import runpy
import subprocess
import xml.etree.ElementTree as ET

WS = Path('/home1/chengkai/vd-tree/workspace')
NEW = WS/'temp/pm0013bc-identity.q04LEh'
PAIRS = {
    '37992177': ('37864774','2583909d4bd8e148448b33025b135625df30f37f0706b556b77e5979e87dbd10','b1db341cd441a50e383c01d2ce8bcf09cf40226f'),
    '37992109': ('37864535','e0554e0151a66aa352ca01caf8b297c9ea1a295241c0955d3cc411bbeaa92ed9','226428f8c699da0c5d6c31efa58c3d51a7c4849e'),
    '37992127': ('37864601','e0428d70274416bf6b66081ef9e0fb32fe5f2018396a94b033fd7f222e7cd31d','440d99961d61a0db6bc32dd6a7f0cabe09e78dde'),
}
NOTE=bytes.fromhex('040000001400000003000000474e5500')
DATE=re.compile(rb'(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun) (?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) [ 0-3]\d \d\d:\d\d:\d\d [A-Za-z0-9+:-]{2,8} 20\d\d')
def digest(b):
    return hashlib.sha256(b).hexdigest()

def checked(path, sha):
    data=path.read_bytes()
    if digest(data)!=sha:
        raise ValueError('SHA-256 mismatch '+str(path))
    return data

def descriptor_and_dates(flat):
    if flat.count(NOTE)!=1:
        raise ValueError('ambiguous GNU note')
    i=flat.index(NOTE)+len(NOTE)
    spans=[(i,i+20,'GNU build-ID')]
    # Limit timestamps to NUL-terminated kernel version strings, including the utsname copy.
    for line in re.finditer(rb'(?:Linux version [^\x00\n]{5,500}|#[0-9]+ (?:SMP |PREEMPT(?:_DYNAMIC)? )+[^\x00\n]{1,160})(?=[\x00\n])',flat):
        for m in DATE.finditer(line[0]):
            spans.append((line.start()+m.start(),line.start()+m.end(),'kernel version date'))
    return spans

def compare_flat(original,current):
    olds=descriptor_and_dates(original)
    news=descriptor_and_dates(current)
    allowed=sorted(set(olds)&set(news))
    a,b=bytearray(original),bytearray(current)
    masked=[]
    for lo,hi,kind in allowed:
        if a[lo:hi]!=b[lo:hi]:
            masked.append(dict(kind=kind,at=lo,old=bytes(a[lo:hi]).hex(),new=bytes(b[lo:hi]).hex()))
        a[lo:hi]=b[lo:hi]=bytes(hi-lo)
    first=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),None) if a!=b else None
    if first is None and len(a)!=len(b):first=min(len(a),len(b))
    return dict(equal=original==current,equal_except_fields=a==b,fields=masked,first_remaining_offset=first,
                remaining_different_bytes=sum(x!=y for x,y in zip(a,b))+abs(len(a)-len(b)) if a!=b else 0)

def old_inventory(folder,api,rpm_sha):
    old_dir=folder.parent
    xml_path=folder/'packages-repomd.xml'
    data_path=folder/'packages-primary'
    if not (xml_path.exists() and data_path.exists()):
        xml_path,data_path=old_dir/'repomd.xml',old_dir/'primary.download'
    meta=ET.fromstring(xml_path.read_bytes())
    ref=meta.find("{*}data[@type='primary']/{*}checksum")
    packed=data_path.read_bytes()
    if ref is None or hashlib.new('sha1' if ref.get('type')=='sha' else ref.get('type'),packed).hexdigest()!=ref.text.strip():
        raise ValueError('old primary checksum')
    rows=set()
    matched=False
    for p in ET.fromstring(api['repo']['unpack'](packed)).findall('{*}package'):
        v=p.find('{*}version')
        row=(p.findtext('{*}name'),p.findtext('{*}arch'),v.get('epoch','0'),v.get('ver'),v.get('rel'))
        rows.add(row)
        if row[:2]==('tztv-kernel-perf','armv7l') and p.findtext('{*}checksum')==rpm_sha:matched=True
    if not matched:raise ValueError('S12 kernel absent from old primary')
    return rows

def run(qb,receipt,api,report=compare_flat):
    orig,mhash,expected=PAIRS[qb]
    manifests=list((WS/'qb-evidence').glob(orig+'-*/s12/inputs.json'))
    if len(manifests)!=1:raise ValueError(f'S12 inputs.json count for {orig} = {len(manifests)}')
    manifest=manifests[0]
    doc=json.loads(checked(manifest,mhash));folder=manifest.parent
    if doc['qb']!=orig or doc['product'].rstrip('/').split('/')[-1]!=folder.parent.name[len(orig)+1:]:
        raise ValueError('old publication identity')
    sha,url=doc['rpms']['tztv-kernel-perf']
    name=sha[:16]+'-'+url.rsplit('/',1)[1]
    oldrpm=next((p/name for p in (folder,folder.parent) if (p/name).is_file()),None)
    if not oldrpm:raise ValueError('missing old S12 RPM '+name)
    checked(oldrpm,sha)
    rpm=NEW/qb/receipt['rpm']
    checked(rpm,receipt['sha256'])
    def extract(p):
        return api['kernel'](*(api['member'](p,'/perf/'+n) for n in ('uImage','zImage')))
    old,oldid=extract(oldrpm);new,newid=extract(rpm)
    if oldid!=expected or newid!=receipt['build_id'] or digest(new)!=receipt['Image_sha256']:
        raise ValueError('old/new measured kernel identity')
    print('KERNEL_PAIR',qb,orig,json.dumps(dict(old_sha256=digest(old),new_sha256=digest(new),**report(old,new))),flush=True)
    try:
        before=old_inventory(folder,api,sha)
        ledger=NEW/qb/'rpm-identities.tsv'
        checked(ledger,receipt['repository_ledger_sha256'])
        with ledger.open() as f:
            after={tuple(row[:5]) for row in list(csv.reader(f,delimiter='\t'))[1:]}
        print('PUBLISHED_NEVRA',qb,len(before),len(after),'removed',len(before-after),'added',len(after-before),
              'examples',sorted(before-after)[:3],sorted(after-before)[:3],'scope=published product repository')
    except (OSError,ValueError,ET.ParseError) as exc:print('PUBLISHED_NEVRA_HOLD',qb,str(exc))
    print('PLATFORM_NEVRA',qb,'open until installed-platform inventories are available')

def main(report=compare_flat):
    raw=checked(NEW/'identity-return.txt','00d8ff9ad51cfd9eb65b379517829f0d795e00b2b6916d0d350d8402a45f78a7')
    for name,sha in {
        'publication-id.py':'2ed57197d6340f4badc74e6070c64cb86c3fd98a077e77da067656151f668c79',
        'kernel-size.py.txt':'1b0b6b883d0aa78dd2bd9698b2d6c417ee8620d3b1addcf9ef88d4b103d4a925',
        'preflight-base-qb.py.txt':'d42d138f170c3e5ae7784951d14719b15e1dc2df18fe075191aea7a310ae78c5',
        'qb-retain.py.txt':'e3c1fe91704e218a05a76990f37d100cf29ed4c5747164730bff59485479e550',
        'product.py.txt':'d97b445ffcaabb93e69f2b9d0c7ff84419e84d4b2ba11b7cbec4559350ef1d2c',
    }.items():checked(NEW/name,sha)
    api=runpy.run_path(str(NEW/'publication-id.py'))
    results={r['qb_operator']:r for r in (json.loads(line[len(b'PERF_IDENTITY '):]) for line in raw.splitlines() if line.startswith(b'PERF_IDENTITY '))}
    for qb in PAIRS:
        try:
            print('KERNEL_QB',qb,flush=True)
            run(qb,results[qb],api,report)
        except (OSError,ValueError,KeyError,subprocess.SubprocessError) as exc:print('KERNEL_PAIR_HOLD',qb,str(exc))

if __name__=='__main__':
    main()
