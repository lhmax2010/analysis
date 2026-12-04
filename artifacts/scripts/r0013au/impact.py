"""Probability sample for a path-weighted image estimate from matched final ELF pairs."""
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys
from summary import census, T

# Fixed independently of package identity or build success. No replacement of failed draws.
SEED=b'0013au/37777148/strong/v1\0'
N=6


def draw():
    parity,_,_=census()
    populations={'loss':[],'other':[]}
    for row in parity:
        if row['llvm_sha256']=='MISSING':
            continue
        key='loss' if (row['gcc_ssp'],row['llvm_ssp'])==('FAIL_REFERENCE','NO_VISIBLE_REFERENCE') else 'other'
        populations[key].append(row)
    if [len(v) for v in populations.values()]!=[596,4197]:
        raise ValueError('unexpected Official cohort sizes')
    return {k:(len(pop),sorted(pop,key=lambda r:hashlib.sha256(SEED+r['path'].encode()).digest())[:N])
            for k,pop in populations.items()}


def main():
    plan=draw()
    measurements={}
    for p in sorted(T.glob('pm0013-pkg.*/000-SSP-*/*impact.json')):
        for row in json.loads(p.read_bytes()):
            if not row['qualified']:continue
            k=row['path'];value=(row['official_sha256'],row['delta_text'],row['regained'])
            if k in measurements and measurements[k]!=value:
                raise ValueError('conflicting repeated measurement '+k)
            measurements[k]=value
    costs=[];variances=[]
    for k,(size,rows) in plan.items():
        values=[]
        for r in rows:
            path=r['path']; m=measurements.get(path)
            if m and m[0]==r['llvm_sha256']:values.append(m)
            print('DRAW',k,r['llvm_owner'],path,'measured' if m and m[0]==r['llvm_sha256'] else 'pending',m[1:] if m and m[0]==r['llvm_sha256'] else '')
        if k == 'loss' and 0 < len(values) < N:
            regained = sum(v[2] for v in values)
            print('LOSS_PARTIAL', 'measured', len(values), 'regained', regained,
                  'respondent_only_projection', round(size*regained/len(values),1),
                  'six_draw_projection_range', round(size*regained/N,1),
                  round(size*(regained+N-len(values))/N,1),
                  'range covers missing draw outcomes only; sampling and response uncertainty remain')
        if len(values)!=len(rows):
            print('ESTIMATE_PENDING',k,len(values),'of',len(rows),'qualified; no substitutions')
            continue
        deltas=[v[1] for v in values]
        costs.append(size*statistics.mean(deltas))
        variances.append(size**2*(1-N/size)*statistics.variance(deltas)/N)
        if k=='loss':
            regained=sum(v[2] for v in values)
            print('EXPECTED_REGAINED_PATHS',round(size*regained/N,1),'from',regained,'of',N,'eligible paths')
    if len(costs)==2:
        print('EXPECTED_IMAGE_TEXT_DELTA_B',round(sum(costs)),'design_standard_error_B',round(math.sqrt(sum(variances))))

if __name__=='__main__':
    main()
