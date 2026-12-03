"""Read three specific retained jobs. No compiles, GBS, P4 or package locks."""
import base64
import zlib
from pathlib import Path
import hashlib
import json
import re
import runpy
import subprocess

W=Path(__file__).resolve().parent
T=Path('/home1/chengkai/vd-tree/workspace/temp')
CONTROL=T/'pm0013ae-control.jIM2Eg'
ROOT=T/'pm0013jk-build.jEMVH7/GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.0'
FIX='/tmp/pm0013ac.693708'
def sha(b):
    return hashlib.sha256(b).hexdigest()

def s13():
    src=CONTROL/'K1-unpatched/vdlinux'
    rev='fae92f998a51e8493e2ed452381aad73c2ce689e'
    rel='linux-6.12/kernel/module/sysfs.c'
    raw=subprocess.check_output(['git','-C',src,'show',rev+':'+rel])
    if (src/rel).read_bytes()!=raw:raise ValueError('local sysfs.c differs')
    lines=raw.decode().splitlines()
    measurement=json.loads((CONTROL/'K1-unpatched/measurement.json').read_bytes())
    cfg=(Path(measurement['tree'])/'.config').read_bytes()
    if sha(cfg)!=measurement['config'] or sha(cfg)!='2a31652557d89d100d3c1bc6b0116556e32a56f03b0145eba12af425c75379f3':raise ValueError('perf config identity')
    print('S13_SOURCE',rev,rel,sha(raw),'CONFIG',sha(cfg))
    for l in cfg.decode().splitlines():
        if re.match(r'^(# )?CONFIG_(KALLSYMS|MODULES|SYSFS)(=| )',l):print('CONFIG',l)
    # The surrounding preprocessor branches and the unguarded call are part of the receipt.
    active=[]; excerpts=set()
    for i,line in enumerate(lines):
        directive=re.match(r'^\s*#\s*(if|ifdef|ifndef|elif|else|endif)\b',line)
        if directive:
            kind=directive[1]
            if kind in ('if','ifdef','ifndef'):active.append([i])
            elif kind=='endif':active.pop()
            else:active[-1].append(i)
        if re.search(r'\b(add_sect_attrs|sysfs_create_group|mod->sect_attrs)\b|\.name\s*=\s*"sections"',line):
            for level in active:excerpts.update(level)
            excerpts.update(range(max(0,i-1),min(i+4,len(lines))))
    for i in sorted(excerpts):print('SYSFS',i+1,lines[i])
    (W/'sysfs.c').write_bytes(raw)
    print('S13_SOURCE_PACKET',sha(raw),base64.b64encode(zlib.compress(raw,9)).decode())

def pkg():
    job=T/'pm0013-pkg.puqOnk'
    log=job/'pkg.log'
    for l in log.read_text(errors='replace').splitlines() if log.exists() else []:
        if l.startswith(('SHELVES_VERIFIED ','PKG_CANARY ','PKG_STOP ','P4_TICKET ')):print(l[:1800])
    receipts=list(job.glob('manifest-receipt.jsonl'))
    for f in receipts:
        raw=f.read_bytes()
        obj=json.loads(raw); staged=f.parent/Path(obj['manifest']).name
        if sha(staged.read_bytes())!=obj['staged_sha']:raise ValueError('manifest digest changed')
        print('MANIFEST_RECEIPT',sha(raw),json.dumps(obj,separators=(',',':')))
    f=job/'pkg-results.jsonl'
    if f.exists() and f.stat().st_size:
        r=json.loads(f.read_bytes().splitlines()[0])
        print('FIRST_PACKAGE',json.dumps({k:r.get(k) for k in ('package','name','source','row_status','error','delivery','text_delta','file_delta')}))
    else:print('FIRST_PACKAGE no completed row')
    if not receipts:print('MANIFEST_RECEIPT unavailable')

def lld():
    inspect=runpy.run_path(str(W/'perf-relocations.py.txt'))['elf_review']
    _,_,uid,gid,*_=next(l.split(':') for l in (ROOT/'etc/passwd').read_text().splitlines() if l.startswith('abuild:'))
    if min(map(int,(uid,gid)))<=0:raise ValueError('unexpected abuild identity')
    def guest(*args,strict=True):
        q=subprocess.run(['sudo','-n','chroot','--userspec='+uid+':'+gid,'--groups='+gid,ROOT,*args],capture_output=True,timeout=60)
        if strict and q.returncode:raise ValueError(q.stderr.decode(errors='replace')[-200:])
        return q.stdout+q.stderr
    trace=guest('armv7l-tizen-linux-gnueabi-clang','-###','-flto','-fuse-ld=bfd','-shared',FIX+'/pic.o')
    (W/'implicit-driver.txt').write_bytes(trace)
    for l in trace.decode().splitlines():
        if 'plugin' in l:print('IMPLICIT_ARGV',l[:4000])
    for so in ('/usr/lib/LLVMgold.so','/usr/lib/bfd-plugins/LLVMgold.so'):
        print('PLUGIN',so,guest('sha256sum',so).decode().strip(),guest('rpm','-qf',so).decode().strip())
    print('BFD_NATIVE_PIC_ARGV',guest('cat',FIX+'/gnu-native-default-shared-pic.argv').decode().strip())
    for policy in ('default','strict'):
        for name in ('pic','abs','writable','rel','mov','tls'):
            stem='lld-native-'+policy+'-pie-'+name; base=FIX+'/'+stem
            b=guest('cat',base); report=inspect(b)
            if not report or report['scope']!='PIE' or b[16:18]!=b'\x03\x00':raise ValueError(stem+' ET_DYN/PIE')
            raw=guest('readelf','-h','-l','-S','-d','-r','-s','-W',base)
            (W/(stem+'.elf.txt')).write_bytes(raw)
            prior=guest('cat',base+'.dynamic')
            symbols=guest('cat',base+'.symbols')
            if prior!=guest('readelf','-dWr',base) or symbols!=guest('readelf','-sW',base):raise ValueError('retained readelf mismatch '+stem)
            rels=[l.strip() for l in prior.decode().splitlines() if 'R_ARM_' in l and re.search(r'\bpm_(data|tls)\b',l)]
            syms=sorted(set(l.strip() for l in symbols.decode().splitlines() if re.search(r'\bpm_(data|tls)$',l)))
            flags=report['issues']
            print('LLD_PIE',policy,name,'ET_DYN',sha(b),'issues',json.dumps(flags),'provider_relocations',rels,'symbols',syms)
            if any(k in flags for k in ('DT_TEXTREL','DF_TEXTREL','DYNAMIC_TARGET_READONLY','DYNAMIC_TARGET_EXECUTABLE','DYNAMIC_TARGET_UNMAPPED','UNSUPPORTED_PACKED_DYNAMIC_RELOCS')):
                raise ValueError(stem+' relocation coverage')

if __name__=='__main__':
    failed=[]
    for f in (pkg,s13,lld):
        try:f()
        except (OSError,ValueError,KeyError,subprocess.SubprocessError) as exc:
            failed.append(f.__name__);print('REVIEW',f.__name__,str(exc)[:500])
    if failed:raise SystemExit(2)
