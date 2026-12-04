"""Prepare a candidate spec from the two verified 0.4-2.4 scriptlets; never edit in place."""
import argparse
import re
from pathlib import Path

def candidate(text):
    lines=text.splitlines(keepends=True)
    expected={'post':'mkdir -p /usr/lib/bfd-plugins && ln -sf /emul/usr/lib64/LLVMgold.so /usr/lib/bfd-plugins/LLVMgold.so',
              'preun':'rm -f /usr/lib/bfd-plugins/LLVMgold.so'}
    sections={}; current=''
    for i,line in enumerate(lines):
        match=re.match(r'^%(post|preun)\b',line)
        if match:current=match[1]
        elif re.match(r'^%[a-z]+(?:\s|$)',line) and not line.startswith(('%if','%endif','%else')):current=''
        if '/bfd-plugins/LLVMgold.so' in line:
            if current in sections or line.strip()!=expected.get(current):
                raise ValueError('unreviewed accelerator scriptlet at line '+str(i+1))
            sections[current]=i
    if sections.keys()!=expected.keys():raise ValueError('expected both verified 0.4-2.4 scriptlets')
    for i in sections.values():lines[i]=': # llvm-devel owns the native BFD plugin link\n'
    return ''.join(lines)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('spec',type=Path);parser.add_argument('out',type=Path)
    args=parser.parse_args()
    result=candidate(args.spec.read_bytes().decode())
    with args.out.open('xb') as out:out.write(result.encode())
