"""Export one retained file in digest-checked terminal pages."""
import base64
import hashlib
from pathlib import Path
import sys
import zlib

def main():
    command,path,*rest=sys.argv[1:]
    path=Path(path)
    if command=='pack':
        digest=hashlib.sha256();stream=zlib.compressobj();size=0
        target=Path(str(path)+'.zlib')
        with path.open('rb') as src,target.open('xb') as out:
            for chunk in iter(lambda:src.read(1<<20),b''):
                digest.update(chunk);size+=len(chunk);out.write(stream.compress(chunk))
            out.write(stream.flush())
        print('PACKET_SHA256',digest.hexdigest(),'bytes',size,'pages',(target.stat().st_size+23999)//24000)
        print('EXPORT python3 -B',Path(__file__).resolve(),'page',target.resolve(),'1')
    elif command=='page':
        num=int(rest[0])
        if num<1:raise ValueError('page starts at one')
        with path.open('rb') as f:f.seek((num-1)*24000);data=f.read(24000)
        if not data:raise ValueError('empty page')
        print('PART',num,hashlib.sha256(data).hexdigest(),base64.b64encode(data).decode())
    else:raise ValueError('use pack or page')
if __name__=='__main__':main()
