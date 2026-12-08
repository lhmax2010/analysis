"""Read retained kernel ELF symbols and Official product metadata. No board access."""
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.parse import urlsplit
from urllib.request import urlopen

WS = Path('/home1/chengkai/vd-tree/workspace')
IDS = {'Dprime': 'f2dec1e9541b77905a21e09c89f62ca80f739d5a',
       'B': 'f675e88dca380568fafb497e900b4ed0e72f2410',
       'A': '226428f8c699da0c5d6c31efa58c3d51a7c4849e'}
POINTS = 'c05e5d64 c05e5d48 c05ed370 c05d7bac c05d7ae8 c05d6d6c c01a92f4 c01a94c4 c01a9500 c0008320'.split()
LEDGER_HASH = '18aafbe4a874a0f230aea32688a7e44c225efaccc08c2a6e5d09f1d3eec2d19e'
BASE = '/priv/168.219.236.43:81/PRV/builds/b710/19558710/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261207.3/'

def output(*args):
    return subprocess.check_output(args, text=True, errors='replace', stderr=subprocess.DEVNULL)

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()

def matches_name(name):
    return name == 'vmlinux' or name.startswith(('vmlinux.', 'vmlinux-')) or name in {s[2:]+'.debug' for s in IDS.values()}

def inspect(path, catalog):
    try:
        with path.open('rb') as f:
            if f.read(4) != b'\x7fELF':
                return
        notes = set(re.findall(r'Build ID: ([0-9a-f]+)',output('readelf','-nW',path)))
        label = next((k for k,v in IDS.items() if notes=={v}), None)
        if not label:
            return
        symbols = []
        for line in output('nm','-S','-n','--defined-only',path).splitlines():
            fields = line.split(None,3)
            if len(fields)==4 and fields[2] in ('t','T','W','w'):
                symbols.append((int(fields[0],16),int(fields[1],16),fields[3]))
        if symbols:
            sections = output('readelf','-SW',path)
            score = ('.debug_line ' in sections or '.zdebug_line ' in sections, len(symbols))
            if label not in catalog or score > catalog[label][0]:
                catalog[label] = (score,path,symbols)
    except (OSError,ValueError,subprocess.CalledProcessError) as exc:
        print('ELF_READ_HOLD',path,str(exc)[:120])

def package(path,dest,catalog):
    names = [n for n in output('rpm','-qpl',path).splitlines() if matches_name(Path(n).name)]
    for name in names:
        with tempfile.NamedTemporaryFile(dir=dest,delete=False) as out:
            with subprocess.Popen(['rpm2cpio',path],stdout=subprocess.PIPE) as rpm:
                result = subprocess.run(['cpio','--quiet','-i','--to-stdout','.'+name,name.lstrip('/')],
                                        stdin=rpm.stdout,stdout=out)
                rpm.stdout.close()
                if rpm.wait() or result.returncode:
                    raise ValueError('RPM decode failed for '+str(path))
        print('RPM_MEMBER',str(path),name,out.name)
        inspect(Path(out.name),catalog)

def published(dest,catalog):
    ledger=WS/'temp/pm0013bc-identity.q04LEh/37992177/rpm-identities.tsv'
    if digest(ledger)!=LEDGER_HASH:
        raise ValueError('retained D-prime ledger SHA-256 mismatch')
    with ledger.open() as f:
        rows=[r for r in csv.DictReader(f,delimiter='\t') if r['name'].startswith('tztv-kernel')
              and any(tag in r['name'] for tag in ('debuginfo','debug-info','devel')) and r['arch'] in ('armv7l','noarch')]
    print('DPRIME_DEBUG_PACKAGE_CANDIDATES',len(rows))
    for row in rows:
        u=urlsplit(row['url'])
        if u.hostname!='repos.vd.sec.samsung.net' or not u.path.startswith(BASE) or '..' in u.path:
            print('OUT_OF_PUBLICATION',row['name'])
            continue
        rpm=dest/Path(u.path).name
        with urlopen(row['url'],timeout=35) as response,rpm.open('xb') as out:
            if response.geturl()!=row['url']:
                raise ValueError('unexpected RPM redirect')
            size=0
            while chunk:=response.read(1024*1024):
                size+=len(chunk)
                if size>512*1024**2:
                    raise ValueError('RPM exceeds 512 MiB review cap')
                out.write(chunk)
        if digest(rpm)!=row['sha256']:
            raise ValueError('RPM fails ledger digest')
        package(rpm,dest,catalog)

