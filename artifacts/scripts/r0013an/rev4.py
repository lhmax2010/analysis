"""Rebuild the two PM tables from retained payloads and the qualified Official owner index."""
import collections
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import runpy
import struct
import tarfile

W = Path(__file__).resolve().parent
T = Path('/home1/chengkai/vd-tree/workspace/temp')
R, F = T/'pm0013ac-read.lFqRpQ', T/'pm0013f-review.HgSjf0'
G, O = '37564293', '37777148'
PQ = T/'pm0013l-static.PQnb3T/followup.tar.gz'

def module(name):
    return runpy.run_path(str(W/(name+'.py.txt')))

def readtsv(p):
    with p.open() as f:
        return list(csv.DictReader(f, delimiter='\t'))

def sha(b):
    return hashlib.sha256(b).hexdigest()

def old_counts(text):
    found = {}
    for line in text.splitlines():
        fields = [x.strip() for x in line.split('|')]
        if len(fields)<5 or not fields[1].isdigit():
            continue
        counts = re.search(r'(\d+) matched paths.*?GCC-only (\d+), Official-only (\d+), .text unavailable (\d+)', fields[3])
        if not counts:
            raise ValueError('rev3 measurement '+fields[2])
        found[fields[2]] = tuple(map(int, counts.groups()))
    if len(found)!=27: raise ValueError('rev3 fixed cohort')
    return found

def binary_index(qb, parts, api):
    records={}
    for label in ('platform','prd'):
        public = R if qb==G else F
        part = parts[qb+'/'+label]
        root = Path(part['root']).resolve(strict=True)
        if not (root.is_relative_to(public) and part.get('fsck')=='passed'
                and part['entries']+len(part['verified_specials'])==part['dump_entries']):
            raise ValueError('partition provenance '+str(root))
        prior={r['path']:r['sha256'] for r in readtsv(public/f'files-{qb}-{label}.tsv')}
        errors=[]; seen=set()
        for path,data in api['walk'](root,label,errors):
            if data[:6]!=b'\x7fELF\x01\x01' or struct.unpack_from('<HH',data,16) not in ((2,40),(3,40)):
                continue
            h=sha(data)
            if path in records or (path in prior and prior[path]!=h):
                raise ValueError('path or digest '+path)
            if path in prior:seen.add(path)
            secs=dict(SECTIONS(data) or ())
            text=secs['.text'][5] if '.text' in secs else None
            owner=OFFICIAL.lookup(path,h,data) if qb==O else None
            records[path]=(h,text,owner)
        if seen!=set(prior) or errors:raise ValueError('payload census gap '+str((label,len(prior.keys()-seen),errors[:1])))
    return records

def gcc_sources(data,rec,counts,api):
    candidates=collections.defaultdict(set)
    with (W/'g1-roster.tsv').open() as f:
        byname=collections.defaultdict(set)
        for name,epoch,ver,rel,arch,src in csv.reader(f,delimiter='\t'):
            byname[name].add(src.removesuffix('.src.rpm').rsplit('-',2)[0])
    with tarfile.open(R/'results.tar.gz') as bundle:
        if sha((R/'results.tar.gz').read_bytes())!='0ca01798ff1d1be3f3a0d8fc8e8f108649cd0767aa8af29fb07aa2f95249b9e8':
            raise ValueError('lFqRpQ hash')
        original=list(csv.DictReader(io.TextIOWrapper(bundle.extractfile('pic-'+G+'.tsv')),delimiter='\t'))
    for row in original:
        path=row['path']
        if rec[path][0]!=row['file_sha256']:raise ValueError(path)
        if row['owner']!='?':
            candidates[path].update((row['owner'],s) for s in byname[row['owner']])
    for r in data['a32-roster']:
        if r['qb']==G and r['rpm']!='?':candidates[r['path']].add((r['rpm'],r['source']))
    def assigned(c):
        return {p:next(iter(v)) for p,v in c.items() if len(v)==1 and p in rec}
    def agrees(mapping):
        sizes=collections.Counter(s for _,s in mapping.values())
        return all(sizes[n]==a+b+d for n,(a,b,_,d) in counts.items())
    owners=assigned(candidates); source='retained G1 + PIC ledger + PQ census'
    if not agrees(owners):
        # gcc_owners writes only repo metadata under its module's __file__ directory (the new stage).
        pub=api['gcc_owners']()
        for r in data['a32-roster']:
            if r['qb']==G and r['rpm']!='?':pub[r['path'].split('!',1)[0]].add((r['rpm'],r['source']))
        owners=assigned({p:pub.get(p.split('!',1)[0],set()) for p in rec})
        source='G1 NEVRA + checksum-verified GCC snapshot filelists'
    if not agrees(owners):raise ValueError('GCC path totals do not reproduce rev3')
    return owners,source

