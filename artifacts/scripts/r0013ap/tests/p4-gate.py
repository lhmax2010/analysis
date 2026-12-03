"""Regression for depot escape decoding and source-equivalence gates before GBS."""
import hashlib
import os
from pathlib import Path
import runpy
import tarfile
import tempfile

base=Path(__file__).resolve().parents[2]
api=runpy.run_path(str(base/'r0013ap/p4-gate.py.txt'))
stage=runpy.run_path(str(base/'r0008a/thumb-qb-sample.py.txt'))
depot='//TIZEN/example/pkg'
assert stage['local_name']('a%2540%40%23%2A%25')=='a%40@#*%'
d=hashlib.md5
def row(n,data,typ='text',action='edit'):
    return dict(depotFile=depot+'/'+n,headType=typ,headAction=action,fileSize=str(len(data)),digest=d(data).hexdigest())
def p4_stub(_,args):
    if args[0]=='files':return [dict(depotFile=depot+'/a',action='delete',type='text'),dict(depotFile=depot+'/exe',action='add',type='text+x')]
    if '@=' in args[-1]:
        assert '-Rs' in args and args[args.index('-e')+1]=='7'
        return [row('exe',b'x','text+x','add')]
    assert args[-1].endswith('@42') and '-Ol' in args
    return [row('a',b'a'),row('alias',b'exe','symlink'),row('po/ks_IN%40devanagari.po',b'hello')]
api['expected'].__globals__['records']=p4_stub
m=api['expected']([],depot,'42',['7'],stage['local_name'])
with tempfile.TemporaryDirectory() as tmp:
    w=Path(tmp);tree=w/'source';po=tree/'po';po.mkdir(parents=True)
    (tree/'exe').write_bytes(b'x');(tree/'exe').chmod(0o755);(tree/'alias').symlink_to('exe')
    (po/'ks_IN%40devanagari.po').write_bytes(b'hello')
    def rejected():
        try:api['check'](tree,m,w)
        except ValueError:return
        raise AssertionError('accepted bad tree')
    rejected();stage['normalize_bulk'](tree);api['check'](tree,m,w)
    (tree/'exe').chmod(0o644);rejected();(tree/'exe').chmod(0o755)
    (tree/'alias').unlink();(tree/'alias').symlink_to('zzz');rejected()
    pkg=tree/'packaging';pkg.mkdir();spec=pkg/'pkg.spec';spec.write_text('Source0: %{name}-%{version}.tar.gz\n')
    flat,_=api['flat_export'](tree,spec,'pkg-1-2.src.rpm',w)
    with tarfile.open(flat/'pkg-1.tar.gz') as t:
        assert t.extractfile('pkg-1/po/ks_IN@devanagari.po').read()==b'hello'
        assert t.getmember('pkg-1/alias').linkname=='zzz'
print('PASS escaped-name rejected; decoded tree accepted; executable bit, symlink, shelf deletion and flat package verified')
