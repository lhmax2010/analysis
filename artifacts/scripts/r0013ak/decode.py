"""Decode terminal PART rows from lFqRpQ into a new workstation directory."""
import argparse
import base64
import hashlib
from pathlib import Path
import re
import runpy
import tarfile

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('destination',type=Path)
    p.add_argument('transcripts',nargs='+',type=Path)
    args=p.parse_args()
    chunks={}
    for path in args.transcripts:
        for line in path.read_text().splitlines():
            if not line.startswith('PART '):continue
            _,n,h,data=line.split()
            n=int(n)
            raw=base64.b64decode(data,validate=True)
            if not 1<=n<=42 or not 0<len(raw)<=12000 or n<42 and len(raw)!=12000:
                raise ValueError('invalid length or part number '+str(n))
            if hashlib.sha256(raw).hexdigest()!=h or raw!=chunks.get(n,raw):
                raise ValueError('wrong or conflicting chunk '+str(n))
            chunks[n]=raw
    missing=set(range(1,43))-chunks.keys()
    if missing:raise ValueError('missing PARTs '+str(sorted(missing)))
    tarbytes=b''.join(chunks[i] for i in range(1,43))
    cmp=runpy.run_path(str(Path(__file__).with_name('compare.py.txt')))
    if hashlib.sha256(tarbytes).hexdigest()!=cmp['TAR_SHA']:raise ValueError('archive hash')
    d=args.destination
    d.mkdir(exist_ok=False,parents=True)
    archive=d/'results.tar.gz'
    archive.write_bytes(tarbytes)
    rows=cmp['read_bundle'](archive)
    cmp['compare'](rows,{}, {},d/'pic-comparison-original-owners.tsv')
    with tarfile.open(archive,'r:gz') as t:
        for name in ('06_HQ_Table_GCC_Gpp_rev3.md','07_HQ_Table_A32_Files_rev3.md'):
            info=t.getmember(name)
            if not info.isfile() or info.size>10<<20:raise ValueError(name)
            (d/name).write_bytes(t.extractfile(info).read())
    print('ARCHIVE_VERIFIED',cmp['TAR_SHA'],'42/42',d)

if __name__=='__main__': main()
