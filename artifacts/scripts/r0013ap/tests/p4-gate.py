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
    return [row('a',b'a'),row('alias',b'exe\n','symlink'),row('po/ks_IN%40devanagari.po',b'hello')]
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

# Model the client's default BOM insertion for utf8, including a shelved edit.
from types import SimpleNamespace
from unittest.mock import patch

with tempfile.TemporaryDirectory() as tmp:
    w=Path(tmp)
    manifest=w/'shelves.txt';manifest.touch()
    gbs=SimpleNamespace(P4=['p4'],sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest())
    reads=[]
    def guest(gbs,argv,work,stem,seconds):
        log=work/(stem+'.log')
        if 'describe' in argv:
            log.write_text('Change 7 by test\n... '+depot+'/shelf.cpp#1 edit\n')
        if 'print' in argv:
            target=Path(argv[argv.index('-o')+1])
            prefix=b'' if argv[argv.index('print')+1:-2]==['-q','-B','0','-o'] else b'\xef\xbb\xbf'
            reads.append(argv[-1])
            if target.name=='...':
                src=target.parent
                (src/'base.cpp').write_bytes(prefix+b'base')
                (src/'packaging').mkdir();(src/'packaging/pkg.spec').write_text('Name: pkg\n')
            else:target.write_bytes(prefix+b'shelved')
        return log
    st=stage['stage']
    with patch.dict(st.__globals__,command=guest,shelf_changes=lambda *_:['7']):
        tree,_=st(gbs,{},dict(source_vcs=depot+'#42',package='pkg',source_rpm='pkg.src.rpm',
                              rpm_sha256='fixture',repository='llvm-product'),w,manifest)
    assert reads==[depot+'/...@42',depot+'/shelf.cpp@=7']
    inputs={'base.cpp':b'base','shelf.cpp':b'shelved','packaging/pkg.spec':b'Name: pkg\n'}
    wanted={n:dict(size=len(b),md5=d(b).hexdigest(),headType='utf8') for n,b in inputs.items()}
    api['check'](tree,wanted,w)
    for changed in (b'\xef\xbb\xbfbase',b'Base'):
        (tree/'base.cpp').write_bytes(changed)
        try:api['check'](tree,wanted,w)
        except ValueError:pass
        else:raise AssertionError('accepted mismatched depot bytes')
print('PASS both utf8 print routes and strict size/digest checks')

# Native grpc shows target MD5 64982acb... with the depot LF-framed MD5 89ae30bb...
with tempfile.TemporaryDirectory() as tmp:
    w=Path(tmp); tree=w/'stage'; tree.mkdir()
    link=tree/'hello'; target='../../protos/helloworld.proto'
    link.symlink_to(target)
    wanted={'hello':dict(headType='symlink',size=30,md5='89ae30bbabb7082342134f489fb7e249')}
    api['check'](tree,wanted,w)
    for incorrect in (target[:-1]+'x',target+'\n',target+' ',target+'\r'):
        link.unlink(); link.symlink_to(incorrect)
        try:api['check'](tree,wanted,w)
        except ValueError:pass
        else:raise AssertionError(incorrect)
    link.unlink();link.write_bytes(target.encode()+b'\n')
    try:api['check'](tree,wanted,w)
    except ValueError:pass
    else:raise AssertionError('regular file accepted in place of symlink')
    data=b'package content\r\n'
    wanted={'hello':dict(headType='utf8+x',size=len(data),md5=d(data).hexdigest())}
    link.chmod(0o755);link.write_bytes(b'\xef\xbb\xbf'+data)
    api['restore_utf8'](tree,wanted,w);api['check'](tree,wanted,w)
    assert link.read_bytes()==data and link.stat().st_mode&0o111
    for typ,content in [('text',b'\xef\xbb\xbf'+data),('utf8',b'\xef\xbb\xbf'+data.upper())]:
        wanted['hello']['headType']=typ;link.write_bytes(content)
        api['restore_utf8'](tree,wanted,w)
        assert link.read_bytes()==content
print('PASS native grpc symlink framing, wrong targets/types, digest-guarded BOM handling')
