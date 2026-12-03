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
    matches=[];reasons=set()
    for l in (lane/'link-argv.txt').read_text().splitlines():
        a=shlex.split(l)
        if '-o' not in a or a.index('-o')+1>=len(a):continue
        archives={v for v in a if Path(v).name in ('libsqlite3.a','sqlite3.o')}
        if not archives:continue
        dest=Path(a[a.index('-o')+1])
        # Native libtool can print a relative -o .libs/lighttpd. Derive its
        # CWD from an extant output whose build ID also matches the installed ELF.
        paths=[root/str(dest).lstrip('/')] if dest.is_absolute() else build.rglob(dest.name)
        for candidate in paths:
            if not candidate.is_file():continue
            candidate=candidate.resolve()
            if not candidate.is_relative_to(build):continue
            if dest.is_absolute():cwd=None
            else:
                if '..' in dest.parts or candidate.parts[-len(dest.parts):]!=dest.parts:continue
                cwd=candidate.parents[len(dest.parts)-1]
            if candidate.read_bytes()[:4]!=b'\x7fELF' or build_id(candidate)!=bid:continue
            for v in archives:
                p=Path(v)
                if not p.is_absolute() and cwd is None:continue
                src=((root/str(p).lstrip('/')) if p.is_absolute() else cwd/p).resolve()
                if not src.is_relative_to(build) or not src.is_file():continue
                if src.suffix=='.a':
                    names=subprocess.check_output(['ar','t',src],text=True).splitlines()
                    if names.count('sqlite3.o')!=1:continue
                    data=subprocess.check_output(['ar','p',src,'sqlite3.o'])
                else:data=src.read_bytes()
                standalone=srcdir/'sqlite3.o'
                if standalone.exists() and sha(standalone.read_bytes())!=sha(data):
                    raise ValueError('loose sqlite3.o differs from member on final link')
                obj,rec=object_info(data,out,lane.name,unit,read_units)
                rec.update(input=str(src.relative_to(root)),output=str(candidate.relative_to(root)),build_id=bid,
                           link_argv_sha256=sha(l.encode()),loose_check=standalone.exists())
                matches.append((obj,rec))
        reasons.add(str(dest))
    if len({x[1]['sha256'] for x in matches})!=1:
        raise ValueError('no unique SQLite object on link to installed build ID; link outputs '+repr(sorted(reasons)[:12]))
    return matches[0]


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
