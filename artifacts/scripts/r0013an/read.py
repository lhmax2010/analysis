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

def guest(*args, stdin=None):
    _,_,uid,gid,*_=next(l.split(':') for l in (ROOT/'etc/passwd').read_text().splitlines() if l.startswith('abuild:'))
    if min(map(int,(uid,gid)))<=0:raise ValueError('unexpected abuild identity')
    q=subprocess.run(['sudo','-n','chroot','--userspec='+uid+':'+gid,'--groups='+gid,ROOT,*args],
                     input=stdin,capture_output=True,timeout=90)
    if q.returncode:
        raise ValueError(f"{args[0]} rc={q.returncode}: {(q.stdout+q.stderr)[-350:].decode(errors='replace')}")
    return q.stdout if args[0]!='armv7l-tizen-linux-gnueabi-clang' else q.stdout+q.stderr


def plugins():
    trace=guest('armv7l-tizen-linux-gnueabi-clang','-###','-flto','-fuse-ld=bfd','-shared',FIX+'/pic.o')
    (W/'implicit-driver.txt').write_bytes(trace)
    for l in trace.decode().splitlines():
        if 'plugin' in l:print('IMPLICIT_ARGV',l[:4000])
    print(guest('/bin/bash','-s','--','--inspect-plugins',stdin=(W/'fixture.sh.txt').read_bytes()).decode(),end='')
    print('BFD_NATIVE_PIC_ARGV',guest('cat',FIX+'/gnu-native-default-shared-pic.argv').decode().strip())


def lld():
    inspect=runpy.run_path(str(W/'perf-relocations.py.txt'))['elf_review']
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

