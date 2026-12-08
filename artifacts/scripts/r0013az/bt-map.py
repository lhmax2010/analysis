"""Attended diagnostic relink in the retained package-level build root. No compile or installation."""
import json
import hashlib
from pathlib import Path
import re
import subprocess
import sys

PACKAGE = Path('/home1/chengkai/vd-tree/workspace/temp/pm0013-pkg.GMiRL6/000-EXP-Z1-bluetooth-frwk-service')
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


def retained_inputs(package, digest):
    build_roots = package / 'GBS-ROOT/local/BUILD-ROOTS'
    roots = sorted(p for p in build_roots.glob('scratch.armv7l.*') if p.is_dir())
    if len(roots) != 1:
        raise ValueError(f'expected one shared scratch.armv7l.* under {build_roots}, found {len(roots)}')
    return roots[0], package / 'baseline/elf-proof' / (digest + '.elf')


def mismatch(reference, replay):
    expected, headers, _ = reference
    actual, new_headers, _ = replay
    diagnostics = []
    if headers != new_headers:
        index = next((i for i, (a, b) in enumerate(zip(headers, new_headers)) if a != b),
                     min(len(headers), len(new_headers)))
        diagnostics.append(f'program_header[{index // 32}] byte {index % 32}')
    # Report in baseline section order, followed by newly added sections.
    names = dict.fromkeys([*expected, *actual])
    for name in names:
        old, new = expected.get(name), actual.get(name)
        if not any(row and row['flags'] & 2 for row in (old, new)):
            continue
        if old != new:
            diagnostics.append(f'first differing allocated section {name}: baseline={old} replay={new}')
            break
    return ' | '.join(diagnostics)


def main():
    import runpy
    review = runpy.run_path(str(HERE/'perf-relocations.py.txt'))['elf_review']
    layout = runpy.run_path(str(HERE/'elf-scope.py.txt'))['layout']
    recipe = json.loads((HERE/'bt-links.json').read_bytes())
    root, ref = retained_inputs(PACKAGE, recipe['sha256'])
    original = ref.read_bytes()
    if hashlib.sha256(original).hexdigest() != recipe['sha256']:
        raise ValueError('baseline installed ELF identity')
    reference = layout(original)
    if not reference[0].get('.note.gnu.build-id', {}).get('flags', 0) & 2:
        raise ValueError('baseline missing allocated build ID')
    addresses = set()
    def collect(addr, reloc, origin, reasons, segs):
        if origin != 'section' and 'DYNAMIC_TARGET_EXECUTABLE' in reasons:
            addresses.add((addr,reloc))
    review(original,collect)
    if len(addresses) != 26 or any(r!='R_ARM_RELATIVE' for _,r in addresses):
        raise ValueError('target relocation set differs from 26 shipped R_ARM_RELATIVE')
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
        try:
            reason = mismatch(reference, layout(candidate))
        except (ValueError, UnicodeError) as exc:
            reason = f'invalid replay ELF: {exc}'
        if reason:
            print('RELINK_HOLD', i, reason)
            continue
        print('RELINK_IDENTITY PASS', i, recipe['sha256'])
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
    sys.exit('RELINK_HOLD neither captured link qualified')
if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f'RELINK_HOLD {exc}')
