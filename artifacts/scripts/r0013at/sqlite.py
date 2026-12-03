"""Bind SQLite's link-input member to the measured liblighttpd ELF in the GBS lanes."""
import hashlib
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import tempfile

sha=lambda b:hashlib.sha256(b).hexdigest()
DSO='/usr/apps/org.tizen.webserver/bin/liblighttpd.so'


def build_id(path):
    text=subprocess.check_output(['readelf','-nW',path],text=True,errors='replace')
    ids=set(re.findall(r'Build ID: ([0-9a-f]+)',text))
    return ids.pop() if len(ids)==1 else ''


def object_info(data,out,name,unit,read_units):
    p=out/(name+'-sqlite3.o')
    p.write_bytes(data)
    if data[:6]!=b'\x7fELF\x01\x01' or data[16:20]!=b'\x01\x00\x28\x00':
        raise ValueError('not ARM32 ET_REL')
    if read_units(p).count(unit)!=1:raise ValueError('sqlite object CU signature differs from shipped CU')
    info=subprocess.check_output(['readelf','-SW',p],text=True)
    sizes=[int(x,16) for x in re.findall(r'^\s*\[\s*\d+\]\s+\S+\s+PROGBITS\s+[0-9a-f]+\s+[0-9a-f]+\s+([0-9a-f]+)\s+\S+\s+[A-Z]*X[A-Z]*\s',info,re.M|re.I)]
    if sum(sizes)==0:raise ValueError('no executable section in sqlite input')
    return p, {'sha256':sha(data),'exec_bytes':sum(sizes),'bytes':len(data)}


def linked(lane,unit,out,read_units):
    root,=(lane/'GBS-ROOT/local/BUILD-ROOTS').glob('scratch.armv7l.*')
    root=root.resolve(strict=True)
    import json
    row,=[r for r in json.loads((lane/'lane.json').read_bytes())['metrics']['files'] if r['path']==DSO]
    elf=lane/'elf-proof'/(row['sha256']+'.elf')
    bid=row['build_id']
    if not bid or sha(elf.read_bytes())!=row['sha256'] or build_id(elf)!=bid:raise ValueError('measured liblighttpd identity')
    build=root/'home/abuild/rpmbuild/BUILD'
    srcdir=(root/unit[1].lstrip('/')).resolve(strict=True)
    if not srcdir.is_relative_to(build):raise ValueError('unexpected SQLite DWARF compilation directory')
    # RPM processing can change the build ID. Identify the link input by its
    # exact output/input pair and independently match the CU in the packaged ELF.
    if read_units(Path(row['debug_file'])).count(unit)!=1:raise ValueError('packaged CU not unique')
    dest=srcdir.parent.parent/'lib/liblighttpd.so'
    archive=srcdir/'libsqlite3.a'
    loose=srcdir/'sqlite3.o'
    if not all(p.resolve().is_relative_to(build) and p.is_file() for p in (dest,archive,loose)):
        raise ValueError('missing intermediate or input in measured package build')
    receipts=[]
    for l in (lane/'link-argv.txt').read_text().splitlines():
        args=shlex.split(l)
        if '-o' not in args or args.index('-o')+1==len(args):continue
        output=args[args.index('-o')+1]
        if not output.startswith('/') or (root/output.lstrip('/')).resolve()!=dest:continue
        inputs=[v for v in args if Path(v).name in ('libsqlite3.a','sqlite3.o') or v=='-lsqlite3']
        if len(inputs)!=1 or not inputs[0].startswith('/') or (root/inputs[0].lstrip('/')).resolve()!=archive:
            raise ValueError('ambiguous SQLite input for final DSO link')
        receipts.append(sha(l.encode()))
    if not receipts:raise ValueError('no link receipt for exact DSO and SQLite archive')
    if subprocess.check_output(['ar','t',archive],text=True).splitlines()!=['sqlite3.o']:
        raise ValueError('ambiguous SQLite archive members')
    data=subprocess.check_output(['ar','p',archive,'sqlite3.o'])
    if data!=loose.read_bytes():raise ValueError('loose input differs from linked member')
    obj,rec=object_info(data,out,lane.name,unit,read_units)
    rec.update(input=str(archive.relative_to(root)),archive_sha256=sha(archive.read_bytes()),
               output=str(dest.relative_to(root)),packaged_build_id=bid,intermediate_build_id=build_id(dest),
               link_argv_sha256=sorted(set(receipts)),loose_check=True)
    return obj,rec


def compare(folder, key, out, read_units):
    # This exception applies only to this exact foreign CU in this package.
    if tuple(key[:3])!=('org.tizen.webserver',DSO,'sqlite3.c'):raise ValueError('unsupported foreign CU')
    if not key[4].startswith('GNU C17 14.2.0 ') or '-O0' not in key[4].split():raise ValueError('unexpected SQLite producer')
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        d=Path(tmp)
        a,b=[linked(folder/label,tuple(key[2:]),d,read_units) for label in ('baseline','treatment')]
        result={'baseline':a[1],'treatment':b[1]}
        if a[1]['sha256']==b[1]['sha256']:return dict(result,kind='whole-object',sha256=a[1]['sha256'])
        tool=next((p for n in ('llvm-objcopy-22','llvm-objcopy','arm-linux-gnueabi-objcopy') if (p:=shutil.which(n))),None)
        if not tool:raise ValueError('whole-object hashes differ; ARM-capable debug-strip tool unavailable')
        vals=[]
        for obj,_ in (a,b):
            dst=obj.with_suffix('.stripped')
            subprocess.run([tool,'--strip-debug',obj,dst],check=True)
            vals.append(sha(dst.read_bytes()))
        if vals[0]!=vals[1]:raise ValueError('whole and debug-stripped objects differ '+str(result)+' '+str(vals))
        return dict(result,kind='identical-after-debug-strip',sha256=vals[0])
