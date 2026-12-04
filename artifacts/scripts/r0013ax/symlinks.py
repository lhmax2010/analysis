"""Audit actual retained P4 manifests. A nonempty differences map means the gate failed."""
import hashlib
import json
from pathlib import Path
import os


def audit(blob):
    r = json.loads(blob)
    rows = r['manifest']
    names = sorted(k for k,v in rows.items() if v['headType'].partition('+')[0]=='symlink')
    return dict(sha256=hashlib.sha256(blob).hexdigest(),rows=len(rows),symlinks=len(names),
        passed=bool(rows) and not r['differences'],lf_rule='symlink_target_plus_lf' in r,
        examples=names[:3])


if __name__ == '__main__':
    root=Path('/home1/chengkai/vd-tree/workspace/temp')
    results={}
    for p in sorted(root.glob('pm0013-pkg.*/*/p4-source-proof.json')):
        blob=p.read_bytes()
        report=audit(blob)
        results[str(p.relative_to(root))]=report
        if report['passed'] and not report['lf_rule'] and report['symlinks']:
            checks={}
            for name,row in json.loads(blob)['manifest'].items():
                if row['headType'].partition('+')[0]!='symlink':
                    continue
                if Path(name).is_absolute() or '..' in Path(name).parts:
                    raise ValueError('invalid manifest path')
                path=p.parent/'source'/name
                if not path.is_symlink():
                    checks[name]='original staged link unavailable'
                    continue
                data=os.fsencode(os.readlink(path))
                checks[name]=[label for label,b in [('raw',data),('one_LF',data+b'\n')]
                              if len(b)==row['size'] and hashlib.md5(b).hexdigest()==row['md5']]
            report['old_passing_symlink_framing']=checks
    dest=Path('symlinks.json')
    dest.write_text(json.dumps(results,sort_keys=True))
    for kind in (False,True):
        found=[(p,row) for p,row in results.items() if row['lf_rule']==kind and row['passed']]
        positive=[(p,r['symlinks']) for p,r in found if r['symlinks']]
        print('P4_HISTORY', 'lf' if kind else 'old','passed',len(found),'with_symlinks',len(positive),positive[:12])
    print('P4_HISTORY_SHA256',hashlib.sha256(dest.read_bytes()).hexdigest(),dest.resolve())
