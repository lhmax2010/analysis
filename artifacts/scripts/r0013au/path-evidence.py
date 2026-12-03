"""Join every observed linker/fortify loss to its exact binaries and retained spec leads."""
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile
import zlib

from summary import T, census, losses

JOBS = {'gcc':('37564293','pm0013ac-read.lFqRpQ'), 'llvm':('37777148','pm0013f-review.HgSjf0')}
FIELDS = re.compile(r'FORTIFY_SOURCE|(?:LD|CXX|C)FLAGS|optflags|(?:^|[^a-z])(?:no)?relro\b|-z[, ]+(?:now|lazy|norelro|relro)|-fuse-ld|nostdlib|\b-static\b',re.I)


def inspect(p):
    s=subprocess.check_output(['readelf','-WhldS','--dyn-syms',p],text=True,errors='replace')
    # Retain only undefined symbols. Exclude the empty UND table entry.
    imports={line.split()[7].split('@')[0] for line in s.splitlines()
             if re.match(r'^\s*\d+:',line) and len(line.split())>=8 and line.split()[6]=='UND'}
    return dict(type=re.search(r'^\s*Type:\s+(\S+)',s,re.M)[1],
                relro=bool(re.search(r'^\s*GNU_RELRO\s',s,re.M)),
                dynamic=bool(re.search(r'^\s*DYNAMIC\s',s,re.M)),
                now=bool(re.search(r'\(BIND_NOW\)|\((?:FLAGS|FLAGS_1)\)[^\n]*\b(?:NOW|BIND_NOW)\b',s)),
                slots=[line.strip() for line in s.splitlines() if re.search(r'\]\s+\.(?:got(?:\.plt)?|dynamic|data\.rel\.ro)\s',line)],
                imports=sorted(imports))


def main():
    work=Path(tempfile.mkdtemp(prefix='pm0013au-paths.',dir=T))
    parity,_,_=census()
    lost=losses(parity)
    parts={role:json.loads((T/job/'partitions.json').read_bytes()) for role,(_,job) in JOBS.items()}
    results={}
    for category,count in [('relro',28),('now',2),('fortify',34)]:
        if sum(map(len,lost[category].values()))!=count:
            raise ValueError('cohort '+category)
        for owner,rows in lost[category].items():
            for row in rows:
                path=row['path']
                if path in results:
                    results[path]['losses'].append(category)
                    continue
                entry=results[path]={'owner':owner,'losses':[category]}
                for role,(qb,_) in JOBS.items():
                    prd=path.startswith('/prd/')
                    root=Path(parts[role][qb+('/prd' if prd else '/platform')]['root']).resolve()
                    p=(root/path.removeprefix('/prd/' if prd else '/')).resolve(strict=True)
                    if not p.is_relative_to(root) or hashlib.sha256(p.read_bytes()).hexdigest()!=row[role+'_sha256']:
                        raise ValueError('path identity '+role+' '+path)
                    entry[role]=inspect(p)
                    entry[role]['sha256']=row[role+'_sha256']
                a,b=entry['gcc'],entry['llvm']
                gone={v for v in a['imports'] if re.fullmatch(r'__\w+_chk',v)}-set(b['imports'])
                # These are import-level leads. Only an attributed compile/link trace establishes cause.
                entry['lost_checks']=sorted(gone)
                entry['unchecked_spelling_imported']=sorted({v[2:-4] for v in gone}&set(b['imports']))
    specdir=T/'o957/specs'
    names={x['owner'] for x in results.values()}
    notes={}
    for p in sorted(specdir.glob('*/*.spec')):
        if p.stem in names:
            b=p.read_bytes()
            notes[str(p)]={'sha256':hashlib.sha256(b).hexdigest(),'lines':[
                [i,s] for i,s in enumerate(b.decode(errors='replace').splitlines(),1) if FIELDS.search(s)]}
    for path,e in sorted(results.items()):
        a,b=e['gcc'],e['llvm']
        print('PATH',','.join(e['losses']),e['owner'],path,
              'dynamic',int(a['dynamic']),int(b['dynamic']),'lost_chk',','.join(e['lost_checks']) or '-',
              'ordinary_import',','.join(e['unchecked_spelling_imported']) or '-')
    raw=json.dumps(dict(paths=results,unqualified_specs=notes),sort_keys=True).encode()
    (work/'paths.json').write_bytes(raw)
    data=base64.b64encode(zlib.compress(raw,9)).decode()
    packet=work/'paths.packet'
    packet.write_text('\n'.join(data[i:i+12000] for i in range(0,len(data),12000))+'\n')
    print('PATHS',len(results),'specs',len(notes),'sha256',hashlib.sha256(raw).hexdigest(),
          'pages',(len(data)+11999)//12000,'export: cat',packet)

if __name__=='__main__':
    main()
