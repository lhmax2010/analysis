"""Read paired on-image files, functions in .text and attributable compiler argv."""
import collections
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
from urllib.error import HTTPError, URLError

W = Path(__file__).resolve().parent
T = Path('/home1/chengkai/vd-tree/workspace/temp')
JOBS = {'37564293':'pm0013ac-read.lFqRpQ','37777148':'pm0013f-review.HgSjf0'}
PACKAGES = {'soc-ir-interface','feature-config-daemon','mdnsresponder','capi-voice-source-manager-tv',
            'capi-stt-wrapper-tv','vdlinux-usb-modules','org.tizen.webserver'}
sha = lambda b: hashlib.sha256(b).hexdigest()


def describe(p, scan):
    data = p.read_bytes()
    sections = scan['secs_of'](data)
    idx,sec = next((i,s) for i,(n,s) in enumerate(sections) if n=='.text')
    offset,size = sec[4:6]
    text = data[offset:offset+size]
    dump=subprocess.check_output(['readelf','-sW',p],text=True,errors='replace')
    syms=collections.defaultdict(set)
    spans=set()
    for l in dump.splitlines():
        f=l.split()
        if len(f)>=8 and f[3]=='FUNC' and f[6]==str(idx) and int(f[2]):
            start=int(f[1],16)&~1; n=int(f[2])
            syms[f[7]].add((start,n))
            spans.add((start,start+n))
    covered=0;end=0
    for a,b in sorted(spans):
        covered+=max(0,b-max(a,end));end=max(b,end)
    at=p.lstat()
    flags=[]
    for name,s in sections:
        if name in ('.GCC.command.line','.llvmcmd'):
            flags+=data[s[4]:s[4]+s[5]].decode(errors='replace').split('\0')[:30]
    return dict(dev=at.st_dev,inode=at.st_ino,nlink=at.st_nlink,bytes=len(data),sha256=sha(data),
                text=size,text_sha256=sha(text),mode=scan['classify'](data),function_byte_coverage=covered,
                has_symtab='.symtab' in dict(sections),recorded_options=flags),{
                    k: next(iter(v))[1] for k,v in syms.items() if len(v)==1}


def run():
    sc=runpy.run_path(str(W/'image_mode_scan.py.txt')); repo=runpy.run_path(str(W/'image-repo-lib.py.txt'))
    rows=list(csv.DictReader((W/'owner-evidence.tsv').open(),delimiter='\t'))
    reports={}
    for qb,job in JOBS.items():
        roots=json.loads((T/job/'partitions.json').read_bytes())
        reports[qb]={}
        for r in rows:
            if r['source'] not in PACKAGES:continue
            path=r['path'];part='prd' if path.startswith('/prd/') else 'platform'
            root=Path(roots[qb+'/'+part]['root']).resolve(strict=True)
            if not root.is_relative_to(T/job):raise ValueError(str(root))
            p=root/path.removeprefix('/prd/' if part=='prd' else '/')
            if not p.is_file():continue
            if p.is_symlink() or not p.resolve().is_relative_to(root):raise ValueError('alias or path drift '+path)
            desc,func=describe(p,sc)
            if qb=='37777148' and desc['sha256']!=r['official_sha256']:raise ValueError(path)
            reports[qb][path]=(desc,func)
        la,lb=(reports[qb]['/prd/usr/lib/'+n][0] for n in ('libir.so','libir.so.1'))
        print('LIBIR_IDENTITY',qb,'same_inode',(la['dev'],la['inode'])==(lb['dev'],lb['inode']),
              'same_file_bytes',la['sha256']==lb['sha256'],'same_text',la['text_sha256']==lb['text_sha256'])
    pairs={}
    for path in sorted(reports['37564293'].keys() & reports['37777148'].keys()):
        (old,a),(new,b)=[reports[q][path] for q in JOBS]
        changes=sorted(((n,b[n]-a[n],a[n],b[n]) for n in a.keys()&b.keys()),key=lambda r:-abs(r[1]))
        pairs[path]=dict(gcc=old,official=new,matched_function_deltas=changes,
                         gcc_only={n:a[n] for n in sorted(a.keys()-b.keys())},official_only={n:b[n] for n in sorted(b.keys()-a.keys())})
        print('GROWTH',path,old['text'],new['text'],old['mode']['mode'],new['mode']['mode'],
              'symbol-covered',old['function_byte_coverage'],new['function_byte_coverage'])
        if path.startswith('/prd/usr/lib/libir.so'):
            print('LIBIR_FUNCTIONS',path,changes[:20])
    (W/'paired-functions.json').write_text(json.dumps(pairs,sort_keys=True))
    # Use only the exact two census snapshots. Discovery failures leave flags unproved.
    cap=T.parent/'qb-evidence'
    for qb in JOBS:
        c,=cap.glob(qb+'-*')
        product=json.loads((c/'identity.json').read_bytes())['product'].rstrip('/')+'/'
        with (c/'rpm-identities.tsv').open() as f:
            names={r['srpm'][:-8] for r in csv.DictReader(f,delimiter='\t')
                   if r['srpm'].endswith('.src.rpm') and r['srpm'][:-8].rsplit('-',2)[0] in PACKAGES}
        for nvr in sorted(names):
            candidates={}
            for rel in ('repos/product/armv7l/logs/success/','logs/armv7l/success/','logs/success/'):
                url=product+rel+nvr+'/log.txt'
                try: raw=repo['fetch'](url,64<<20)
                except (HTTPError,URLError,OSError,ValueError) as e:
                    candidates[url]=str(e)[:180];continue
                if nvr.rsplit('-',2)[0].encode() not in raw or b'%build' not in raw:continue
                lines=[l for l in raw.decode(errors='replace').splitlines()
                       if re.search(r'(?:clang|gcc|g\+\+|clang\+\+)(?:-[0-9]+)?\s',l) and ' -c ' in l]
                (W/(qb+'-'+nvr+'.argv')).write_text('\n'.join(lines))
                candidates[url]=dict(log_sha=sha(raw),compile_lines=len(lines))
                if lines:
                    flags=collections.Counter(tuple(re.findall(r'(?<!\S)(?:-O(?:fast|[0-3sgz])|-m(?:arm|thumb)|-f(?:no-)?lto(?:=\w+)?)\b',l)) for l in lines)
                    print('BUILD_FLAGS',qb,nvr,flags.most_common(4));break
            else: print('BUILD_FLAGS_UNAVAILABLE',qb,nvr)
            (W/(qb+'-'+nvr+'.source.json')).write_text(json.dumps(candidates))
if __name__=='__main__':run()