def compare_body(elf, start, size):
    # A separate DWARF ELF can have a NOBITS placeholder for kernel text.
    for line in output('readelf','-SW',elf).splitlines():
        match=re.search(r'\[\s*\d+\]\s+\S+\s+PROGBITS\s+([0-9a-f]+)\s+([0-9a-f]+)\s+([0-9a-f]+)\s+\S+\s+(\S+)',line,re.I)
        if not match or 'X' not in match[4]:
            continue
        addr,offset,length=(int(match[i],16) for i in (1,2,3))
        if not (addr<=start and start+size<=addr+length):
            continue
        with elf.open('rb') as f:
            f.seek(offset+start-addr)
            data=f.read(size)
        if len(data)!=size:
            return 'short read',None
        body_hash=hashlib.sha256(data).hexdigest()
        for tool in ('llvm-objdump','arm-linux-gnueabihf-objdump','arm-linux-gnueabi-objdump','objdump'):
            if not shutil.which(tool):
                continue
            try:
                asm=output(tool,'-d','--start-address='+hex(start),'--stop-address='+hex(start+size),elf)
            except subprocess.CalledProcessError:
                continue
            if re.search(r'^\s*[0-9a-f]+:\s+[0-9a-f]{2}',asm,re.M):
                helpers=sorted(set(re.findall(r'\bb(?:l|lx)?(?:\.w)?\s+[^\n<]*<(OUTLINED_FUNCTION_[^>+]+)',asm)))
                return body_hash,helpers
        return body_hash,None
    return 'executable bytes unavailable',None

def report(catalog):
    for label in IDS:
        if label not in catalog:
            print('SYMBOL_HOLD',label,IDS[label])
            continue
        _,p,syms=catalog[label]
        print('MATCHED',label,IDS[label],digest(p),p)
        if label!='Dprime':
            continue
        for text in POINTS:
            pc=int(text,16)
            hits=[(name,pc-a) for a,n,name in syms if a<=pc<a+n]
            line=output('addr2line','-e',p,'0x'+text).strip()
            print('FRAME',text,json.dumps(hits),line,'outlined',any('OUTLINED_FUNCTION_' in h[0] for h in hits) if hits else 'unknown')
        pc=int(POINTS[0],16)
        targets={name for a,n,name in syms if a<=pc<a+n}
        for tag,(_,elf,table) in catalog.items():
            for a,n,name in table:
                if name in targets and n:
                    body,helpers=compare_body(elf,a,n)
                    print('FUNCTION',tag,name,hex(a),n,body,'direct_helper_targets',json.dumps(helpers))

def main():
    dest=Path(tempfile.mkdtemp(prefix='pm0013bf-symbols.',dir=WS/'temp'))
    print('WORKDIR',dest,flush=True)
    catalog={}
    candidates=[]
    # Check the matching GNU note in every candidate, including RPM members.
    for top in [WS/'qb-evidence',WS/'temp']:
        for folder,dirs,files in os.walk(top):
            dirs[:]=[d for d in dirs if d not in {'.git','node_modules','.cache'} and Path(folder,d)!=dest]
            for n in files:
                if matches_name(n):
                    inspect(Path(folder,n),catalog)
                elif n.endswith('.rpm') and 'tztv-kernel' in n and 'debuginfo' in n:
                    candidates.append(Path(folder,n))
    for p in candidates:
        try:
            package(p,dest,catalog)
        except (OSError,ValueError,subprocess.SubprocessError) as exc:
            print('PACKAGE_HOLD',p,str(exc)[:140])
    if 'Dprime' not in catalog or not catalog['Dprime'][0][0]:
        try:
            published(dest,catalog)
        except (OSError,ValueError,subprocess.SubprocessError) as exc:
            print('PUBLICATION_HOLD',str(exc)[:180])
    report(catalog)

if __name__=='__main__':
    main()
