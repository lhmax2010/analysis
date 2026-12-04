"""Attended diagnostic relink in the retained baseline. No compile or installation."""
import json
import hashlib
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path('/home1/chengkai/vd-tree/workspace/temp/pm0013-pkg.GMiRL6/000-EXP-Z1-bluetooth-frwk-service/baseline')
HERE = Path(__file__).resolve().parent


def spans(text):
    # GNU map input sections have leading whitespace. Long names wrap before the address.
    text = re.sub(r'^( [.]\S+)\n\s+(?=0x)', r'\1 ', text, flags=re.M)
    result = []
    for match in re.finditer(r'^ (\.\S+)\s+(0x[0-9a-fA-F]+)\s+(0x[0-9a-fA-F]+)\s+(.+?)\s*$', text, re.M):
        section, start, size, owner = match.groups()
        if re.search(r'\.o(?:\)|$)|\.a\([^()]+\)$', owner):
            result.append((int(start,16), int(size,16), section, owner))
    return result


def main():
    import runpy
    review = runpy.run_path(str(HERE/'perf-relocations.py.txt'))['elf_review']
    layout = runpy.run_path(str(HERE/'elf-scope.py.txt'))['layout']
    def load_identity(blob):
        sections, programs, _ = layout(blob)
        # RPATH, build ID, relocation tables and every allocated byte are included.
        alloc = {k: (v['addr'], v['type'], v['flags'], v['size'], v['sha256'])
                 for k,v in sections.items() if v['flags'] & 2}
        if '.note.gnu.build-id' not in alloc: raise ValueError('missing build ID')
        return programs, alloc
    recipe = json.loads((HERE/'bt-links.json').read_bytes())
    ref = ROOT/'elf-proof'/(recipe['sha256']+'.elf')
    original = ref.read_bytes()
    if hashlib.sha256(original).hexdigest() != recipe['sha256']:
        raise ValueError('baseline installed ELF identity')
    addresses = set()
    def collect(addr, reloc, origin, reasons, segs):
        if origin != 'section' and 'DYNAMIC_TARGET_EXECUTABLE' in reasons:
            addresses.add((addr,reloc))
    review(original,collect)
    if len(addresses) != 26 or any(r!='R_ARM_RELATIVE' for _,r in addresses):
        raise ValueError('target relocation set differs from 26 shipped R_ARM_RELATIVE')
    root, = (ROOT/'GBS-ROOT/local/BUILD-ROOTS').glob('scratch.armv7l.*')
    uid,gid = next(line.split(':')[2:4] for line in (root/'etc/passwd').read_text().splitlines() if line.startswith('abuild:'))
    if min(int(uid),int(gid))<=0:raise ValueError('abuild identity')
    guest=['sudo','-n','chroot','--userspec='+uid+':'+gid,'--groups='+gid,str(root)]
    tmp=subprocess.check_output(guest+['mktemp','-d','/tmp/pm0013az.XXXXXX'],text=True).strip()
    if not re.fullmatch(r'/tmp/pm0013az\.\w+',tmp):raise ValueError('guest scratch')
    for i,record in enumerate(recipe['argv']):
        args=[('--dependency-file='+tmp+'/link'+str(i)+'.d') if a.startswith('--dependency-file=') else a for a in record]
        output=tmp+'/bt'+str(i)
        args[args.index('-o')+1]=output
        shell=['/bin/sh','-c','cd "$1" && shift && exec "$@"','bt-map',recipe['cwd']]
        result=subprocess.run(guest+shell+args+['-Map='+output+'.map'],capture_output=True,text=True)
        if result.returncode:
            print('RELINK_HOLD',i,result.stderr[-1800:]);continue
        # abuild's private scratch may be mode 0700. Read with the same guest UID.
        candidate=subprocess.check_output(guest+['cat',output])
        if load_identity(candidate)!=load_identity(original):
            # Unstripped linker output can retain debug sections outside the standard strip rule.
            print('UNQUALIFIED_RELINK',i);continue
        map_bytes=subprocess.check_output(guest+['cat',output+'.map'])
        table=spans(map_bytes.decode(errors='replace'))
        rows=[]
        for address,reloc in sorted(addresses):
            owners=[(section,owner) for start,size,section,owner in table if start<=address and address+4<=start+size]
            if len(owners)!=1:raise ValueError('ambiguous or missing input at '+hex(address))
            rows.append([hex(address),reloc,*owners[0]])
        # Same absolute paths, inputs and linker. Only write to the private scratch.
        strict=subprocess.run(guest+shell+args+['-z','text'],capture_output=True,text=True)
        for row in rows:print('INPUT',*row)
        print('STRICT_RC',strict.returncode,strict.stderr[:2300])
        print('MAP_SHA256',hashlib.sha256(map_bytes).hexdigest())
        if strict.returncode==0 or 'read-only segment has dynamic relocations' not in strict.stderr:
            sys.exit('HOLD strict relink differs from recorded failure')
        return
    sys.exit('HOLD neither relink qualified; retain original inputs')
if __name__=='__main__':main()
