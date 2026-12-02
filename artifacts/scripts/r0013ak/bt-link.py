"""Offline, read-only search for input sections behind the shipped bt-service textrels."""
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zlib
import base64

WS = Path("/home1/chengkai/vd-tree/workspace")
TEMP = WS / "temp"
OFF = "37777148"
F = TEMP / "pm0013f-review.HgSjf0"
SCAN = TEMP / "pm0013ac-read.lFqRpQ"
ELF_SHA = "f6ad56888c92d4916ca1c606d1039df8704ca7d7d20aa94aae7b625764f2e0a8"
LEDGER_SHA = "214ebea084b17aaf38ea112065f6738ea2fd0efdda596efdc5e12448d637af9e"
ADDR = r"(?:0x)?[0-9a-fA-F]+"
def cmd(*args):
    p = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace",timeout=120)
    if p.returncode: raise ValueError(str(args[0])+" "+p.stderr[:180])
    return p.stdout

def build_id(path):
    match = re.search(r"Build ID: ([a-f0-9]+)", cmd("readelf","-nW",path))
    return match[1] if match else None

def map_rows(lines):
    # GNU BFD/gold can wrap long input-section names onto the preceding line.
    section = None
    for lineno,line in enumerate(lines,1):
        m = re.fullmatch(r"\s*("+ADDR+r")\s+"+ADDR+r"\s+("+ADDR+r")\s+\d+\s+(.+?):\((\.[^)]*)\)\s*",line)
        if m:
            yield lineno,int(m[1],16),int(m[2],16),m[3].strip(),m[4]
        m = re.fullmatch(r"\s+(?:(\.\S+)\s+)?(0x[0-9a-fA-F]+)\s+(0x[0-9a-fA-F]+)\s+(.+?(?:\.o|\.a\([^)]*\.o\)))\s*",line)
        if m and (m[1] or section):
            yield lineno,int(m[2],16),int(m[3],16),m[4].strip(),m[1] or section
        label = re.fullmatch(r"\s+(\.\S+)\s*",line)
        section = label[1] if label else None

def candidates(bid):
    errors=[]; maps=[]; logs=[]; elfs=[]; rpms=[]
    skip={".git","node_modules",".cache","proc","sys","dev"}
    for directory,dirs,names in os.walk(WS, onerror=lambda e:errors.append(str(e))):
        dirs[:]=[n for n in dirs if n not in skip]
        d=Path(directory)
        scope=bool(re.search(r'bluetooth[-_]frwk|bt-service',str(d),re.I))
        for n in names:
            p=d/n
            if (n in ('bt-service','bt-service.debug') or n.startswith('bt-service-') and n.endswith('.debug')
                or (d.name==bid[:2] and n==bid[2:]+'.debug')):elfs.append(p)
            if 'bluetooth-frwk' in n and 'debuginfo' in n and n.endswith('.rpm'):rpms.append(p)
            if (scope or 'bt-service' in n) and n.lower().endswith(('.map','.map.gz','.linkmap','.map.txt')):maps.append(p)
            if (scope and (n in ('link.txt','build.ninja','log.txt','compile_commands.json','.ninja_log') or n.endswith('.log'))
                or n in ('gbs.log','_log') or ('bluetooth' in n and n.endswith('.log'))):logs.append(p)
    return maps,logs,elfs,rpms,errors

