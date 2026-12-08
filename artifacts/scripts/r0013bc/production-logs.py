"""Collect production link evidence from named, pinned Product publications for PM review."""
import hashlib
import json
from pathlib import Path
import re
import runpy
from urllib.error import URLError
from urllib.parse import quote
import xml.etree.ElementTree as ET

here = Path(__file__).resolve().parent
repo = runpy.run_path(str(here/'preflight-base-qb.py.txt'))
retain = runpy.run_path(str(here/'qb-retain.py.txt'))
publication = runpy.run_path(str(here/'product.py.txt'))['check_publication']
root_url = 'http://repos.vd.sec.samsung.net/priv/'
builds = [
    ('37992109','20261113.1','168.219.236.63:81/PRV/builds/b630/19558630','20261207.1'),
    ('37627297','20261113.1','168.219.236.62:81/PRV/builds/b658/19350658','20261117.2'),
    ('37654439','20261118.1','168.219.246.226:81/PRV/builds/b993/19368993','20261118.2'),
]
packages = ('liballshare-core','nagsam-mw','org.tizen.tv.swu')
markers = re.compile(r'LLVMgold|(?:[/\s"]|^)ld(?:\.bfd|\.lld|\.gold)?(?:\s|"|:)|-fuse-ld[= ]|\.lto\.o\b|ltrans|\.llvm\.lto|ThinLTO|lto\.tmp|linker plugin',re.I)


def events(raw):
    rows=[]
    for i,line in enumerate(raw.decode(errors='replace').splitlines(),1):
        link = (re.search(r'(?:clang(?:\+\+)?|gcc|g\+\+)(?:-[.0-9]+)?[ "\t]',line)
                and ' -o ' in line and ' -c ' not in line and not re.search('conftest|cmTC_|CompilerId',line))
        if link or markers.search(line):
            rows.append([i,line])
    return rows


def collect(qb, base, path, release, summary):
    url=root_url+path+'/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_'+release+'/'
    folder=Path(qb)
    folder.mkdir()
    xml=repo['fetch'](url+'builddata/build.xml',2<<20)
    publication(xml,url,retain['BASE']+base+'/')
    (folder/'build.xml').write_bytes(xml)
    sources = retain['inventory'](repo,url,folder)
    for name in packages:
        source_names={r[5].removesuffix('.src.rpm') for r in sources if r[0]==name and r[1]=='armv7l' and r[5]}
        if len(source_names)!=1:
            summary.append(dict(qb=qb,package=name,hold='no unique published SRPM',sources=sorted(source_names)))
            continue
        src=source_names.pop()
        evidence=dict(qb=qb,package=name,source=src,xml_sha256=hashlib.sha256(xml).hexdigest(),attempts=[])
        for prefix in ('repos/product/armv7l/logs/success/','repos/product/armv7l/packages/logs/success/','logs/armv7l/success/','logs/success/'):
            location=url+prefix+quote(src,safe='.-_')+'/log.txt'
            try:
                raw=repo['fetch'](location,128<<20)
                if b'rpmbuild' not in raw or src.rsplit('-',2)[0].encode() not in raw or b'%build' not in raw:
                    raise ValueError('log content does not identify package build')
            except (OSError,URLError,ValueError) as exc:
                evidence['attempts'].append([location,str(exc)[:200]])
                continue
            (folder/(name+'.build.log')).write_bytes(raw)
            evidence.update(url=location,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),lines=events(raw))
            break
        if 'url' not in evidence:evidence['hold']='official final link log unavailable'
        summary.append(evidence)
        print('PRODUCTION_LOG',qb,name,evidence.get('sha256',evidence.get('hold')),len(evidence.get('lines',[])),flush=True)


if __name__=='__main__':
    summary=[]
    for qb,base,path,release in builds:
        try:collect(qb,base,path,release,summary)
        except (OSError,URLError,ValueError,ET.ParseError,KeyError) as exc:
            summary.append(dict(qb=qb,hold=str(exc)))
            print('PUBLICATION_HOLD',qb,str(exc)[:220])
    Path('production-evidence.json').write_text(json.dumps(summary,ensure_ascii=False)+'\n')
