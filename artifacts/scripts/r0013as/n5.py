"""N5 delivery proof for shipped Clang CUs and separately identified invariant inputs."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import shlex
import subprocess

OPT = re.compile(r'-O(?:[0-3gsz]|fast)?$')
SUFFIX = ('.c','.cc','.cxx','.cpp','.C','.c++')
DIE = re.compile(r'^\s*<(\d+)><[^>]+>:.*?Abbrev Number: (\d+)(?: \((\w+)\))?')
ATTR = re.compile(r'\bDW_AT_(producer|comp_dir|name)\s*:\s*(.*)$')


def units(data):
    current = None
    for line in data.splitlines():
        m = DIE.match(line)
        if m:
            if current is not None:
                yield tuple(current.get(k,'') for k in ('name','comp_dir','producer'))
            current = {} if m[1]=='0' and m[3]=='DW_TAG_compile_unit' else None
        elif current is not None and (m:=ATTR.search(line)):
            value = re.sub(r'^(?:\([^)]*\):?\s*)+', '', m[2])
            current[m[1]]=value
    if current is not None:
        yield tuple(current.get(k,'') for k in ('name','comp_dir','producer'))


def read_units(path):
    p=subprocess.run(['readelf','--wide','--debug-dump=info','--dwarf-depth=1',str(path)],
                     capture_output=True,text=True,errors='replace')
    if p.returncode:raise ValueError('DWARF read failed '+str(path))
    return list(units(p.stdout))


def levels(words):
    return [v for v in words if OPT.fullmatch(v)]


def argv_check(lines, expected):
    hist=Counter()
    gaps=[]
    for line in lines:
        a=shlex.split(line)
        if len(a)<4 or a[0]!='PM12_DRIVER' or a[1] not in ('compile','compile-link'):continue
        if not any(t.endswith(SUFFIX) for t in a) or re.search(r'cmTC_|conftest|CompilerId',line):continue
        o=levels(a)
        level=o[-1] if o else 'default'
        hist[level]+=1
        if expected and level!=expected:gaps.append(line)
    return dict(counts=hist,gaps=gaps)


def candidates(folder,label):
    """Identify actual object/archive bytes in resolved absolute linker inputs."""
    roots=list((folder/label/'GBS-ROOT/local/BUILD-ROOTS').glob('scratch.armv7l.*'))
    if len(roots)!=1:return
    root=roots[0].resolve()
    proof=folder/'p4-source-proof.json'
    staged=defaultdict(list)
    if proof.is_file():
        for name,row in json.loads(proof.read_bytes())['manifest'].items():
            if name.endswith(('.a','.o')):staged[(row['size'],row['md5'])].append(name)
    seen=set()
    for line in (folder/label/'link-argv.txt').read_text().splitlines():
        words=shlex.split(line)
        for token in words:
            if not token.startswith('/') or not token.endswith(('.a','.o')):continue
            p=root/token.lstrip('/')
            p=p.resolve()
            if p in seen or not p.is_relative_to(root) or not p.is_file() or p.suffix not in ('.a','.o'):continue
            seen.add(p)
            rel=p.relative_to(root)
            b=p.read_bytes();sha=hashlib.sha256(b).hexdigest()
            if rel.parts[:2]==('usr','lib') or rel.parts[:1]==('lib',):
                yield 'root:'+str(rel),p,sha
            else:
                for name in staged.get((len(b),hashlib.md5(b).hexdigest()),[]):
                    yield 'P4:'+name,p,sha


def check(folder,lanes,out=None):
    out=out or folder
    data={}; foreign={}; outputs={}; scope={}
    for label,lane in lanes.items():
        expected='-Os' if label=='treatment' else None
        args=argv_check((folder/label/'driver-argv.txt').read_text().splitlines(),expected)
        proof=lane['delivery']
        gaps=[]; langs=Counter(); records=[]; others=Counter()
        outputs[label]=set(); scope[label]=Counter()
        for elf in lane['metrics']['files']:
            ident=(elf['rpm'],elf['path']); outputs[label].add(ident)
            rows=read_units(Path(elf['debug_file']))
            if not rows:gaps.append([ident,'no CU'])
            for name,comp,producer in rows:
                if not name or not producer:gaps.append([ident,'missing CU identity',name])
                if 'clang' in producer.lower():
                    scope[label][(*ident,name,comp,'clang')]+=1
                    opts=levels(producer.split());langs['clang']+=1
                    if expected and (not opts or opts[-1]!=expected):gaps.append([ident,name,'effective CU option',opts])
                elif 'GNU AS' in producer:
                    scope[label][(*ident,name,comp,producer)]+=1
                    langs['assembler']+=1
                else:
                    langs['foreign']+=1
                    others[(*ident,name,comp,producer)]+=1
                records.append([*ident,name,comp,producer])
        sources=defaultdict(set)
        wanted={key[2:] for key in others}
        if wanted:
            for origin,p,sha in candidates(folder,label):
                for u in wanted.intersection(read_units(p)):sources[u].add((origin,sha))
        foreign[label]=(others,sources)
        ok=(bool(args['counts']) and not args['gaps'] and bool(langs['clang']) and not gaps and
            not lane['error'] and not proof['missing_dwarf_elfs'] and not proof['response_unresolved'] and
            proof['relevant_links']>0 and proof['treated_links']==proof['relevant_links'])
        data[label]=dict(ok=ok,argv=args,kinds=langs,cu=records,gaps=gaps)
    left,ls=foreign['baseline'];right,rs=foreign['treatment']
    holds=[];fixed=[];sqlite_evidence={}
    for k in sorted(left.keys()|right.keys()):
        match=sorted(ls.get(k[2:],set()) & rs.get(k[2:],set()))
        if not match and left[k]==right[k]==1 and k[:3]==('org.tizen.webserver','/usr/apps/org.tizen.webserver/bin/liblighttpd.so','sqlite3.c'):
            from sqlite import compare
            try:
                sqlite_evidence=compare(folder,k,out,read_units)
                match=[('linked sqlite3.o '+sqlite_evidence['kind'],sqlite_evidence['sha256'])]
            except (ValueError,OSError,subprocess.SubprocessError) as exc:
                sqlite_evidence={'hold':str(exc)}
        if left[k]!=right[k] or not match:holds.append([k,left[k],right[k],match])
        else:fixed.append([k,match])
    scope_diff=[(k,scope['baseline'][k],scope['treatment'][k]) for k in sorted(scope['baseline'].keys()|scope['treatment'].keys()) if scope['baseline'][k]!=scope['treatment'][k]]
    ok=not scope_diff and all(row['ok'] for row in data.values()) and outputs['baseline']==outputs['treatment'] and not holds
    report=dict(lanes=data,sqlite=sqlite_evidence,scope_diff=scope_diff,invariant_inputs=fixed,unproved_inputs=holds,passed=ok)
    (out/'n5-cu-proof.json').write_text(json.dumps(report,indent=1))
    return {'pass':ok,'lanes':{label:{k:v for k,v in row.items() if k!='cu'} for label,row in data.items()},
            'sqlite':sqlite_evidence,'cu_scope_differences':len(scope_diff),'matched_foreign':len(fixed),'held_foreign':len(holds),'proof':str(out/'n5-cu-proof.json')}


if __name__=='__main__':
    import sys
    folder=Path(sys.argv[1]).resolve(strict=True)
    # Standalone review must write in the new workspace, preserving the retained run.
    import tempfile
    out=Path(tempfile.mkdtemp(prefix='pm0013as-cu.',dir=folder.parents[1]))
    lanes={k:json.loads((folder/k/'lane.json').read_bytes()) for k in ('baseline','treatment')}
    result=check(folder,lanes,out)
    print('WORKDIR',out)
    print('N5_RETAINED',result['pass'],'paired_inputs',result['matched_foreign'],'unproved',result['held_foreign'])
    print("SQLITE",json.dumps(result["sqlite"],sort_keys=True))
    import base64,zlib
    raw=(out/'n5-cu-proof.json').read_bytes()
    packet=base64.b64encode(zlib.compress(raw,9)).decode()
    page=out/'n5.packet'
    page.write_text(''.join('N5_PART '+str(n//12000+1)+' '+packet[n:n+12000]+'\n' for n in range(0,len(packet),12000)))
    print('N5_PACKET',hashlib.sha256(raw).hexdigest(),'parts',(len(packet)+11999)//12000,"read: sed -n '1p'",page)
