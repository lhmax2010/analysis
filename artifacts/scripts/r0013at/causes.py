"""Recover compiler records from exact image ELFs or build-ID-matched debug RPMs."""
import base64
from collections import Counter
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import re
import runpy
import shlex
import subprocess
import tempfile
from urllib.error import URLError
import zlib

from summary import census, losses, T
from n5 import read_units

G,O='37564293','37777148'
JOBS={G:'pm0013ac-read.lFqRpQ',O:'pm0013f-review.HgSjf0'}
GBASE='http://repos.vd.sec.samsung.net/base/tizen-10.1-base/standard/tizen-10.1-base-standard_20260919.1/'
HERE=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()


def options(s):
    # A producer version by itself cannot distinguish absent flags from unrecorded ones.
    try:a=shlex.split(s)
    except ValueError:return 'UNPARSED'
    v='NO_EXPLICIT_SSP'
    for i,w in enumerate(a):
        if re.fullmatch(r'-f(?:no-stack-protector|stack-protector(?:-strong|-all|-explicit)?)',w):v=w
        elif w=='-stack-protector' and i+1<len(a):v='cc1-level-'+a[i+1]
    if v=='NO_EXPLICIT_SSP' and not (' -cc1 ' in s or ' --target=' in s or '-c' in a):
        v='NO_RECORDED_SSP_FLAG'
    return v


def bid(p):
    m=re.search(r'Build ID:\s*([a-f0-9]+)',subprocess.check_output(['readelf','-nW',p],text=True,errors='replace'))
    return m[1] if m else None


def policy(work):
    result={}
    rels=('usr/bin/gcc','usr/bin/g++','usr/bin/clang','usr/bin/gcc-force-options-only','usr/lib/rpm/gcc-force-options-only',
          'usr/lib/rpm/gcc-force-options','etc/clang/clang.cfg','usr/bin/clang.cfg')
    roots=list(T.glob('pm0005-gbs-thumb.urkj5m2l/official/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.*'))
    roots+=list(T.glob('pm0013-pkg.2nlPFS/000-N5-*/baseline/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.*'))
    roots+=list(T.glob('*/gcc*/gbs_root/local/BUILD-ROOTS/scratch.armv7l.*'))
    roots+=list(T.glob('*/gbs_gcc/local/BUILD-ROOTS/scratch.armv7l.*'))
    for root in sorted(set(roots)):
        files={}
        paths={root/rel for rel in rels}
        for rel in ('usr/lib/rpm','etc','usr/lib/clang','usr/share/clang'):
            if (root/rel).is_dir():
                for pattern in ('gcc-force-options-only','*clang.cfg','*force-options*.sh'):
                    paths.update((root/rel).rglob(pattern))
        for p in sorted(paths):
            target=p.resolve()
            if not target.is_relative_to(root) or not target.is_file():continue
            with target.open('rb') as f:
                b=f.read(131072)
                if b.startswith(b'\x7fELF') or b'\0' in b or f.read(1):continue
            files[str(p.relative_to(root))]={'sha256':sha(b),'contents':b.decode(errors='replace')}
        result[str(root)]=files
    return result


def local_options(owners):
    result={owner:[] for owner in owners}
    # Native experiment and OBS build logs carry provenance independently of a QB.
    for root,dirs,files in os.walk(T):
        p=Path(root)
        dirs[:]=[d for d in dirs if d not in {'.git','BUILD-ROOTS','cache','platform','prd','pltf_t','prd_t',
                    'emul','RPMS','linux-6.12','elf-proof','node_modules','probe-root','rootfs'} and not d.startswith('lost+found')]
        for owner in owners:
            tok=re.compile(r'(?:^|[/_.-])'+re.escape(owner)+r'(?=$|[/_.-])',re.I)
            if not tok.search(str(p.relative_to(T))):continue
            for name in files:
                f=p/name
                if f.is_symlink():continue
                spec=name.endswith('.spec') or name in ('CMakeLists.txt','meson.build','configure.ac','Makefile.am')
                log=name in ('gbs.log','log.txt','build.log','driver-argv.txt','link-argv.txt')
                if not spec and not log:continue
                hist=Counter();examples={}; lines=[]
                with f.open(errors='replace') as stream:
                    for n,line in enumerate(stream,1):
                        if spec and re.search(r'optflags|(?:CFLAGS|CXXFLAGS|LDFLAGS)\s*[:+?]?=|stack-protector|FORTIFY_SOURCE|-z[, ]+relro',line):
                            if len(lines)<24:lines.append((n,line.strip()[:1000]))
                        if log and re.search(r'\b(?:clang|clang\+\+|gcc|g\+\+|cc)\s',line) and ' -c ' in line:
                            key=options(line);hist[key]+=1;examples.setdefault(key,(n,line.strip()[:16000]))
                if hist or lines:result[owner].append(dict(path=str(f),counts=hist,examples=examples,source_flags=lines))
    return result


