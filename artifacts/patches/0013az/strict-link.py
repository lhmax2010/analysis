#!/usr/bin/python3
"""TEST QB linker shim installed under the same names as the root's GNU/LLVM linkers."""
import os
from pathlib import Path
import shlex
import sys

def expand(words, parents=()):
    for word in words:
        if not word.startswith('@'):
            yield word
        else:
            path=Path(word[1:]).resolve(strict=True)
            if path in parents or len(parents)>=16:
                raise ValueError('recursive linker response')
            yield from expand(shlex.split(path.read_text()),(*parents,path))

def main():
    real='/usr/bin/'+Path(sys.argv[0]).name
    words=list(expand(sys.argv[1:]))
    # Interpret emulation after the final -m (the root targets ARM by default).
    emul=[a[2:] for a in words if a.startswith(('-marmelf','-melf','-mi386','-maarch64'))]
    emul.extend(words[i+1] for i,a in enumerate(words[:-1]) if a=='-m')
    if emul and not all('arm' in mode for mode in emul):
        raise SystemExit('REVIEW non-ARM emulation in ARM driver link')
    kind='exec'
    for a in words:
        if a in ('-pie','--pie','-static-pie'):kind='pie'
        elif a in ('-no-pie','--no-pie'):kind='exec'
        elif a in ('-shared','--shared','-Bshareable'):kind='shared'
    final=kind in ('pie','shared') and not any(a in ('-r','-i','--relocatable','--version','--help') for a in words)
    args=[real,*sys.argv[1:]]
    if final:args+=['-z','text']
    print('TIZEN_STRICT_LINK',kind,int(final),shlex.join(args),file=sys.stderr,flush=True)
    os.execv(real,args)
if __name__=='__main__': main()
