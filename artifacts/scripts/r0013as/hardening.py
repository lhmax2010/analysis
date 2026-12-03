"""Offline census of retained image files. No target binary is executed."""
import base64
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import re
import runpy
import stat
import subprocess
import tarfile
import tempfile
import zipfile
import zlib

T = Path('/home1/chengkai/vd-tree/workspace/temp')
G, O = '37564293','37777148'
CUSTOM = {'37777264','37736427','37654439','37864601','37864774','37836654','37836727'}
GJOB, OJOB = T/'pm0013ac-read.lFqRpQ',T/'pm0013f-review.HgSjf0'
sha = lambda b: hashlib.sha256(b).hexdigest()


def record(data):
    fd = os.memfd_create('image-elf')
    with os.fdopen(fd,'wb') as f:
        f.write(data)
        f.flush()
        cmd=['readelf','-W','-h','-l','-d','-s','-r','-p','.GCC.command.line','-p','.llvmcmd',f'/proc/self/fd/{fd}']
        p=subprocess.run(cmd,pass_fds=(fd,),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        if p.returncode or b'Error:' in p.stderr:
            raise ValueError(p.stderr.decode(errors='replace')[:300])
    text=p.stdout.decode(errors='replace')
    etype=re.search(r'^\s*Type:\s+(\S+)',text,re.M)[1]
    machine=re.search(r'^\s*Machine:\s+(.+)$',text,re.M)[1].strip()
    imports=set()
    defines=set()
    reloc=set()
    for line in text.splitlines():
        words=line.split()
        if len(words)>=8 and re.fullmatch(r'\d+:',words[0]):
            name=words[7].split('@',1)[0]
            (imports if words[6]=='UND' else defines).add(name)
        elif 'R_' in line:
            reloc.update(re.findall(r'\b__stack_chk_(?:guard|fail(?:_local)?)\b',line))
    failnames={'__stack_chk_fail','__stack_chk_fail_local'}
    refs=imports|reloc
    ssp=('FAIL_REFERENCE' if refs & failnames else 'GUARD_REFERENCE_ONLY' if '__stack_chk_guard' in refs else
         'PROVIDER_OR_LOCAL_DEFINITION' if defines & (failnames|{'__stack_chk_guard'}) else
         'NO_SYMBOL_TABLE' if 'Symbol table ' not in text else 'NO_VISIBLE_REFERENCE')
    fort=sorted(n for n in imports if re.fullmatch(r'__\w+_chk',n))
    flags=sorted(set(re.findall(r'(?<!\S)-(?:mstack-protector-guard[\w-]*(?:=[\w.-]+)?|f(?:no-)?stack-protector(?:-[a-z]+)?|[DU]_FORTIFY_SOURCE(?:=\d+)?)\b',text)))
    return dict(type=etype,machine=machine,ssp=ssp,imports=','.join(sorted(imports & (failnames|{'__stack_chk_guard'}))),
                reloc=','.join(sorted(reloc)),definitions=','.join(sorted(defines & (failnames|{'__stack_chk_guard'}))),
                fortify=','.join(fort),relro=bool(re.search(r'^\s*GNU_RELRO\s',text,re.M)),
                now=bool(re.search(r'\(BIND_NOW\)|\((?:FLAGS|FLAGS_1)\)[^\n]*\b(?:NOW|BIND_NOW)\b',text)),flags=' '.join(flags))


def visit(root,part,errors):
    def err(e): errors.append(str(e))
    for d,_,files in os.walk(root,onerror=err):
        for n in files:
            p=Path(d)/n
            path=('/prd/' if part=='prd' else '/')+p.relative_to(root).as_posix()
            try:
                if not stat.S_ISREG(p.lstat().st_mode):continue
                with p.open('rb') as f:
                    magic=f.read(8)
                    if magic.startswith(b'\x7fELF'):yield path,magic+f.read()
                    elif magic==b'!<arch>\n':
                        longnames=b''
                        while (h:=f.read(60)):
                            if len(h)!=60 or h[-2:]!=b'`\n':raise ValueError('ar header')
                            size=int(h[48:58]);name=h[:16].rstrip();blob=f.read(size)
                            if len(blob)!=size:raise ValueError('ar truncated')
                            if size%2:f.read(1)
                            if name==b'//':longnames=blob
                            elif name.startswith(b'#1/'):
                                k=int(name[3:]);name,blob=blob[:k].rstrip(b'\0'),blob[k:]
                            elif re.fullmatch(b'/[0-9]+',name):
                                name=longnames[int(name[1:]):].split(b'/\n',1)[0]
                            if blob.startswith(b'\x7fELF'):yield path+'!'+name.decode(errors='replace').rstrip('/'),blob
                    elif p.suffix.lower() in {'.zip','.tpk','.wgt'}:
                        with zipfile.ZipFile(p) as z:
                            for item in z.infolist():
                                with z.open(item) as member:
                                    if member.read(4)==b'\x7fELF':yield path+'!'+item.filename,b'\x7fELF'+member.read()
            except (ValueError, OSError, RuntimeError, zipfile.BadZipFile) as e:errors.append(path+' '+str(e))


def tsv(path,rows,fields):
    with path.open('w') as f:
        w=csv.DictWriter(f,fields,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)


def pack(work):
    dest=work/'tables.tar.gz'
    with tarfile.open(dest,'w:gz') as t:
        for p in sorted(work.iterdir()):
            if p!=dest:t.add(p,arcname=p.name)
    data=dest.read_bytes()
    packet=work/'packet.txt'
    with packet.open('w') as out:
        for n,i in enumerate(range(0,len(data),12000),1):
            chunk=data[i:i+12000]
            print('PART',n,sha(chunk),base64.b64encode(chunk).decode(),file=out)
    print('TABLES',sha(data),'parts',(len(data)+11999)//12000,'page: sed -n \'1p\'',packet)


def main():
    work=Path(tempfile.mkdtemp(prefix='pm0013as-hardening.',dir=T))
    print('WORKDIR',work,flush=True)
    pq=T/'pm0013l-static.PQnb3T/followup.tar.gz'
    if sha(pq.read_bytes())!='1906be8cb8647a3c18289ec2e2d46c976767ef8de7f858ad5ca9c6449f24102b':raise ValueError('Official owner index')
    owners=runpy.run_path(str(Path(__file__).with_name('owners.py.txt')))['index'](pq)
    gmap={}
    with (GJOB/('pic-'+G+'.tsv')).open() as f:
        for r in csv.DictReader(f,delimiter='\t'):gmap[(r['path'],r['file_sha256'])]=r['owner']
    roots={}
    for job,q in [(GJOB,G),(OJOB,O)]:
        rows=json.loads((job/'partitions.json').read_bytes())
        roots[q]=[rows[q+'/'+k] for k in ('platform','prd')]
    for manifest in sorted(T.glob('pm*/partitions.json')):
        for q in CUSTOM - roots.keys():
            rows=json.loads(manifest.read_bytes())
            pair=[rows.get(q+'/'+k,{}) for k in ('platform','prd')]
            if all(x.get('fsck')=='passed' and Path(x.get('root','/nonexistent')).is_dir() for x in pair):roots[q]=pair
    print('CUSTOM_RETAINED_EXTRACTS',sorted(roots.keys() & CUSTOM) or 'none found')
    records={}
    errors=[]
    config=[]
    for q,pair in roots.items():
        rows=[]
        for part,rec in zip(('platform','prd'),pair):
            root=Path(rec['root']).resolve(strict=True)
            if not root.is_relative_to(T) or rec['fsck']!='passed' or rec['entries']+len(rec['verified_specials'])!=rec['dump_entries']:raise ValueError('partition identity '+q+' '+part)
            for path,data in visit(root,part,errors):
                try:r=record(data)
                except (OSError,ValueError,IndexError,TypeError) as e:
                    errors.append(q+' '+path+' '+str(e));continue
                digest=sha(data)
                if q==O:owner=owners.lookup(path,digest,data)[0]
                elif q==G:owner=gmap.get((path,digest),'?')
                else:owner=records[O].get((path,digest),'?')
                rows.append(dict(qb=q,path=path,sha256=digest,owner=owner,**r))
            for p in root.glob('**/clang.cfg'):
                if p.is_file() and p.resolve().is_relative_to(root):
                    config.append(dict(qb=q,path=str(p.relative_to(root)),matches=[l for l in p.read_text(errors='replace').splitlines() if 'stack-protector' in l or 'FORTIFY' in l]))
        if not rows:raise ValueError('empty image '+q)
        records[q]={(r['path'],r['sha256']):r['owner'] for r in rows}
        tsv(work/(q+'.tsv'),rows,rows[0].keys())
        counts=Counter((r['owner'], r['type'],r['ssp'],bool(r['fortify']),r['relro'],r['now']) for r in rows)
        tsv(work/(q+'-packages.tsv'),[dict(zip(('owner','type','ssp','fortified_import','relro','now','count'),(*key,n))) for key,n in sorted(counts.items())],('owner','type','ssp','fortified_import','relro','now','count'))
        loadable=[r for r in rows if r['type'] in ('EXEC','DYN') and r['machine']=='ARM' and '/usr/lib/debug/' not in r['path']]
        expected={r['path']:r['sha256'] for r in loadable}
        if q in (O,G):
            for part in ('platform','prd'):
                idx=OJOB/f'files-{q}-{part}.tsv'
                if not idx.exists() and q==G and part=='prd':idx=T/'pm0013-bce.qp4O4m'/f'image-{q}.tsv'
                with idx.open() as f:
                    for x in csv.DictReader(f,delimiter='\t'):
                        if (part=='prd')!=x['path'].startswith('/prd/'):continue
                        if expected.get(x['path'])!=x['sha256']:errors.append(q+' census mismatch '+x['path'])
        print('IMAGE',q,'all_elfs',len(rows),'arm_loadable',len(loadable),'markers',dict(Counter(r['ssp'] for r in loadable)),flush=True)
        for p in sorted((T.parent/'qb-evidence').glob(q+'-*/published-build.conf')):
            config.append(dict(qb=q,path=str(p),sha256=sha(p.read_bytes()),matches=[str(i)+' '+l for i,l in enumerate(p.read_text(errors='replace').splitlines(),1) if re.search('stack-protector|FORTIFY_SOURCE|gcc-warning-build-env',l)]))
    def bypath(q):
        with (work/(q+'.tsv')).open() as f:
            return {r['path']:r for r in csv.DictReader(f,delimiter='\t') if r['type'] in ('DYN','EXEC') and '/usr/lib/debug/' not in r['path'] and r['machine']=='ARM'}
    left=bypath(G)
    for q in roots.keys()-{G}:
        right=bypath(q);delta=[]
        for path in sorted(left.keys()|right.keys()):
            a,b=left.get(path,{}),right.get(path,{})
            loss=a.get('ssp')=='FAIL_REFERENCE' and bool(b) and b['ssp']!='FAIL_REFERENCE'
            row={'path':path,'marker_loss_candidate':loss}
            for key in ('sha256','owner','ssp','fortify','relro','now','flags'):
                for label,side in [('gcc',a),('llvm',b)]:row[label+'_'+key]=side.get(key,'MISSING')
            delta.append(row)
        tsv(work/(q+'-parity.tsv'),delta,delta[0].keys())
        lost=[r for r in delta if r['marker_loss_candidate']]
        tsv(work/(q+'-ssp-loss.tsv'),lost,delta[0].keys())
        print('FAIL_REFERENCE_LOSS',q,len(lost))
    (work/'errors.json').write_text(json.dumps(errors));(work/'build-flags.json').write_text(json.dumps(config))
    print('ERRORS',len(errors));pack(work)
    return bool(errors)


if __name__=='__main__':
    raise SystemExit(main())
