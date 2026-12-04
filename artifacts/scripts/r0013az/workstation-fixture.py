import hashlib,json,os,shlex,subprocess
from pathlib import Path
w=Path('.work-tmp/0013az').resolve(); root=Path('/home/toolchain/codes/tmp/GBS-ROOT-LLVM/local/BUILD-ROOTS/scratch.armv7l.0')
out=Path('analysis/artifacts/evidence/0013az')
mac=next(Path('tizen-llvm-handover/product-101-20261116.2/base101-archives-31bd443f/small-texts').rglob('macros.clang_force')).resolve()
helper=mac.with_name('clang-force-options')
probe='extern int f(int);\n' + '\n'.join('int test%d(int a){ return f(f(f(f(a+4)+5)+6)+7)+%d;}'%(i,i) for i in range(20))
(w/'probe.c').write_text(probe)
base=['bwrap','--ro-bind',str(root),'/', '--dev-bind','/dev','/dev','--bind',str(w),'/tmp','--chdir','/tmp','--ro-bind','/usr/bin/qemu-arm-static','/usr/bin/qemu-arm-static','--setenv','TMPDIR','/tmp']
rec=[]
for lane,flags in [('A',''),('U1','-mthumb'),('U2','-moutline'),('U3','-mthumb -moutline')]:
 for pkg in ['deviced','tztv-kernel','vdlinux-usb-modules']:
  cfg=w/'cfg';cfg.mkdir(exist_ok=True)
  for n in ('clang.cfg','clang++.cfg'):(cfg/n).write_bytes((root/'usr/bin/clang.cfg').read_bytes())
  overlay=w/'test-rpm.macros'
  if lane!='A':
   patch=Path('analysis/artifacts/patches/0013az')/(lane+'.patch')
   definitions=[line[1:] for line in patch.read_text().splitlines() if line.startswith(('+%clang_force_',))]
   overlay.write_text('\n'.join(definitions)+'\n')
  macro=subprocess.check_output(['rpm','--load',str(mac),'--define','name '+pkg,'--define','_target_cpu armv7l',*(['--load',str(overlay)] if flags else ['--define','clang_force_options %{nil}']),'--eval','%{clang_force_incompatible}'],text=True).strip()
  if flags and 'clang-unforce-options' not in macro:
   subprocess.run(['bwrap','--ro-bind','/','/','--ro-bind','/usr/bin','/mnt','--bind',str(cfg),'/usr/bin','--setenv','PATH','/mnt','/mnt/bash',str(helper),*shlex.split(macro)[1:]],stdout=subprocess.DEVNULL,check=True)
  guest=[*base,'--ro-bind',str(cfg/'clang.cfg'),'/usr/bin/clang.cfg','--ro-bind',str(cfg/'clang++.cfg'),'/usr/bin/clang++.cfg','/usr/bin/qemu-arm-static']
  for lang,driver in [('c','clang'),('c++','clang++')]:
   for explicit in [False,True] if pkg=='deviced' and 'thumb' in flags else [False]:
    args=['/usr/bin/'+driver,'-Os','-march=armv7-a',*(['-marm'] if explicit else []),'-x',lang,'-c','/tmp/probe.c','-o','/tmp/result.o']
    trace=subprocess.check_output(guest+args+['-###'],stderr=subprocess.STDOUT,text=True)
    cc1=next(shlex.split(l) for l in trace.splitlines() if '"-cc1"' in l)
    subprocess.run(guest+args,check=True,capture_output=True)
    triple=cc1[cc1.index('-triple')+1]; isthumb=triple.startswith('thumb'); outline=any('outliner' in t for t in cc1)
    active=pkg=='deviced'
    assert isthumb==('thumb' in flags and active and not explicit),(cc1,flags)
    syms=subprocess.check_output(['readelf','-sW',w/'result.o'],text=True)
    rec.append(dict(lane=lane,package=pkg,driver=driver,explicit_arm=explicit,cc1=cc1,object_sha=hashlib.sha256((w/'result.o').read_bytes()).hexdigest(),helpers=syms.count('OUTLINED_FUNCTION'),policy=macro,triple=triple))
  args=['/usr/bin/gcc','-Os','-S','/tmp/probe.c','-o','/tmp/gcc.s']
  trace=subprocess.check_output(guest+args+['-###'],stderr=subprocess.STDOUT,text=True)
  cc1=next(shlex.split(l) for l in trace.splitlines() if '/cc1 ' in l)
  subprocess.run(guest+cc1,check=True,capture_output=True)
  subprocess.run(guest+['/usr/bin/as','-o','/tmp/gcc.o','/tmp/gcc.s'],check=True,capture_output=True)
  rec.append(dict(lane=lane,package=pkg,driver='gcc',cc1=cc1,object_sha=hashlib.sha256((w/'gcc.o').read_bytes()).hexdigest()))
  (out/'fixture.json').write_text(json.dumps(rec,indent=2)+'\n')
for pkg in ['tztv-kernel','vdlinux-usb-modules']:
 for drv in ['clang','clang++','gcc']:assert len({r['object_sha'] for r in rec if r['package']==pkg and r['driver']==drv})==1
assert len({r['object_sha'] for r in rec if r['driver']=='gcc'})==1
for lane in ['A','U1','U2','U3']:
 print(lane,[(r['driver'],r.get('triple'),r.get('helpers')) for r in rec if r['package']=='deviced' and r['lane']==lane and not r.get('explicit_arm')])