def main():
    ledger=Path(__file__).with_name('37564293-37777148-hits.tsv')
    if hashlib.sha256(ledger.read_bytes()).hexdigest()!=LEDGER_SHA:raise ValueError('ledger SHA')
    with ledger.open() as f:
        sites=sorted(int(r['target_va'],16) for r in csv.DictReader(f,delimiter='\t') if
                     r['path']=='/usr/bin/bt-service' and r['relocation']=='R_ARM_RELATIVE' and r['Official_count']=='1')
    if len(set(sites))!=26:raise ValueError("audit sites")
    root=Path(json.loads((F/'partitions.json').read_bytes())[OFF+'/platform']['root']).resolve(strict=True)
    elf=(root/'usr/bin/bt-service').resolve(strict=True)
    if not elf.is_relative_to(F) or hashlib.sha256(elf.read_bytes()).hexdigest()!=ELF_SHA:raise ValueError('shipped ELF SHA')
    bid=build_id(elf)
    if not bid:raise ValueError('missing build ID')
    work=Path(tempfile.mkdtemp(prefix='pm0013ak-bt.',dir=TEMP))
    print('WORKDIR',work,'OFFICIAL_BUILD_ID',bid,flush=True)
    maps,logs,elfs,rpms,errors=candidates(bid)
    # Only treat a log as a build log when it contains this exact executable or
    # its target. Extract archive/object diagnostics separately from recipes.
    lines_found=[]
    for log in logs:
        if not log.is_file():continue
        try:
            if log.stat().st_size>32<<20 and not re.search(r'bt-service|bluetooth[-_]frwk',str(log),re.I):
                # Stream an exact target prefilter in grep, avoiding huge Python buffers.
                if subprocess.run(['grep','-qF','bt-service',log]).returncode!=0:continue
            with log.open(errors='replace') as f:
                prev=''
                for n,line in enumerate(f,1):
                    if ('bt-service' in line and re.search(r'(?:^|\s)-o\s|\bLinking\b|(?:-Map|--print-map)',line)
                        or re.search(r'bt-service|bluetooth[-_]frwk',str(log),re.I) and re.search(r'warning: relocation|creating DT_TEXTREL|read.only section',line,re.I)):
                        lines_found.append((str(log),n,prev.strip()[-600:],line.strip()[:10000]))
                        for v in re.findall(r'(?:-Map(?:=|,|\s+)|--Map=)([^,\s"\x27]+)',line):
                            p=Path(v)
                            for base in [log.parent,*[q.parent for q in elfs if q.name=='bt-service']]:
                                mp=(base/p).resolve()
                                if mp.is_relative_to(WS) and mp.is_file():maps.append(mp)
                    prev=line
        except OSError as exc:errors.append(str(exc))
    debug=[]
    for p in set(elfs+[elf]):
        try:
            if p.is_file() and build_id(p)==bid:debug.append(p)
        except (OSError,ValueError):continue
    # Inspect a retained split-debug RPM without installing it. Extract only the
    # selected debug member into this workspace. Accept only the same build ID.
    for i,rpm in enumerate(sorted(set(rpms))):
        try:
            names=cmd('rpm','-qpl',rpm).splitlines()
            members=[n for n in names if re.search(r'/bt-service(?:-[^/]*)?\.debug$',n) or n.endswith('/'+bid[:2]+'/'+bid[2:]+'.debug')]
            for j,member in enumerate(members):
                # GNU cpio emits a single regular member to stdout. Build-ID
                # symlinks may be empty; the independent ELF check filters them.
                p=work/f'debug-{i}-{j}'
                with p.open('wb') as f, subprocess.Popen(['rpm2cpio',rpm],stdout=subprocess.PIPE) as feeder:
                    sub=subprocess.run(['cpio','--quiet','-i','--to-stdout','.'+member],stdin=feeder.stdout,stdout=f,stderr=subprocess.DEVNULL)
                    feeder.stdout.close(); feeder.wait()
                if not sub.returncode and p.stat().st_size and build_id(p)==bid:debug.append(p)
        except (OSError,ValueError) as exc:errors.append(str(exc))
    traces={}
    for p in sorted(set(debug)):
        trace=cmd('addr2line','-a','-f','-C','-e',p,*(hex(v) for v in sites))
        if p==elf or any(v.strip() not in ('??','??:0','??:?') and not v.startswith('0x') for v in trace.splitlines()):
            traces[str(p)]=trace.splitlines()
    mapped=[]
    import gzip
    for mp in sorted(set(maps)):
        if not mp.resolve().is_relative_to(WS) or not mp.is_file():continue
        try:
            op=gzip.open if mp.name.endswith('.gz') else open
            with op(mp,'rt',errors='replace') as f:
                for n,start,size,obj,sec in map_rows(f):
                    if not size:continue
                    for v in sites:
                        if start<=v and v+4<=start+size:
                            mapped.append([str(mp),n,hex(v),obj,sec,hex(start),size])
        except OSError as exc:errors.append(str(exc))
    # Map addresses alone do not authenticate a map. Return map path, adjacent
    # linked ELF identity and link command so PM can establish provenance.
    receipts={}
    for mp in sorted(set(v[0] for v in mapped)):
        m=Path(mp); siblings=[v for v in debug if v.name=='bt-service' and v.parent==m.parent]
        receipts[mp]=[str(v) for v in siblings]
    report=dict(build_id=bid,sha256=ELF_SHA,sites=[hex(v) for v in sites],link_rows=lines_found,
                map_hits=mapped,adjacent_id_matched_elf=receipts,addr2line=traces,
                candidate_maps=[str(p) for p in sorted(set(maps))],errors=errors)
    raw=json.dumps(report,sort_keys=True).encode()
    (work/'attribution.json').write_bytes(raw)
    print('RESULT',len(set(maps)),'maps',len(mapped),'matching input-section rows',len(lines_found),'log lines',len(traces),'symbol contexts',len(errors),'read errors')
    enc=base64.b64encode(zlib.compress(raw,9)).decode()
    chunks=[enc[n:n+12000] for n in range(0,len(enc),12000)]
    for i,part in enumerate(chunks):
        (work/f'part-{i+1:04d}.txt').write_text(part+'\n')
    print('PACKET_SHA',hashlib.sha256(raw).hexdigest(),'PARTS',len(chunks))
    for i,part in enumerate(chunks[:4]):print('PART',i+1,part)
    if len(chunks)>4:print('READ_MORE',f"cd {work} && cat part-0005.txt",'through',f'part-{len(chunks):04d}.txt')
if __name__=='__main__':main()
