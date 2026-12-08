"""Compose the four OBS diffs from a hash-verified macro file supplied by Base."""
import argparse
import hashlib
from pathlib import Path
import re


def body(text, name):
    lines = text.splitlines()
    indices = [i for i, line in enumerate(lines) if re.match('%'+name+r'\s',line)]
    if len(indices) != 1:
        raise ValueError('missing or duplicate macro '+name)
    start = end = indices[0]
    while lines[end].endswith('\\'):
        end += 1
    return lines[start:end+1]


def compose(original, macro):
    prep = body(macro, '__spec_prep_pre')
    build = body(macro, '__spec_build_pre')
    if prep[-1].strip() != '%{nil}' or not any('%{gcc_warning_incompatible}' in row for row in prep):
        raise ValueError('unrecognized published prep')
    if not any('%{?clang_force_incompatible}' in row for row in build):
        raise ValueError('published build hook missing')
    if any('clang_force_incompatible' in row for row in prep):
        raise ValueError('published prep already has a clang hook')
    prep.insert(-1, '  %{?clang_force_incompatible} '+chr(92))
    lines = original.splitlines()
    start = next(i for i,s in enumerate(lines) if s.startswith('+%__spec_prep_pre '))
    if lines[start+1] != '+%{clang_force_incompatible}':
        raise ValueError('unrecognized previous patch')
    lines[start:start+2]=['+'+s for s in prep]
    count=len(prep)-2
    for old,new in [('@@ -210,1 +210,6 @@', f'@@ -210,1 +210,{6+count} @@'),
                    ('@@ -397,2 +402,2 @@',f'@@ -397,2 +{402+count},2 @@')]:
        lines[lines.index(old)]=new
    return '\n'.join(lines)+'\n'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('macro','templates','out'):
        parser.add_argument(arg,type=Path)
    parser.add_argument('macro_sha256')
    args=parser.parse_args()
    raw=args.macro.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=args.macro_sha256:
        raise SystemExit('Base macro digest mismatch')
    outputs={n:compose((args.templates/(n+'.patch')).read_text(),raw.decode()) for n in ('U1','U2','U3','ZT')}
    args.out.mkdir(parents=True,exist_ok=True)
    for n,s in outputs.items():
        (args.out/(n+'.patch')).write_bytes(s.encode())
        print(n,hashlib.sha256(s.encode()).hexdigest())


if __name__=='__main__':
    main()