def run():
    global SECTIONS,OFFICIAL
    api=module('images-audit'); data=api['tables']()
    OFFICIAL=module('owners')['index'](PQ)
    SECTIONS=module('image_mode_scan')['secs_of']
    g=binary_index(G,json.loads((R/'partitions.json').read_bytes()),api)
    o=binary_index(O,json.loads((F/'partitions.json').read_bytes()),api)
    old=(W/'rev3-06.md').read_text()
    counts=old_counts(old)
    fixed={r['source']:r['status'] for r in data['e1-sources'] if r['fixed27']=='1'}
    go,how=gcc_sources(data,g,counts,api)
    sizes={q:collections.defaultdict(dict) for q in (G,O)}
    for p,(rpm,s) in go.items():
        if s in fixed:sizes[G][s][p]=g[p][1]
    for p,(_,size,(_,s,_)) in o.items():
        if s in fixed:sizes[O][s][p]=size
    known={r['path']:r for r in data['a32-roster'] if r['qb']==O}
    before=sum(r['rpm']=='?' for r in known.values())
    with (W/'owner-evidence.tsv').open('w') as f:
        w=csv.writer(f,delimiter='\t');w.writerow(['path','official_sha256','rpm','source','owner_evidence'])
        for p,(h,size,(rpm,s,basis)) in sorted(o.items()):
            if p in known or s in fixed:
                w.writerow((p,h,rpm,s,basis))
            if p in known:known[p].update(rpm=rpm,source=s)
    if before!=382 or len(known)!=480 or set(known)-o.keys():raise ValueError('Doc 07 path membership changed')
    after=sum(r['rpm']=='?' for r in known.values())
    hist=('/prd/usr/lib/libir.so','/prd/usr/lib/libir.so.1')
    for records,hashes,total in ((g,('6681d02de9f141e6ac6d8fa4b0327e5914943b72fa2c5142db47efbe89716d45','41270b5d03d70a5eeacc220724100b5642586bced263b78625b1118763cb5bde'),26416),
                                  (o,('5a372a66901548daaa9ffb8464823224c2e485a97cf497a9a127d2abbb801c96','fbcffd027c80dc8fe54fd4e5c78c6953a27c342bbbf02fa2991aea8be96b2bb1'),64760)):
        if (tuple(records[p][0] for p in hist)!=hashes or sum(records[p][1] for p in hist)!=total):
            raise ValueError('soc-ir-interface historical pair')
    module('tables')['render'](W,data,fixed,sizes,True,True)
    for n in ('06','07'):
        tmp,=W.glob(n+'*_rev3.md')
        s=tmp.read_text().replace('27 Nov 2026','2 Dec 2026 · rev4')
        (W/tmp.name.replace('_rev3','_rev4')).write_text(s+'\nSee the companion owner-evidence.tsv and rev3-to-rev4.md.\n')
    def tally(name):
        a=sizes[G][name];b=sizes[O][name]
        common=a.keys()&b.keys()
        matched={p for p in common if None not in (a[p],b[p])}
        return matched,(len(matched),len(a.keys()-b.keys()),len(b.keys()-a.keys()),len(common-matched))
    with (W/'rev3-to-rev4.md').open('w') as f:
        def line(s=''):print(s,file=f)
        line('# Owner reconciliation, 2 December');line()
        line(f'GCC ownership used {how}. Official ownership used the verified PQnb3T index. Doc 06 keeps the earlier published compiler-marker status. These path pairs measure installed section sizes and can include different source revisions. Both image censuses passed the retained path and SHA checks. A published-path assignment is listed separately from a digest match in owner-evidence.tsv.')
        line();line('| Source package | Rev3 matched / GCC only / Official only / missing .text | Rev4 same columns |')
        line('|---|---:|---:|')
        for n,oldrow in counts.items():
            matched,newrow=tally(n)
            show=lambda t:' / '.join(map(str,t))
            line(f'| {n} | {show(oldrow)} | {show(newrow)} |')
        line();line(f'Doc 07 keeps the same 480 paths and byte ranks. Unknown owners changed from {before} to {after}. Historical cause labels are unchanged.');line()
        line('### soc-ir-interface');line()
        line('| ELF path | GCC .text B | Official .text B | Delta B | Official owner basis |')
        line('|---|---:|---:|---:|---|')
        n='soc-ir-interface'; common,_=tally(n)
        for p in sorted(sizes[G][n].keys()|sizes[O][n].keys()):
            a,b=sizes[G][n].get(p),sizes[O][n].get(p)
            line(f"| {p} | {a} | {b} | {b-a if p in common else 'unpaired'} | {o[p][2][2] if p in o else 'absent'} |")
            print('SOC_PATH',p,a,b)
        sums=tuple(sum(sizes[q][n][p] for p in common) for q in (G,O))
        line();line(f'Rev3 paired two paths, 26,416 → 64,760 B (+38,344 B, +{100*(64760-26416)/26416:.2f}%). Rev4 pairs {len(common)} paths, {sums[0]:,} → {sums[1]:,} B. A source or flag attribution requires the corresponding compile and link records.')
    print('REV4',len(counts),'rows; Doc07 unknown',before,after,'GCC_OWNER_SOURCE',how)
    with tarfile.open(W/'rev4.tar.gz','w:gz') as t:
        for p in sorted([*W.glob('*_rev4.md'), W/'rev3-to-rev4.md',W/'owner-evidence.tsv']):
            t.add(p,arcname=p.name)
    import base64
    raw=(W/'rev4.tar.gz').read_bytes(); print('REV4_PACKET',sha(raw),len(raw))
    for i in range(0,len(raw),12000):
        piece=raw[i:i+12000]
        print('PART',i//12000+1,sha(piece),base64.b64encode(piece).decode())
if __name__=='__main__': run()
