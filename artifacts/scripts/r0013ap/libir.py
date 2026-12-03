"""Compare installed aliases in the two retained PRD partitions, including non-code metadata."""
import hashlib
import json
from pathlib import Path
import struct
import subprocess

T=Path('/home1/chengkai/vd-tree/workspace/temp')
PINS={'37564293':('pm0013ac-read.lFqRpQ','6681d02de9f141e6ac6d8fa4b0327e5914943b72fa2c5142db47efbe89716d45','41270b5d03d70a5eeacc220724100b5642586bced263b78625b1118763cb5bde'),
      '37777148':('pm0013f-review.HgSjf0','5a372a66901548daaa9ffb8464823224c2e485a97cf497a9a127d2abbb801c96','fbcffd027c80dc8fe54fd4e5c78c6953a27c342bbbf02fa2991aea8be96b2bb1')}
sha=lambda b:hashlib.sha256(b).hexdigest()


def members(data):
    if data[:6]!=b'\x7fELF\x01\x01':raise ValueError('expected LE ELF32')
    shoff=struct.unpack_from('<I',data,32)[0]
    ents,count,strings=struct.unpack_from('<3H',data,46)
    sh=[struct.unpack_from('<10I',data,shoff+i*ents) for i in range(count)]
    names=data[sh[strings][4]:][:sh[strings][5]]
    sections={}
    for name,typ,flags,addr,off,size,*_ in sh:
        n=names[name:names.index(b'\0',name)].decode()
        if n in sections:raise ValueError('duplicate section '+n)
        sections[n]=(typ,flags,addr,off,size,sha(b'' if typ==8 else data[off:off+size]))
    return sections


for qb,(job,*hashes) in PINS.items():
    r=json.loads((T/job/'partitions.json').read_bytes())[qb+'/prd']
    root=Path(r['root']).resolve(strict=True)
    if not root.is_relative_to(T/job) or r['fsck']!='passed':raise ValueError('partition identity')
    pair=[]
    for name,digest in zip(('libir.so','libir.so.1'),hashes):
        f=root/'usr/lib'/name;data=f.read_bytes()
        if f.is_symlink() or sha(data)!=digest:raise ValueError('file identity '+name)
        sections=members(data);pair.append((data,sections))
        print('LIBIR',qb,name,'bytes',len(data),'text',sections['.text'][4],digest)
        for line in subprocess.check_output(['readelf','-dW',f],text=True).splitlines():
            if '(SONAME)' in line or '(NEEDED)' in line:print('DYNAMIC',name,line.strip())
    (x,a),(y,b)=pair
    print('FILE_DIFF',qb,'different_byte_positions',sum(i!=j for i,j in zip(x,y))+abs(len(x)-len(y)))
    for k in sorted(a.keys()|b.keys()):
        left=a.get(k);right=b.get(k)
        if left!=right:print('SECTION_DIFF',qb,k,'type_flags_va_offset_size_sha',left,right)
