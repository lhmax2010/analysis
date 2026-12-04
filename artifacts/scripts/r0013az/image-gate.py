"""Offline ARM image gates. Inputs are independent receipts for completed extractions."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent


def helper(folder, name):
    path = HERE/name
    return runpy.run_path(str(path if path.is_file() else SCRIPTS/folder/name))


def dynamic(path):
    raw = subprocess.check_output(['readelf','-dW','--dyn-syms',str(path)],text=True)
    imports, exports = set(), set()
    for line in raw.splitlines():
        f=line.split()
        if len(f)<8 or not re.fullmatch(r'\d+:',f[0]):continue
        if f[6]=='UND':imports.add(f[7])
        elif f[4] in ('GLOBAL','WEAK'):exports.add((f[7],f[3],f[4],f[5],f[2] if f[3] in ('OBJECT','TLS') else ''))
    return dict(imports=sorted(imports),exports=sorted(exports),
                loader=re.findall(r'\((SONAME|NEEDED)\).*?\[(.*?)\]',raw))


def main():
    ap = argparse.ArgumentParser()
    for arg in ('partitions','inventory','out'):
        ap.add_argument('--'+arg,type=Path,required=True)
    ap.add_argument('--qb',required=True)
    ap.add_argument('--baseline',type=Path)
    ap.add_argument('--exceptions',type=Path)
    ap.add_argument('--release',action='store_true')
    args=ap.parse_args()
    if not args.release and not args.baseline:ap.error('provide baseline metrics or --release')
    args.out.mkdir(parents=True,exist_ok=False)
    pic=helper('r0009','perf-relocations.py.txt')['elf_review']
    mode=helper('r0004','image_mode_scan.py.txt')
    walk=helper('r0013ac','images-audit.py.txt')['walk']
    parts=json.loads(args.partitions.read_bytes())
    expected={}
    with args.inventory.open() as stream:
        for row in csv.DictReader(stream,delimiter='\t'):
            if row['qb']!=args.qb:raise ValueError('inventory QB')
            key=row['path']
            if key in expected or not re.fullmatch('[0-9a-f]{64}',row['sha256']):raise ValueError('inventory row '+key)
            expected[key]=row['sha256']
    if not expected:raise ValueError('empty independent ARM-loadable ELF inventory')
    exc=json.loads(args.exceptions.read_bytes()) if args.exceptions else []
    allowed=set()
    for e in exc:
        if e['issue'] not in ('DT_TEXTREL','DF_TEXTREL','DYNAMIC_TARGET_EXECUTABLE','DYNAMIC_TARGET_READONLY') or not e['pm_review'] or e['qb']!=args.qb:raise ValueError('exception review or scope')
        allowed.add((e['path'],e['sha256'],e['issue'],e['offset'],e['type']))
    errors=[]; findings=[]; observed={}; metrics={}
    for label in ('platform','prd'):
        receipt=parts[args.qb+'/'+label]
        if (receipt.get('error') or receipt['fsck']!='passed' or not receipt.get('census') or
            receipt['entries']<=0 or receipt['entries']+len(receipt['verified_specials'])!=receipt['dump_entries']):
            raise ValueError('incomplete partition '+label)
        root=Path(receipt['root']).resolve(strict=True)
        for name,data in walk(root,label,errors):
            try:
                if name in observed:raise ValueError('duplicate installed path')
                digest=hashlib.sha256(data).hexdigest()
                def collect(address,kind,origin,reasons,segments):
                    for reason in reasons:
                        if origin!='section' and reason.startswith('DYNAMIC_TARGET_'):
                            findings.append((name,digest,reason,hex(address),kind))
                report=pic(data, collect, include_exec=True)
                if report['scope']=='OTHER_ELF':continue
                observed[name]=digest
                for issue in report['issues']:
                    if issue in ('DT_TEXTREL','DF_TEXTREL','UNSUPPORTED_PACKED_DYNAMIC_RELOCS'):
                        findings.append((name,digest,issue,'',''))
                sections=dict(mode['secs_of'](data) or [])
                profile=mode['classify'](data)
                if not sections or not profile:raise ValueError('missing ISA/section measurement')
                with tempfile.NamedTemporaryFile(dir=args.out) as f:
                    f.write(data);f.flush();abi=dynamic(f.name)
                metrics[name]=dict(sha256=digest,mode=profile['mode'],basis=profile['basis'],
                    text=sections.get('.text',[0]*6)[5],exidx=sections.get('.ARM.exidx',[0]*6)[5],
                    extab=sections.get('.ARM.extab',[0]*6)[5],**abi)
            except (ValueError,KeyError,IndexError,RuntimeError,OSError,subprocess.SubprocessError) as err:
                errors.append((name,str(err)))
    inventory_diff=sorted(k for k in set(expected)|set(observed) if expected.get(k)!=observed.get(k))
    hits=set(findings); unapproved=sorted(hits-allowed)
    baseline=json.loads(args.baseline.read_bytes())['metrics'] if args.baseline else None
    diff={}; new={}
    if baseline is not None:
        for n in set(baseline)|set(metrics):
            a,b=baseline.get(n,{}),metrics.get(n,{})
            additions=set(b.get('imports',[]))-set(a.get('imports',[]))
            if additions:new[n]=sorted(additions)
            if not a or not b or any(json.dumps(a.get(k))!=json.dumps(b.get(k)) for k in ('exports','loader','imports')):
                diff[n]={'baseline':a,'candidate':b}
    status='HOLD' if errors or inventory_diff or unapproved or (allowed-hits) or diff else 'PASS'
    rec=dict(qb=args.qb,status=status,errors=errors,inventory_diff=inventory_diff,findings=sorted(hits),
        stale_exceptions=sorted(allowed-hits),unapproved=unapproved,new_imports=new,abi_differences=diff,metrics=metrics,
        inventory_sha256=hashlib.sha256(args.inventory.read_bytes()).hexdigest(),
        partition_receipt_sha256=hashlib.sha256(args.partitions.read_bytes()).hexdigest())
    (args.out/'gate.json').write_text(json.dumps(rec,sort_keys=True))
    sums={k:sum(r[k] for r in metrics.values()) for k in ('text','exidx','extab')}
    print('IMAGE',args.qb,status,'ARM-predominant',sum(r['mode'] in ('ARM','MIXED_ARM') for r in metrics.values()),
          'ELFs',len(metrics),sums,'errors',len(errors),'new_import_paths',len(new),'unapproved',len(unapproved))
    return status!='PASS'
if __name__=='__main__':raise SystemExit(main())
