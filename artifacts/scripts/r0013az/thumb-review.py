"""Offline C1–C8 and outliner review, using an image-gate receipt and matched ELF/debug data."""
import argparse
from bisect import bisect_right
from collections import Counter, deque
import hashlib
import json
from pathlib import Path
import re
import runpy
import subprocess
import tempfile

HERE=Path(__file__).resolve().parent
def load(group,name):
    p=HERE/name
    return runpy.run_path(str(p if p.exists() else HERE.parent/group/name))
def bid(path):
    return re.findall(r'Build ID: ([a-f0-9]+)',subprocess.check_output(['readelf','-nW',path],text=True))
def review():
    ap=argparse.ArgumentParser()
    for k in ('gate','partitions','out'):ap.add_argument('--'+k,type=Path,required=True)
    ap.add_argument('--sources',type=Path)
    ap.add_argument('--exempt-argv',type=Path,help='JSON with source, baseline_argv, candidate_argv, baseline_sha256, candidate_sha256 per independently inventoried exempt object')
    ap.add_argument('--exempt-inventory',type=Path,help='complete newline-separated exempt source/object IDs')
    ap.add_argument('--debug',type=Path,help='standard .build-id parent')
    ap.add_argument('--objdump',default='arm-linux-gnueabi-objdump')
    args=ap.parse_args()
    report=json.loads(args.gate.read_bytes());parts=json.loads(args.partitions.read_bytes())
    if hashlib.sha256(args.partitions.read_bytes()).hexdigest()!=report['partition_receipt_sha256']:raise ValueError('partition receipt changed')
    args.out.mkdir(exist_ok=False,parents=True)
    binary=load('r0013jk','thumb.py.txt');spans=load('r0013f','pilot.py.txt')['spans']
    sections=load('r0004','image_mode_scan.py.txt')['secs_of']
    source_check=load('r0013g','checks.py.txt');counts=Counter()
    with (args.out/'review.jsonl').open('w') as out:
        def log(check,path,value):
            counts[check]+=1;out.write(json.dumps([check,path,value])+'\n')
        if args.exempt_argv and args.exempt_inventory:
            keys=set(args.exempt_inventory.read_text().splitlines())
            seen=set()
            for row in json.loads(args.exempt_argv.read_bytes()):
                k=row['source']; a=row['baseline_argv']; digest=row['baseline_sha256']
                equal=(isinstance(a,list) and bool(a) and a==row['candidate_argv'] and
                    re.fullmatch('[0-9a-f]{64}',digest) is not None and digest==row['candidate_sha256'])
                if k in seen or k not in keys or not equal:raise ValueError('C6 exemption differs '+k)
                seen.add(k)
            if not seen or keys!=seen:raise ValueError('incomplete C6 inventory')
            log('C6_verified',report['qb'],len(seen))
        else:log('C6_missing',report['qb'],'await paired argv and exemption inventory')
        if not args.sources:log('source_scope_missing',report['qb'],'C1/C5 source review pending')
        if args.sources:
            for p in sorted(args.sources.rglob('*')):
                if p.is_file() and not p.is_symlink() and p.suffix.lower() in source_check['SUFFIX']:
                    for g,n,desc,line in source_check['source_hits'](p,p.read_bytes()):log(g,str(p),[n,desc,line])
        for n,r in report['metrics'].items():
            label='prd' if n.startswith('/prd/') else 'platform'
            root=Path(parts[report['qb']+'/'+label]['root']).resolve()
            path,data=binary['binary'](root,label,dict(path=n,sha256=r['sha256']))
            with tempfile.NamedTemporaryFile(dir=args.out) as temp:
                if '!' in n:temp.write(data);temp.flush();path=Path(temp.name)
                ids=bid(path);symbols=path
                if args.debug and len(ids)==1:
                    debug=args.debug/ids[0][:2]/(ids[0][2:]+'.debug')
                    if debug.is_file() and bid(debug)==ids:symbols=debug
                symbolbytes=data if symbols==path else symbols.read_bytes()
                ranges=spans(symbolbytes,sections(symbolbytes))
                starts=[a for a,_,_,_ in ranges]
                ss=dict(sections(data))
                for a,b,mode,section in ranges:
                    if mode=='unknown':log('unknown_ISA',n,[hex(a),hex(b)])
                    if mode!='t':continue
                    sec=ss[section];offset=sec[4]+a-sec[3]
                    for hit in binary['it_sites'](data[offset:offset+b-a],a):log('C7',n,hit)
                syms=subprocess.check_output(['readelf','-sW',symbols],text=True)
                helpers={}
                for addr,size,name in re.findall(r'^\s*\d+:\s+(\w+)\s+(\d+)\s+FUNC\s+\S+\s+\S+\s+\d+\s+(OUTLINED_FUNCTION_\d+(?:\.\w+)*)',syms,re.M):
                    helpers[int(addr,16)&~1]=(int(size),name)
                if "Symbol table '.symtab'" not in syms:log('helper_symbols_missing',n,ids)
                for addr,(size,name) in helpers.items():log('helper',n,[hex(addr),size,name])
                unwind=subprocess.check_output(['readelf','-uW',path],text=True)
                ex=[(int(a,16),v) for a,v in re.findall(r'^0x([0-9a-f]+)(?: <[^>]+>)?: (.*)$',unwind,re.M)]
                ex.sort(); eh=[a for a,_ in ex]
                for addr in helpers:
                    i=bisect_right(eh,addr)-1
                    log('helper_unwind',n,[hex(addr),ex[i] if i>=0 else None])
                proc=subprocess.Popen([args.objdump,'-d','--no-show-raw-insn',path],text=True,stdout=subprocess.PIPE)
                previous=deque(maxlen=5);exclusive=None;helper_starts=sorted(helpers)
                for l in proc.stdout:
                    m=re.match(r'^\s*([a-f\d]+):\s+(\S+)\s*(.*)$',l)
                    if not m:continue
                    a=int(m[1],16);op=m[2].lower();oper=m[3].lower()
                    i=bisect_right(starts,a)-1;thumb=i>=0 and a<ranges[i][1] and ranges[i][2]=='t'
                    if thumb and re.match(r'(add|mov).*',op) and re.match(r'pc\s*,',oper):log('C2',n,l.strip())
                    if thumb and re.match(r'(ldrd|strd|ldm|stm)',op):log('C8',n,l.strip())
                    if op.startswith(('ldrex','ldaex')):exclusive=a
                    target=re.match(r'(?:0x)?([a-f0-9]+)\b',oper)
                    if re.fullmatch(r'b(?:l|lx|x|eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al)?(?:\.[nw])?',op) and target and int(target[1],16)&~1 in helpers:
                        log('helper_caller_LR_stack',n,[list(previous),l.strip(),exclusive])
                    h=bisect_right(helper_starts,a)-1
                    if h>=0:
                        start=helper_starts[h]
                        if a<start+helpers[start][0] and ('pc' in oper or op.startswith(('ldrex','strex','ldaex','stlex','adr'))):
                            log('helper_literal_or_atomic',n,l.strip())
                    if op.startswith(('strex','stlex','clrex')):exclusive=None
                    previous.append(l.strip())
                if proc.wait():raise ValueError('disassembly failed '+n)
    print('STATIC_REVIEW',dict(counts),'C3',report['status'],'see C6 coverage; C2/C4/C5/C7/C8 and outliner caller paths require dispositions')
if __name__=='__main__':review()
