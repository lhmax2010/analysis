"""Read the complete QB failure export. TSV columns are package and log (relative to export)."""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

def main():
    ap=argparse.ArgumentParser()
    for k in ('inventory','out'):ap.add_argument('--'+k,required=True,type=Path)
    args=ap.parse_args()
    rows=[]
    with args.inventory.open() as source:
        rdr=csv.DictReader(source,delimiter='\t')
        if rdr.fieldnames!=['package','log']:raise ValueError('failure inventory header')
        seen=set()
        for rec in rdr:
            name=rec['package']
            if not name or name in seen:raise ValueError('empty or duplicate failure')
            seen.add(name)
            path=(args.inventory.parent/rec['log']).resolve(strict=True)
            if not path.is_relative_to(args.inventory.parent.resolve()):raise ValueError('log outside export')
            raw=path.read_bytes(); lines=raw.decode(errors='replace').splitlines()
            # Keep candidate probes visible and select the first diagnostic in the final failing build phase.
            start=max((i for i,s in enumerate(lines) if re.search(r'Executing\(%(?:build|prep|install|check)\)',s)),default=0)
            errors=[(i+1,s) for i,s in enumerate(lines[start:],start) if re.search(r'\b(?:ld(?:\.bfd|\.lld|\.gold)?|lld):.*(?:error:|read-only segment|undefined reference|relocation|cannot find|unrecognized option)',s,re.I)]
            rows.append(dict(package=name,sha256=hashlib.sha256(raw).hexdigest(),first_linker_diagnostic=errors[0] if errors else None,
                             candidate_diagnostics=errors,review='confirm failed target and exclude configure probes' if errors else 'missing linker diagnostic or non-link failure'))
    with args.out.open('x') as f:json.dump(rows,f,indent=2)
    print('QB_FAILURES',len(rows),'with_linker_diagnostic',sum(bool(r['candidate_diagnostics']) for r in rows))
if __name__=='__main__':main()
