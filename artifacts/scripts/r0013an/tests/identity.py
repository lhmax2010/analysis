"""Run with Python 3.10 and TMPDIR set to a workspace scratch directory."""
from pathlib import Path
import runpy
import struct
import tempfile

scripts=Path(__file__).resolve().parents[2]
idn=runpy.run_path(str(scripts/'r0013an/identity.py.txt'))
secs=runpy.run_path(str(scripts/'r0004/image_mode_scan.py.txt'))['secs_of']

def elf(path,stamp,bid,text=b'code',tail=b'!'):
    t=stamp.encode()
    b=b'Linux version 6.12.60 (clang) # SMP PREEMPT '+t+b'\n\0'
    u=b'Linux\0localhost\0# SMP PREEMPT '+t+b'\0'
    notes=struct.pack('<III',4,20,3)+b'GNU\0'+bid
    names=['','.text','.rodata','.data','.notes','.bss','.debug_info','.shstrtab','.symtab','.strtab']
    shstr=b''.join(n.encode()+b'\0' for n in names)
    symstr=b'\0linux_banner\0init_uts_ns\0'
    syms=bytes(16)+struct.pack('<IIIBBH',1,0x2000,len(b),17,0,2)+struct.pack('<IIIBBH',14,0x3000,len(u),17,0,3)
    pos=52;body=b''; sh=[bytes(40)]
    for name,typ,flags,addr,raw,size,link,info,es in [
      ('.text',1,6,0x1000,text,4,0,0,0),('.rodata',1,2,0x2000,b+tail,len(b)+1,0,0,0),('.data',1,3,0x3000,u,len(u),0,0,0),
      ('.notes',7,2,0x4000,notes,len(notes),0,0,0),('.bss',8,3,0x5000,b'',80,0,0,0),('.debug_info',1,0,0,bid,20,0,0,0),
      ('.shstrtab',3,0,0,shstr,len(shstr),0,0,0),('.symtab',2,0,0,syms,len(syms),9,1,16),('.strtab',3,0,0,symstr,len(symstr),0,0,0)]:
        sh.append(struct.pack('<10I',shstr.index(name.encode()+b'\0'),typ,flags,addr,pos,size,link,info,1,es))
        body+=raw;pos+=len(raw)
    ident=b'\x7fELF\x01\x01\x01'+bytes(9)
    path.write_bytes(ident+struct.pack('<HHIIIIIHHHHHH',2,40,1,0x1000,0,pos,0,52,0,0,40,len(sh),7)+body+b''.join(sh))
with tempfile.TemporaryDirectory() as tmp:
    t=Path(tmp)
    p=t/'test-elfA';q=t/'test-elfB';stamp='Wed Dec  2 15:01:56 UTC 2026'
    elf(p,stamp,b'a'*20); arows=idn['details'](p,secs)
    elf(q,stamp.replace('01:56','30:39'),b'b'*20)
    idn['compare'](arows,idn['details'](q,secs))
    for opts in (dict(tail=b'?'), dict(text=b'colD')):
        elf(q,stamp,b'a'*20,**opts)
        try:idn['compare'](arows,idn['details'](q,secs))
        except ValueError:pass
        else:raise AssertionError('allocated change accepted')
print('PASS ARM ELF32 section identity and metadata bounds')
