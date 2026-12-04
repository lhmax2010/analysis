"""Exercise the worker's normal spec instrumentation and the narrow ARM ELF exception."""
import hashlib
import json
from pathlib import Path
import runpy
import struct
import tempfile
from types import SimpleNamespace

folder = Path(__file__).resolve().parent
# Native launcher stages these by their reviewed basenames.
def source(name, original):
    local = folder/name
    return local if local.is_file() else folder.parent/original

dev = runpy.run_path(str(source('development.py.txt','r0012/development.py.txt')))
stage = runpy.run_path(str(source('spec-stage.py.txt','r0013ax/spec-stage.py.txt')))['inject']
scope = runpy.run_path(str(source('elf-scope.py.txt','r0013ay/elf-scope.py.txt')))['compare']
phase = runpy.run_path(str(source('phase3.py.txt','r0013au/phase3.py.txt')))

def reject(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError('expected gate to reject input')


def test_specs(root):
    for dst,src in [('phase-driver.sh.txt','r0013ad/pkg-driver.sh.txt'),('ld-stage.sh','r0013au/ld-stage.sh'),
                    ('spec-stage.py.txt','r0013ax/spec-stage.py.txt')]:
        (root/dst).write_bytes(source(dst,src).read_bytes())
    conf=root/'base.conf'
    conf.write_text('base\n')
    class EndOfPreflight(Exception):
        pass
    def before_gbs(*a,**kw):
        raise EndOfPreflight()
    cfg=SimpleNamespace(gbs=SimpleNamespace(available=lambda *args:None),ole={'configure_gbs':lambda *args:b'x'},
                        thumb={'run_gbs':before_gbs},config=None,product=None,buildconf=conf)
    recipe=dict(id='EXP-Z1',baseline=dict(compile=[],link=[],plugin=[]),treatment=dict(compile=[],link=['-Wl,-z,text'],plugin=[]),
                phase3=True,flat_srpm=True,pkg_trial=True)
    for name,anchor,original in [
        ('prep',2,'%prep\r\n%setup -q\r\ncmake .\r\nmake\r\n%cmake \\\r\n\r\n%install\r\n'),
        ('build',3,'%prep\n%setup -q\n%build\nmake\n%install\n')]:
        pair=root/name
        pair.mkdir()
        for label in ('baseline','treatment'):
            p=pair/'input.spec'
            try:
                dev['lane_build'](cfg,root,p,original,pair,set(),recipe,label,root)
            except EndOfPreflight:
                pass
            lane=pair/label
            receipt=json.loads((lane/'spec-injection.json').read_bytes())
            out=p.read_bytes()
            offset=receipt['offset']
            n=receipt['inserted_bytes']
            assert receipt['stage']==name and receipt['after_line']==anchor
            assert out[:offset]+out[offset+n:]==original.encode()
            assert receipt['original_sha256']==receipt['removed_block_sha256']==hashlib.sha256(original.encode()).hexdigest()
            assert out.count(b'PM_PHASE3_COMPILE')==1 and (b'echo '+name.encode()+b' > "$pm_dir/stage"') in out
            assert (b'strict=yes' if label=='treatment' else b'strict=no') in out
            expected = b'link_edits=()' if label=='baseline' else b'link_edits=(-Wl,-z,text)'
            assert expected in out and b'pm12_native_link_flags' not in out and b'-PM12_POLICY' not in out
            line=f'[   45s] PM_PHASE3_COMPILE {name} /work /bin/clang -O0 -Os -fPIE -fstack-protector -c a.c -o CMakeFiles/bt-service.dir/a.c.o\n'
            (lane/'gbs.log').write_text('+ printf PM_PHASE3_COMPILE ...\n'+line)
            result=phase['compile_flags'](lane)
            assert result['groups']==[dict(target='bt-service',opt='-Os',ssp='-fstack-protector',pic='-fPIE',calls=1)]
    for text in ('%prep\nmake\n','%prep\n%autosetup\n','%prep\n%setup -q\n%autosetup\n',
                 '%build\n%build\n','%prep\n%ifarch arm\n%setup -q\n%endif\n','%prep\n%install\n%setup -q\n'):
        reject(lambda:stage(text,lambda _: 'x'))


def test_elf():
    data=bytearray(384)
    names=b'\0.text\0.debug_x\0.shstrtab\0'
    struct.pack_into('<16sHHIIIIIHHHHHH', data,0,b'\x7fELF\1\1\1',3,40,1,0,52,224,0,52,32,1,40,4,3)
    struct.pack_into('<8I',data,52,1,0,0,0,128,128,5,4)
    data[100:104]=b'CODE'
    data[132:136]=b'DBUG'
    data[144:144+len(names)]=names
    for idx,(name,typ,flags,off,size) in enumerate([(1,1,6,100,4),(7,1,0,132,4),(16,3,0,144,len(names))],1):
        struct.pack_into('<10I',data,224+40*idx,name,typ,flags,off if flags else 0,off,size,0,0,1,0)
    def change(index):
        new=data.copy()
        new[index]^=1
        return scope(data,new)
    assert scope(data,data)['match']
    assert change(132)['match'] and '.debug_x' in change(132)['changed_sections']
    assert not change(100)['match'] and '.text' in change(100)['allocated_differences']
    assert not change(52+24)['program_headers_equal']
    assert change(140)['match'] and not change(40-1)['match']
    dirty=data.copy()
    dirty[140]=1
    assert not scope(dirty,data)['match']
    assert scope(data+b'!', data)['match'] and not change(90)['match']
    assert not scope(data,data+b'!')['match']

with tempfile.TemporaryDirectory() as tmp:
    test_specs(Path(tmp))
test_elf()
fixture = folder.parent.parent/'evidence/0013ay'
if fixture.is_dir():
    rpm, image = (fixture/(n+'.elf') for n in ('rpm','image'))
else:
    rpm, image = (folder/(n+'.elf') for n in ('rpm','image'))
runpy.run_path(str(source('elf-scope.py.txt','r0013ay/elf-scope.py.txt')))['exact_pair_regression'](rpm.read_bytes(),image.read_bytes())
print('REGRESSION PASS prep/build insertion, byte recovery, ambiguous anchors, compile flags and literal link policy and exact RPM/image strip scope')