def main():
    work=Path(tempfile.mkdtemp(dir=T,prefix='pm0013at-causes.'))
    print('WORKDIR',work,flush=True)
    rows,errors,configs=census()
    top=sorted(losses(rows)['ssp'].items(),key=lambda kv:(-len(kv[1]),kv[0]))[:5]
    targets={n:sorted((x for x in group if '!' not in x['path']),key=lambda x:x['path'])[:3] for n,group in top}
    targets['soc-ir-interface']=[r for r in rows if r['path']=='/prd/usr/lib/libir.so.1']
    repo=runpy.run_path(str(HERE/'image-repo-lib.py.txt'))
    cpio=runpy.run_path(str(HERE/'image_mode_scan.py.txt'))['cpio_entries']
    result={'configs':configs,'roots':policy(work),'logs':{},'images':{},'read_errors':errors}
    for q,base in ((G,GBASE),(O,repo['PREFIX']+'20261113.1/')):
        stage=work/q;stage.mkdir()
        cap,=(T.parent/'qb-evidence').glob(q+'-*')
        ledger=cap/'rpm-identities.tsv';ident=json.loads((cap/'identity.json').read_bytes())
        if sha(ledger.read_bytes())!=ident['files'][ledger.name]:raise ValueError('capture identity '+q)
        with ledger.open() as stream:inv=list(csv.DictReader(stream,delimiter='\t'))
        try:
            inv += [dict(name=n,srpm=sr,url=u,sha256=h) for (n,e,v,r,arch),(h,sr,u) in repo['inventory'](base,'armv7l',stage).items()]
        except (ValueError,URLError,OSError) as e:errors.append(q+' Base metadata '+str(e))
        parts=json.loads((T/JOBS[q]/'partitions.json').read_bytes())
        for owner,paths in targets.items():
            if not paths:continue
            wanted={}; result['images'][q+'/'+owner]=detail={'elfs':{},'rpm_errors':[]}
            for x in paths:
                path=x['path'];part='prd' if path.startswith('/prd/') else 'platform'
                root=Path(parts[q+'/'+part]['root']).resolve()
                p=(root/path.removeprefix('/prd/' if part=='prd' else '/')).resolve()
                if not p.is_relative_to(root) or sha(p.read_bytes())!=x[('gcc_' if q==G else 'llvm_')+'sha256']:raise ValueError('image ELF '+str(p))
                b=bid(p)
                detail['elfs'][path]=dict(id=b,units=read_units(p),evidence='image')
                if b and not detail['elfs'][path]['units']:wanted[b]=path
            srpms={r['srpm'] for r in inv if r['name']==owner}
            for h,u in sorted({(r['sha256'],r['url']) for r in inv if r['srpm'] in srpms and r['name'].endswith('-debuginfo')}):
                if not wanted:break
                try:
                    rpm=repo['cached_rpm']((u,h),stage)
                    with subprocess.Popen(['rpm2cpio',rpm],stdout=subprocess.PIPE) as proc:
                        for path,blob in cpio(proc.stdout):
                            if not blob.startswith(b'\x7fELF'):continue
                            n=Path(path).name
                            if not (n.endswith('.debug') and (any(n[:-6]==Path(f).name or n.startswith(Path(f).name+'-') for f in wanted.values()) or
                                any(b[2:]+'.debug'==n for b in wanted))):continue
                            f=stage/'candidate.debug';f.write_bytes(blob);b=bid(f)
                            if b in wanted:
                                units=read_units(f)
                                if units:detail['elfs'][wanted.pop(b)].update(units=units,evidence='debuginfo '+h)
                        while proc.stdout.read(1<<20):pass
                        if proc.wait():raise ValueError('rpm2cpio')
                except (OSError,ValueError,subprocess.SubprocessError) as e:detail['rpm_errors'].append([u,str(e)[:250]])
            hist=Counter(options(prod) for v in detail['elfs'].values() for _,_,prod in v['units'] if 'GNU AS' not in prod)
            print('CAUSE_DWARF',q,owner,len(detail['elfs']),'ELFs',dict(hist),'unmatched_debug',len(wanted),'rpm_errors',len(detail['rpm_errors']),flush=True)
    result['logs']=local_options(targets)
    for n,logs in result['logs'].items():
        compile_logs=[r for r in logs if r['counts']]
        source=[r for r in logs if r['source_flags']]
        print('RETAINED_LOG_OR_SOURCE',n,len(logs),'argv_logs',len(compile_logs),'source_files',len(source))
        if compile_logs:
            sample=compile_logs[0];print('LOG_EXAMPLE',n,sample['path'],sample['counts'],[(k,v[0]) for k,v in sample['examples'].items()])
        if source:
            print('SOURCE_EXAMPLE',n,source[0]['path'],source[0]['source_flags'][:2])
    raw=json.dumps(result,sort_keys=True).encode();(work/'causes.json').write_bytes(raw)
    data=base64.b64encode(zlib.compress(raw,9)).decode()
    lines=['PART '+str(i//12000+1)+' '+data[i:i+12000] for i in range(0,len(data),12000)]
    page=work/'causes.packet';page.write_text('\n'.join(lines)+'\n')
    # Keep terminal output bounded even when full CU strings are large.
    print('CAUSES',sha(raw),'parts',len(lines),"read: sed -n '1p'",page)
    for q,d in result['images'].items():
        ex=next(((p,n,options(prod)) for p,v in d['elfs'].items() for n,_,prod in v['units'] if 'GNU AS' not in prod),None)
        print('CU_EXAMPLE',q,ex)
    for c in configs:
        if 'published-build.conf' in c['path']:
            print('BUILD_CONF',c['qb'],c['sha256'],[s[:400] for s in c['matches'][:5]])
    for path,files in result['roots'].items():
        print('ROOT_POLICY',path,{k:v['sha256'][:12] for k,v in files.items()})

if __name__=='__main__':main()
