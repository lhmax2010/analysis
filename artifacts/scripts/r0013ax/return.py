"""Export the three stage receipts and the estimator with verifiable bounded pages."""
import base64
import hashlib
import io
import json
from pathlib import Path
import sys
import tarfile
import zlib

def archive(folder):
    inputs = [folder/n for n in ('jobs.tsv','impact.txt','symlinks.json')]
    prefix = folder.parent
    for name in ('phase3','pam-modules-extra','libgrpc'):
        log = folder/(name+'.log')
        runs = [s.split(maxsplit=1)[1] for s in log.read_text(errors='replace').splitlines() if s.startswith('NATIVE_RUN ')]
        if len(runs)!=1:
            continue
        run = Path(runs[0]).resolve(strict=True)
        if run.parent!=prefix or not run.name.startswith('pm0013-pkg.'):
            raise ValueError('unexpected worker path')
        for pattern in ('*/phase3.packet','*/*/spec-injection.json','*/pam-source-receipt.json',
                        '*/grpc-publication.json','*/package-impact.json','pkg.status'):
            inputs.extend(sorted(run.glob(pattern)))
    raw=io.BytesIO()
    with tarfile.open(fileobj=raw,mode='w') as tar:
        for p in inputs:
            if p.is_file():
                tar.add(p,arcname=str(p.relative_to(prefix)),recursive=False)
    data=raw.getvalue()
    packed=zlib.compress(data,9)
    (folder/'review.zlib').write_bytes(packed)
    print('REVIEW_TAR_SHA256',hashlib.sha256(data).hexdigest(),'bytes',len(data),'pages',(len(packed)+11999)//12000)
    print('READ_PAGE python3 -B',Path(__file__).resolve(),'page 1')

def page(folder,n):
    if n<1:
        raise ValueError('pages start at 1')
    with (folder/'review.zlib').open('rb') as f:
        f.seek((n-1)*12000)
        data=f.read(12000)
    if not data:
        raise ValueError('page beyond end')
    print('REVIEW_PART',n,hashlib.sha256(data).hexdigest(),base64.b64encode(data).decode())

if __name__=='__main__':
    here=Path(__file__).resolve().parent
    if sys.argv[1:]==['pack']:
        archive(here)
        page(here,1)
    elif len(sys.argv)==3 and sys.argv[1]=='page':
        page(here,int(sys.argv[2]))
    else:
        raise SystemExit('use pack or page N')