def provenance():
    # Verify the failed run's retained one-page archive and terminal evidence.
    prior=T/'pm0013ac-read.oFnRII'
    try: archive=(prior/'results.tar.gz').read_bytes()
    except OSError as exc: archive=b'';print('FAILED_FIXTURE_ARCHIVE',exc)
    if sha(archive)=='126e9f5783f685c0b06ed72b4d2d6703442986214ecd60a21ddff811d75cb58a':
        print('FAILED_FIXTURE_PACKET',sha(archive),base64.b64encode(archive).decode())
    try: print('FAILED_PROBE_TAIL',guest('tail','-8','/tmp/pm0013ac.757977/plugin-probes.log').decode().strip()[-1800:])
    except ValueError as e: print('FAILED_PROBE_READ',e)
    # Installed scriptlets identify the owning package and the operation. Preserve
    # context even when the destination is built from shell variables.
    fmt = r"@@ %{NAME}-%{VERSION}-%{RELEASE}.%{ARCH}\nPREIN\n%{PREIN}\nPOSTIN\n%{POSTIN}\nPOSTTRANS\n%{POSTTRANS}\nTRIGGERS\n[%{TRIGGERSCRIPTS}\n]"
    scripts=guest('rpm','-qa','--qf',fmt).decode(errors='replace')
    pattern=re.compile(r'LLVMgold|bfd[-_]plugins',re.I)
    groups=[]
    for package in scripts.split('@@ ')[1:]:
        lines=package.splitlines()
        at=[i for i,line in enumerate(lines) if pattern.search(line)]
        if re.search(r'accel|build-env|build-init',lines[0],re.I):
            at=sorted(set(at)|{i for i,l in enumerate(lines) if re.search(r'(?:^|\s)(?:cp|mv|ln|install|tar|cpio|rsync)(?:\s|$)|/emul/|/bfd-plugins',l)})
        if at:
            for i in at:
                stage=next((v for v in reversed(lines[:i]) if v in ('PREIN','POSTIN','POSTTRANS','TRIGGERS')),'?')
                groups.append((lines[0],stage,i+1,lines[max(0,i-3):i+4]))
    paths=[ROOT.parents[3]/'gbs.log',Path('/usr/bin/depanneur')]
    for d in (ROOT/'.build',ROOT/'.init_b_cache',ROOT/'usr/lib/build'):
        if d.is_dir():
            paths.extend(p for p in d.rglob('*') if p.is_file() and not p.is_symlink() and p.stat().st_size<2<<20)
    for rel in ('usr/lib/rpm','usr/lib/build','usr/lib/obs-build','etc/rpm'):
        for base in (Path('/'), ROOT):
            paths.extend(p for p in (base/rel).rglob('*') if p.is_file() and not p.is_symlink() and p.stat().st_size<2<<20)
    for pat in ('usr/libexec/*accel*','usr/bin/*accel*','usr/bin/*force-options*','var/adm/fillup-templates/*build*'):
        paths.extend(ROOT.glob(pat))
    for p in sorted(set(paths)):
        if not p.is_file() or p.is_symlink():continue
        try: handle=p.open(errors='replace')
        except OSError as exc:
            print('SETUP_SOURCE_UNREADABLE',str(p),exc.errno);continue
        with handle as fh:
            for i,line in enumerate(fh,1):
                if '\0' in line:break
                if pattern.search(line) or (re.search(r'(?:cp|install|rsync|cpio|tar)\s',line) and '/emul/' in line):groups.append((str(p),'log/setup',i,[line.strip()[:1000]]))
    raw=json.dumps(groups,ensure_ascii=True).encode()
    (W/'install-provenance.json').write_bytes(raw)
    print('INSTALL_EVIDENCE',len(groups),'source and nearby commands')
    for pkg,stage,lineno,lines in groups[:25]:
        print('INSTALL_LINE',pkg,stage,lineno,' | '.join(lines)[:650])
    # Also compare accelerator-tree payloads and backend mirrors. An equal digest
    # identifies a possible source of bytes; a creating command is independent proof.
    query=r"%{NAME}-%{VERSION}-%{RELEASE}.%{ARCH}\t[%{FILENAMES} %{FILEDIGESTS}\n]\n"
    # RPM repeats non-array tags differently inside an iterator; print a header per package.
    manifest=guest('rpm','-qa','--qf',query).decode(errors='replace')
    wanted='da0361e4'
    full=guest('sha256sum','/usr/lib/bfd-plugins/LLVMgold.so').decode().split()[0]
    if not full.startswith(wanted):raise ValueError('unowned plugin digest drift')
    pkg=''
    for line in manifest.splitlines():
        if '\t' in line:pkg,line=line.split('\t',1)
        if line.endswith(' '+full) or 'LLVMgold.so ' in line:
            print('RPM_PAYLOAD_CANDIDATE',pkg,line)
    # GBS may unpack accelerator RPMs without registering them in the guest
    # RPM database. Inspect their RPM headers read-only, including source paths
    # and scriptlets. Bind a digest match to the full NEVRA and retained file.
    for cache in (ROOT.parents[1]/'cache', ROOT.parents[1]/'repos'):
        for rpmfile in cache.rglob('*.rpm'):
            if not re.search(r'accel|build-env|binutils|llvm|obs-build',rpmfile.name):continue
            fmt=r'%{NAME}-%{VERSION}-%{RELEASE}.%{ARCH}\n[%{FILENAMES} %{FILEDIGESTS}\n]'
            proc=subprocess.run(['rpm','-qp','--qf',fmt,str(rpmfile)],capture_output=True,text=True,errors='replace')
            if proc.returncode:continue
            lines=proc.stdout.splitlines()
            for line in lines[1:]:
                if line.endswith(' '+full) or 'bfd-plugins/LLVMgold.so ' in line:
                    print('CACHE_RPM_PAYLOAD',rpmfile,lines[0],line)
            scr=subprocess.run(['rpm','-qp','--scripts',str(rpmfile)],capture_output=True,text=True,errors='replace')
            stage=''
            for number,line in enumerate(scr.stdout.splitlines(),1):
                if 'scriptlet (using' in line:stage=line
                if pattern.search(line):
                    print('CACHE_RPM_SCRIPT',rpmfile,stage,number,line[:800])
    for p in ('/emul/usr/lib/LLVMgold.so','/emul/usr/lib64/LLVMgold.so','/usr/lib64/LLVMgold.so',
              '/emul/usr/lib/bfd-plugins/LLVMgold.so','/emul/usr/lib64/bfd-plugins/LLVMgold.so'):
        try: print('OTHER_PLUGIN',guest('sha256sum',p).decode().strip())
        except ValueError as e: print('OTHER_PLUGIN_UNAVAILABLE',p,str(e)[:160])


if __name__=='__main__':
    failed=[]
    for f in (lld,plugins,provenance):
        try:f()
        except (OSError,ValueError,KeyError,subprocess.SubprocessError) as exc:
            failed.append(f.__name__);print('REVIEW',f.__name__,str(exc)[:500])
    if failed:raise SystemExit(2)
