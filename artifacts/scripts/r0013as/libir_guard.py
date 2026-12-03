"""Source-pinned read-only disassembly of the two installed DSOs and marker parity totals."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import base64
import zlib

T=Path('/home1/chengkai/vd-tree/workspace/temp')
PINS={'37564293':('pm0013ac-read.lFqRpQ','41270b5d03d70a5eeacc220724100b5642586bced263b78625b1118763cb5bde'),
      '37777148':('pm0013f-review.HgSjf0','fbcffd027c80dc8fe54fd4e5c78c6953a27c342bbbf02fa2991aea8be96b2bb1')}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('census',type=Path)
    census=parser.parse_args().census.resolve(strict=True)
    if census.parent!=T or not census.name.startswith('pm0013as-hardening.'):raise ValueError('specify the returned audit workdir')
    out=Path(tempfile.mkdtemp(dir=T,prefix='pm0013as-guard.'))
    result={}
    exe=next((p for n in ('llvm-objdump-22','llvm-objdump','arm-linux-gnueabi-objdump') if (p:=shutil.which(n))),None)
    if not exe:raise ValueError('ARM disassembler unavailable')
    for q,(job,pin) in PINS.items():
        part=json.loads((T/job/'partitions.json').read_bytes())[q+'/prd']
        p=(Path(part['root'])/'usr/lib/libir.so.1').resolve(strict=True)
        if not p.is_relative_to(T/job) or hashlib.sha256(p.read_bytes()).hexdigest()!=pin:raise ValueError('ELF identity '+q)
        ds=subprocess.check_output([exe,'-dr',p],text=True)
        symbols=subprocess.check_output(['readelf','-Ws','-Wr','-Wd',p],text=True)
        hits=[l for l in symbols.splitlines() if '__stack_chk_' in l]
        names=set();name="unknown"
        for line in ds.splitlines():
            if (m:=re.match(r'^\s*[0-9a-f]+ <([^>]+)>:',line)):name=m[1]
            if re.search(r'\bb(?:l|lx)?(?:\.w)?\s+.*<__stack_chk_fail',line):
                names.add(name)
        result[q]=dict(sha256=pin,dynamic=hits,named_fail_callers=sorted(names),disassembly=ds)
        print('LIBIR',q,'references',len(hits),'named_fail_callers',len(names))
    for p in sorted(census.glob('*-parity.tsv')):
        with p.open() as f:rows=list(csv.DictReader(f,delimiter='\t'))
        stats=Counter()
        for r in rows:
            if 'MISSING' in (r['gcc_sha256'],r['llvm_sha256']):continue
            stats['matched_paths']+=1
            for marker in ('ssp','fortify','relro','now'):
                a,b=r['gcc_'+marker],r['llvm_'+marker]
                if marker=='fortify':a,b=bool(a),bool(b)
                if a!=b:stats[marker+' '+str(a)+' -> '+str(b)]+=1
        print('PARITY',p.stem,dict(stats))
    raw=json.dumps(result,sort_keys=True).encode()
    data=base64.b64encode(zlib.compress(raw,9)).decode()
    page=out/'libir.packet'
    page.write_text(''.join('PART '+str(k//12000+1)+' '+data[k:k+12000]+'\n' for k in range(0,len(data),12000)))
    print('LIBIR_PACKET',hashlib.sha256(raw).hexdigest(),'parts',(len(data)+11999)//12000,"read: sed -n '1p'",page)

if __name__=='__main__':main()
