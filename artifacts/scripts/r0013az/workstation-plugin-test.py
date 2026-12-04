from pathlib import Path
import subprocess, json, os
w=Path('.work-tmp/0013az').resolve();r=Path('/home/toolchain/codes/tmp/GBS-ROOT-LLVM/local/BUILD-ROOTS/scratch.armv7l.0')
p=w/'plugins';p.mkdir(exist_ok=True);link=p/'LLVMgold.so'
if not link.is_symlink():link.symlink_to('../LLVMgold.so')
(w/'ir.c').write_text('int ir_only(int x){return x+17;}\n')
base=['bwrap','--ro-bind',str(r),'/','--dev-bind','/dev','/dev','--bind',str(w),'/tmp','--chdir','/tmp','--ro-bind',str(p),'/usr/lib/bfd-plugins','--ro-bind','/usr/bin/qemu-arm-static','/usr/bin/qemu-arm-static','--setenv','TMPDIR','/tmp','/usr/bin/qemu-arm-static','-E','LD_DEBUG=files']
rows=[]
def test(label,args):
 proc=subprocess.run(base+args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
 (w/(label+'.log')).write_text(proc.stderr+proc.stdout)
 rows.append(dict(test=label,argv=args,rc=proc.returncode,plugin_load=[l.strip() for l in proc.stderr.splitlines() if 'calling init:' in l and 'LLVMgold' in l],output=proc.stdout[:400],diagnostics=[l.strip() for l in proc.stderr.splitlines() if 'error' in l.lower() or 'not recognized' in l or 'plugin needed' in l][-8:]))
 return proc
test('bitcode',['/usr/bin/clang','-Os','-flto','-fPIC','-c','ir.c','-o','pure.bc'])
assert (w/'pure.bc').read_bytes()[:4]==b'BC\xc0\xde'
test('nm-autoload',['/usr/bin/nm','pure.bc'])
for mode,extra in [('bfd-autoload',[]),('bfd-explicit',['-plugin','/usr/lib/LLVMgold.so'])]:
 proc=test(mode,['/usr/bin/ld.bfd',*extra,'-shared','pure.bc','-o',mode+'.so'])
 if proc.returncode==0:
  syms=subprocess.check_output(['readelf','-Ws',w/(mode+'.so')],text=True)
  rows[-1]['defined_ir_symbol']=any(' ir_only' in l and ' FUNC ' in l and ' UND ' not in l for l in syms.splitlines())
print(json.dumps(rows,indent=2))
