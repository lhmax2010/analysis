"""RPM stage fixture in a read-only armv7l GBS root with disposable command and config overlay."""
import hashlib, json, os, shutil, subprocess, tempfile
from pathlib import Path
project=Path.cwd()
gbs=Path('/home/toolchain/codes/tmp/GBS-ROOT-LLVM/local/BUILD-ROOTS/scratch.armv7l.0')
evidence=project/'analysis/artifacts/evidence/0013bc'
output=evidence/'stage-fixture'
output.mkdir(exist_ok=True)
evidence_macro=evidence/'macros.gcc_warning_force'
assert hashlib.sha256(evidence_macro.read_bytes()).hexdigest()=='be0ea0c35c820d0e06694e1ee3a0a6b11f14315c6febc10c661b231945dbab79'
prod=project/'tizen-llvm-handover/product-101-20261116.2'
gcc=prod/'base101-packaging-83b4c708/published101/gcc-contrib/gcc-unforce-options'
clang=prod/'base101-archives-31bd443f/small-texts/Tizen_10.0_Base_Dev_LLVM/clang-contrib/clang-force-options'
records=[]
for lane in ('U1','U2','U3','ZT'):
 for prep_compile in (False,True):
    name=lane+('-prep' if prep_compile else '-normal')
    w=Path(tempfile.mkdtemp(prefix=name+'-',dir=project/'.work-tmp/0013bc'))
    bindir=w/'bin'; bindir.mkdir()
    shutil.copy('/bin/busybox',bindir/'busybox')
    for tool in ('sh','mkdir','cat','touch','find','dirname','mv','rm','sed','grep','cp','id','uname','chmod','ls','basename','env','sort','tr','head','cut','which','pwd','test','date','hostname','ln','mktemp','awk','du','tar','gzip','sleep','dd','wc','file','readlink','expr','sha256sum'):
        (bindir/tool).symlink_to('busybox')
    for tool,data in {'bash':'#!/bin/sh\nexec /bin/sh "$@"\n','clang':'#!/bin/sh\nexec /usr/bin/qemu-arm-static /opt/guest-bin/clang-22 --config=/usr/bin/clang.cfg "$@"\n'}.items():
        f=bindir/tool;f.write_text(data);f.chmod(0o755)
    for tool in (gcc,clang):
        shutil.copyfile(tool,bindir/tool.name);(bindir/tool.name).chmod(0o755)
    for f in ('clang.cfg','clang++.cfg'):shutil.copyfile(gbs/'usr/bin/clang.cfg',bindir/f)
    (bindir/'fixture-stage-real').write_text('prep\n')
    (bindir/'qemu-arm-static').touch()
    (w/'work').mkdir()
    shutil.copyfile(evidence_macro,w/'published.macros')
    patch=(project/'analysis/artifacts/patches/0013bc'/(lane+'.patch')).read_text()
    body='\n'.join(v[1:] for v in patch.splitlines() if v.startswith('+') and not v.startswith(('+++','+Preinstall:','+RunScripts:')))+'\n'
    (w/'policy.macros').write_text(body)
    probe="""cat >/tmp/probe.c <<'EOF'
extern int ext(int);
int call(int x){return ext(x+1);}
EOF
clang -Os -c /tmp/probe.c -o /tmp/%s.o
"""
    checks="""test "$(cat /usr/bin/fixture-stage)" = STAGE
test ! -e /usr/bin/fixture-stage-real
grep -Fx -- '%{clang_force_options}' /usr/bin/clang.cfg
grep -Fx -- '%{clang_force_options}' /usr/bin/clang++.cfg
echo STAGE_HOOKS_OK_%{name}
"""
    spec="""Name: bc-stage-fixture
Version: 1
Release: 1
Summary: PM stage fixture
License: MIT
%description
Stage fixture for the two compiler helpers.
%prep
"""+checks.replace('STAGE','prep')+(probe%'prep' if prep_compile else '')+"""echo build >/usr/bin/fixture-stage-real
%build
"""+checks.replace('STAGE','build')+probe%'build'
    (w/'probe.spec').write_text(spec)
    args=['bwrap','--ro-bind',str(gbs),'/', '--dev','/dev','--proc','/proc','--tmpfs','/opt','--ro-bind',str(gbs/'usr/bin'),'/opt/guest-bin',
          '--bind',str(w),'/tmp','--bind',str(bindir),'/usr/bin','--bind',str(w/'work'),'/var/tmp','--ro-bind','/usr/bin/qemu-arm-static','/usr/bin/qemu-arm-static','--chdir','/tmp','--setenv','HOME','/tmp','--setenv','TMPDIR','/tmp','--setenv','PATH','/usr/bin','/usr/bin/qemu-arm-static','/opt/guest-bin/rpmbuild','-bc','--nodeps','--target','armv7l','--macros','/usr/lib/rpm/macros:/usr/lib/rpm/macros.d/macros.*:/usr/lib/rpm/platform/armv7l-linux/macros:/etc/rpm/macros.*:/etc/rpm/macros:/tmp/published.macros:/tmp/policy.macros','--define','lto_build :','--define','_topdir /tmp/rpmbuild','--define','_tmppath /tmp/work','--define','_dbpath /tmp/rpmdb','--define','gcc_warning_incompatible_pkgs bc-stage-fixture','--define','gcc_unforce_options /usr/bin/gcc-unforce-options','/tmp/probe.spec']
    with (output/(name+'.log')).open('wb') as log:r=subprocess.run(args,stdout=log,stderr=subprocess.STDOUT)
    raw=(output/(name+'.log')).read_text()
    files=[w/'build.o']+([w/'prep.o'] if prep_compile else [])
    if r.returncode or any(x+'_HOOKS_OK_bc-stage-fixture' not in raw for x in ('build','prep')) or not all(f.exists() for f in files):
        raise SystemExit(raw[-4000:])
    for f in files:
        assert f.read_bytes()[:6]==b'\x7fELF\x01\x01'
    records.append(dict(lane=lane,shape=name,objects={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files},log_sha256=hashlib.sha256((output/(name+'.log')).read_bytes()).hexdigest()))
    print('RPM_STAGE_PASS',name,flush=True)
(output/'results.json').write_text(json.dumps(records,indent=2)+'\n')
