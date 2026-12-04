"""Collect the remaining K4 linked evidence from XT5X6I without rebuilding."""
import base64
import csv
import hashlib
import json
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path
import re
import struct
import subprocess
import zlib

ROOT = Path('/home1/chengkai/vd-tree/workspace/temp/pm0013ap-kernel.XT5X6I')
K4 = ROOT / 'K4'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def rows(name):
    with (K4 / (name + '.tsv')).open(newline='') as source:
        return list(csv.reader(source, delimiter='\t'))


def collect():
    assert digest((ROOT/'identity.json').read_bytes()) == '27cab64800bbd06ebd6d185ea897ab627b0a082e37f65ef392b1a74685f39c29'
    measure = json.loads((K4/'measurement.json').read_bytes())
    elf = (Path(measure['tree'])/'vmlinux').resolve(strict=True)
    if not elf.is_relative_to(K4):
        raise ValueError('foreign K4 ELF')
    raw = elf.read_bytes()
    if digest(raw) != measure['elf'] or raw[:6] != b'\x7fELF\x01\x01':
        raise ValueError('K4 measured ELF identity')
    shoff, = struct.unpack_from('<I',raw,32)
    stride, count, _ = struct.unpack_from('<HHH',raw,46)
    headers = [struct.unpack_from('<10I',raw,shoff+i*stride) for i in range(count)]
    maps = defaultdict(lambda: defaultdict(set))
    sym = subprocess.check_output(['readelf','-sW',elf],text=True)
    names = []
    for line in sym.splitlines():
        parts = line.split()
        if len(parts) != 8 or not parts[0].endswith(':') or not parts[6].isdigit():
            continue
        addr, section, name = int(parts[1],16),int(parts[6]),parts[7]
        if re.fullmatch(r'\$[atd](?:\..+)?',name):
            maps[section][addr].add(name[1])
        if any(s in name for s in ('__dabt_svc','do_stackoverflow','asm_store_regs_values')):
            names.append(line)
    starts = {i:sorted(values) for i,values in maps.items()}
    def state(addr):
        hits = [i for i,h in enumerate(headers) if h[2]&6==6 and h[3]<=addr<h[3]+h[5]]
        states=[]
        for i in hits:
            a=starts.get(i,[])
            j=bisect_right(a,addr)-1
            states.append(''.join(sorted(maps[i][a[j]])) if j>=0 else '?')
        return ','.join(states) or 'outside'
    counts=Counter()
    examples=defaultdict(list)
    for table,field,index,encoding,ptr,helper in rows('faults'):
        addr=int(ptr,16)&~1
        key=' '.join((table,field,encoding,state(addr)))
        counts[key]+=1
        if len(examples[key])<3:
            examples[key].append((index,ptr,helper))
    ent=[r for r in rows('entries') if r[4] not in ('a','t') or
         (r[5]!='-' and (int(r[5])==1)!=(r[4]=='t'))]
    return dict(elf_sha256=measure['elf'],symbols=names,entry_exceptions=ent,
                static=json.loads((K4/'static.json').read_bytes()),s4=dict(counts),s4_examples=dict(examples),
                dump=rows('dump-callers'),overflow=rows('overflow-callers'),body=rows('dump-body'),
                object_xrefs=(K4/'object-xrefs.txt').read_text(),source_xrefs=(K4/'source-xrefs.txt').read_text(),
                reloc_review=rows('reference-review'),thunks=rows('thunks'))


if __name__=='__main__':
    result=collect()
    raw=json.dumps(result,sort_keys=True).encode()
    encoded=base64.b64encode(zlib.compress(raw,9)).decode()
    print('K4_DETAIL',digest(raw),len(raw))
    for i in range(0,len(encoded),12000):
        print('K4_PART',1+i//12000,encoded[i:i+12000])
