"""Read the authenticated retained GCC/Official census and emit a bounded owner summary."""
import csv
import hashlib
import io
import json
import tarfile
from collections import defaultdict
from pathlib import Path

T = Path('/home1/chengkai/vd-tree/workspace/temp')
ARCHIVE = T/'pm0013as-hardening.e89rpfsm/tables.tar.gz'
PIN = '676a6e7eed84454d5a69700dd78edcee0974b91baecdbe829b720bafed9cf21e'
LIMITS = {'ssp':30, 'relro':28, 'now':2, 'fortify':30}


def census():
    with ARCHIVE.open('rb') as raw:
        digest = hashlib.sha256()
        for b in iter(lambda:raw.read(1048576), b''):
            digest.update(b)
        if digest.hexdigest() != PIN:
            raise ValueError('retained census digest mismatch')
        raw.seek(0)
        with tarfile.open(fileobj=raw, mode='r:gz') as tar:
            rows=list(csv.DictReader(io.TextIOWrapper(tar.extractfile('37777148-parity.tsv')),delimiter='\t'))
            errors=json.load(tar.extractfile('errors.json'))
            configs=json.load(tar.extractfile('build-flags.json'))
    return rows,errors,configs


def losses(rows):
    groups={name:defaultdict(list) for name in LIMITS}
    for r in rows:
        if 'MISSING' in (r['gcc_sha256'],r['llvm_sha256']):continue
        # Keep ownership conflicts and unknowns visible. Fall back to a named GCC owner.
        a,b=r['gcc_owner'],r['llvm_owner']
        owner=(a+' -> '+b if a!=b and a not in ('','?') and b not in ('','?') else
               b if b not in ('','?') else a if a else '?')
        flags={'ssp':r['gcc_ssp']=='FAIL_REFERENCE' and r['llvm_ssp']=='NO_VISIBLE_REFERENCE',
               'relro':r['gcc_relro']=='True' and r['llvm_relro']=='False',
               'now':r['gcc_now']=='True' and r['llvm_now']=='False',
               'fortify':bool(r['gcc_fortify']) and not r['llvm_fortify']}
        for kind, lost in flags.items():
            if lost:groups[kind][owner].append(r)
    return groups


def main():
    rows,errors,_=census()
    for k,v in losses(rows).items():
        ordered=sorted(v.items(),key=lambda pair:(-len(pair[1]),pair[0]))
        shown=ordered[:LIMITS[k]]
        print('TOTAL',k,sum(map(len,v.values())),'owners',len(v),'other_paths',sum(len(x) for _,x in ordered[len(shown):]))
        for owner,hits in shown:
            print(k,owner,len(hits),json.dumps(sorted(r['path'] for r in hits)[:3],ensure_ascii=False),sep='\t')
    print('ERRORS',json.dumps(errors,ensure_ascii=False))

if __name__=='__main__':main()
