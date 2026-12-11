"""Native U1 follow-up. Baseline first. No board, HQ, or repository writes."""
import argparse
import base64
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import runpy
import shlex
import shutil
import signal
import subprocess
import time
from urllib.parse import urljoin
import xml.etree.ElementTree as ET
import zlib

WS = Path('/home1/chengkai/vd-tree/workspace/temp')
PRIOR = WS / 'pm-u1-audit.cyftjt'
A = ('http://repos.vd.sec.samsung.net/priv/168.219.236.46:81/PRV/builds/'
     'b709/19608709/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261211.1/')
G = ('http://repos.vd.sec.samsung.net/products/tv/development/DO_NOT_DELETE/'
     'TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261113.1/')
GBASE = ('http://repos.vd.sec.samsung.net/base/tizen-10.1-base/standard/'
         'tizen-10.1-base-standard_20260919.1/')
PATCHED = '2702040cd03dd8d3ed9aeaa409a4c27ceadf340b0564c28a5935855219266ff9'
PRIOR_PACKET = 'ba855b0bc6c100f444eba3c28e1e65d489cd628d354de944991b69138e87f92d'
PINS = {'audit.py': 'b93774cae3d85909415e86b6fd62361c7eb7dcda752fd1d9286c01696c2cd27d',
        'repo-helper.py': 'ba16993d2953c52c9ff273c3a04edfa321521a1e4d00bc4cfacfe24d345b5712'}
SAMPLES = (
    ('utilities', ('coreutils', 'busybox')),
    ('zlib', ('zlib', 'libz1', 'libz')),
    ('freetype', ('freetype2', 'libfreetype6', 'freetype', 'freetype2-libs')),
    ('dali', ('dali-core', 'libdali-core', 'dali', 'dali-adaptor')),
    ('tv-viewer', ('org.tizen.tv-viewer', 'tv-viewer')),
    ('xz', ('xz', 'xz-utils')),
    ('sed', ('sed',)),
    ('gzip', ('gzip',)),
    ('shell', ('bash',)),
)
RECLASSIFY = ('pixman', 'libvpx', 'gst-ffmpeg', 'gst-ffmpeg-atsc3',
              'libav-common', 'libjxl', 'libunipicture', 'gst-plugins-tizen-tv-sec')
CONTROLS = ('normal', 'prep-compiling', 'cobalt', 'coreclr', 'coreclr-diagnostics', 'efl')
ERROR = re.compile(
    r'(?:^|\s)(?:fatal )?error(?:\s+[A-Z]+[0-9]+)?\s*:|\bundefined reference\b|'
    r'\b(?:ld(?:[.]lld)?|collect2):\s+.*(?:error|cannot find|file not recognized|unrecognized|relocation)|'
    r'\b(?:Error|Fatal error):\s+(?:selected processor|bad instruction|unknown|invalid|'
    r'junk|cannot|unrecognized|instruction|operand|register)|'
    r'\berror\s+(?:CS|MSB|LNK|NU)\d+', re.I)
CASCADE = re.compile(
    r'^\s*(?:error: (?:Bad exit status|Failed build dependencies)|make(?:\[\d+\])?:\s+\*\*\*|'
    r'\[?\s*ERROR\]?\s*[: ]\s*(?:gbs|build failed)|ninja: build stopped|configure: error:)', re.I)
ASM_MODE = re.compile(r'(?<![\w.])(?:\.arm\b|\.code\s+32\b)')
COMPILER = re.compile(r'(?:[\w.+-]+-)?(?:clang(?:\+\+)?|gcc|g\+\+|cc|c\+\+)(?:-[0-9.]+)?$')
SOURCE_EXT = ('.c', '.cc', '.cpp', '.cxx', '.c++', '.C', '.S', '.s', '.sx', '.m', '.mm')
KOBJ = re.compile(
    r'\b(?:make|gmake|%\{?__make|%make_build).*?\s-C\s+.*?\bM\s*=|'
    r'\b(?:make|gmake|%\{?__make|%make_build).*?\bM\s*=.*?\s-C\s+|'
    r'^\s*%(?:\{!?(?:\?))?kernel_module_(?:package|build)\b|'
    r'^\s*obj-m\s*(?:[:+?]?=)\s*\S', re.I)
KO_PATH = re.compile(r'(?:^|[\s/"\x27])[^\s"\x27]*\.ko(?:\.(?:xz|zst|gz))?(?=$|[\s"\x27;])')
HEADER = re.compile(r'^\s*(?:BuildRequires\s*:.*(?:kernel[^\s,]*(?:devel|headers))|'
                    r'(?:#\s*)?include\s+[<"][^>"]*(?:linux/|asm/|uapi/))', re.I)
MIB = 1 << 20
SOURCE_EVIDENCE_MAX = 2*MIB


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def need(predicate, message):
    if not predicate:
        raise ValueError(message)


def valid_file(path, root):
    return path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(root.resolve())


def bounded_read(path, root, cap):
    need(valid_file(path, root) and path.stat().st_size <= cap, 'missing or oversized ' + str(path))
    return path.read_bytes()


def remain(deadline, cap):
    n = min(cap, deadline-time.monotonic())
    need(n > 0, 'budget exhausted')
    return n


def args_run(args, deadline, cap=20, **kw):
    return subprocess.run(args, timeout=remain(deadline, cap), check=True, capture_output=True, **kw).stdout


def load_helper(work, name):
    p = work/name
    need(sha(bounded_read(p, work, MIB)) == PINS[name], 'pinned helper SHA mismatch: '+name)
    return runpy.run_path(str(p))


def publication(audit, repo, lane, directory):
    url, base, release, rev, conf_sha = (
        (A, audit['BASE'], '20261211.1', 'TIZEN_KantSU2E_Clang_build.conf@14452507', audit['PRE_SHA'])
        if lane == 'LLVM' else
        (G, GBASE, '20261113.1', 'TIZEN_KantSU2e_build.conf@14452502', repo['GCC_CONF_PIN']))
    raw = repo['fetch'](url+'builddata/build.xml', 2*MIB)
    xml = ET.fromstring(raw)
    identifier, job, revision = (xml.findtext(k, '').strip() for k in ('id','quickbuild','buildconf_version'))
    need(identifier == 'TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_'+release and
         bool(job) and (lane != 'LLVM' or job == '19608709') and
         xml.findtext('base_repo','').strip().rstrip('/')+'/' == base and revision.endswith(rev),
         'published Product/Base/revision identity mismatch')
    receipt = dict(product=url, base=base, qb='38075781' if lane == 'LLVM' else '37564293',
                   release=identifier, job=job, revision=revision, xml_sha256=sha(raw))
    (directory/'build.xml').write_bytes(raw)
    token = xml.findtext('buildconf','').strip()
    try:
        need(bool(re.fullmatch(r'[0-9a-f]+-build\.conf',token)), 'no safe published build.conf token')
        cfg = repo['fetch'](url+'builddata/'+token, 3*MIB)
        need(sha(cfg) == conf_sha, 'published build.conf SHA mismatch')
        p = directory/'unpatched-build.conf'
        p.write_bytes(cfg)
        receipt.update(config_sha256=sha(cfg), optflags=[
            [i,l] for i,l in enumerate(cfg.decode(errors='replace').splitlines(),1)
            if re.match(r'^\s*Optflags\s*:\s*armv7l(?:\s|$)',l,re.I)])
    except (OSError, ValueError) as e:
        receipt['config_hold'] = str(e)
        p = None
    return receipt, p


def rpm_rows(repo, publication, deadline):
    groups, hashes = [], []
    for root in (publication['product']+'repos/product/armv7l/packages/',
                 publication['base']+'repos/base/armv7l/packages/'):
        remain(deadline, 1)
        md = repo['fetch'](root+'repodata/repomd.xml', 2*MIB)
        primary = ET.fromstring(md).find("{*}data[@type='primary']")
        location = urljoin(root,primary.find('{*}location').get('href'))
        need(location.startswith(root+'repodata/'), 'escaped Primary metadata location')
        raw = repo['fetch'](location, 24*MIB)
        check = primary.find('{*}checksum')
        algorithm = check.get('type')
        need(hashlib.new('sha1' if algorithm=='sha' else algorithm,raw).hexdigest()==check.text.strip(),
             'Primary metadata checksum mismatch')
        rows = defaultdict(list)
        for p in ET.fromstring(repo['decompress'](raw,128*MIB)):
            if p.findtext('{*}arch') != 'armv7l':
                continue
            name = p.findtext('{*}name')
            if not any(name in group for _,group in SAMPLES):
                continue
            v, c = p.find('{*}version'), p.find('{*}checksum')
            link = urljoin(root,p.find('{*}location').get('href'))
            need(link.startswith(root) and link.endswith('.rpm') and c.get('type') == 'sha256',
                 'unexpected RPM location or digest algorithm')
            row = dict(name=name,nevra=tuple([name,v.get('epoch','0'),v.get('ver'),v.get('rel'),'armv7l']),
                       url=link,sha256=c.text.strip(),repository=root,
                       srpm=p.findtext('{*}format/{*}sourcerpm'))
            if row not in rows[name]:
                rows[name].append(row)
        groups.append(rows)
        hashes.append(dict(repo=root,repomd_sha256=sha(md),primary_sha256=sha(raw)))
    return groups, hashes


def select(groups, names):
    for rows in groups:
        for name in names:
            if name in rows:
                need(len(rows[name])==1, 'ambiguous candidates for '+name+': '+str(rows[name])[:700])
                return rows[name][0]
    raise ValueError('no armv7l RPM for '+', '.join(names))


def is_arm_image(blob):
    endian = {1:'little',2:'big'}.get(blob[5]) if len(blob)>=20 else None
    return (blob.startswith(b'\x7fELF') and endian and blob[4] == 1 and
            int.from_bytes(blob[18:20], endian) == 40 and int.from_bytes(blob[16:18], endian) in (2,3))


def symbols(raw):
    mapping, funcs = Counter(), Counter()
    identities = set()
    for line in raw.splitlines():
        p = line.split()
        if len(p)<8 or not re.fullmatch(r'\d+:',p[0]) or not p[6].isdigit():
            continue
        value, size, typ, section, name = p[1], p[2], p[3], p[6], p[7]
        if typ == 'FUNC' and re.fullmatch(r'[\da-fA-F]+',value):
            v = int(value,16)
            key = (section,v)
            if key not in identities:
                identities.add(key)
                funcs['Thumb' if v & 1 else 'ARM'] += 1
        elif re.fullmatch(r'\$[atd](?:[.].*)?',name):
            mapping[{'a':'ARM','t':'Thumb','d':'data'}[name[1]]] += 1
    return dict(mapping=mapping, named_function_entries=funcs)


def capped_unpack(rpm, out, deadline):
    with out.open('wb') as f:
        def cap():
            resource.setrlimit(resource.RLIMIT_FSIZE,(160*MIB,160*MIB))
        subprocess.run(['rpm2cpio',str(rpm)],stdout=f,stderr=subprocess.PIPE,preexec_fn=cap,
                       timeout=remain(deadline,30),check=True)
    return out.read_bytes()


def sample_rpms(repo, receipt, directory, deadline, classified=lambda row: None):
    try:
        groups, receipt['metadata'] = rpm_rows(repo, receipt, deadline)
    except (OSError,ValueError,ET.ParseError,AttributeError,subprocess.SubprocessError) as e:
        receipt['rpm_hold'] = str(e)
        return
    receipt['samples'] = rows = []
    for role, aliases in SAMPLES:
        out = dict(role=role)
        rows.append(out)
        try:
            remain(deadline,1)
            out.update(select(groups,aliases))
            body = repo['fetch'](out['url'],64*MIB)
            need(sha(body)==out['sha256'],'RPM SHA mismatch')
            rpm = directory/(role+'.rpm')
            rpm.write_bytes(body)
            payload = directory/(role+'.cpio')
            matches = []
            try:
                for name,blob in repo['cpio'](capped_unpack(rpm,payload,deadline)):
                    if is_arm_image(blob):
                        matches.append((name,blob))
            finally:
                payload.unlink(missing_ok=True)
            def priority(n):
                name = n.lower()
                if role == 'tv-viewer':
                    return (not bool(re.search(r'tv[-_]?viewer',name)),n)
                return (not bool(re.search(r'/(?:usr/)?(?:bin|sbin)/',name)),n)
            matches.sort(key=lambda item:priority(item[0]))
            out['arm_elf_total'] = len(matches)
            out['elf'] = []
            for index,(name,blob) in enumerate(matches[:6]):
                file = directory/(role+'-'+str(index)+'.elf')
                file.write_bytes(blob)
                data = symbols(args_run(['readelf','-Ws',str(file)],deadline).decode(errors='replace'))
                out['elf'].append(dict(path=name,sha256=sha(blob),**data))
            out['observed'] = sorted({m for a in out['elf'] for m in ('ARM','Thumb')
                                     if a['mapping'].get(m) or a['named_function_entries'].get(m)})
            if not out['observed']:
                out['hold'] = 'no ISA-bearing mapping symbols or defined function entries in sampled ELF'
            classified(out)
        except (OSError,ValueError,subprocess.SubprocessError) as e:
            out['hold'] = str(e)[:450]


def gcc_profile(receipt, folder):
    p = folder/'gbs-gcc.conf'
    p.write_text('[general]\nprofile=profile.g\nbuildroot='+str(folder/'gbs-root')+
                 '\n[profile.g]\nrepos=repo.Product,repo.Base\n[repo.Product]\nurl='+receipt['product']+
                 '\n[repo.Base]\nurl='+receipt['base']+'\n')
    return p


def run_gbs(folder, source, spec, config, effective, deadline, cap):
    need(shutil.disk_usage(folder).free >= 50*(1<<30),'less than 50 GiB free for one isolated build')
    args = ['nice','-n','15','taskset','-c',str(min(os.sched_getaffinity(0))),
            'gbs','-c',str(config),'build','-A','armv7l','-B',str(folder/'gbs-root'),
            '-D',str(effective),'--threads','1','--spec',spec]
    status = dict(argv=args)
    interactive=os.isatty(0) and os.tcgetpgrp(0)==os.getpgrp()
    opts={'preexec_fn':os.setpgrp} if interactive else {'start_new_session':True}
    with (folder/'gbs.log').open('wb') as f:
        budget = remain(deadline,cap)
        with subprocess.Popen(args,cwd=source,stdout=f,stderr=subprocess.STDOUT,**opts) as p:
            old=None
            stopped=False
            try:
                if interactive:
                    # Preserve the tty for a prompt from the approved GBS workflow, without running sudo here.
                    old=signal.signal(signal.SIGTTOU,signal.SIG_IGN)
                    os.tcsetpgrp(0,p.pid)
                status['exit']=p.wait(timeout=budget)
            except (subprocess.TimeoutExpired,KeyboardInterrupt,OSError):
                stopped=True
                for sig in (signal.SIGTERM,signal.SIGCONT,signal.SIGKILL):
                    try:
                        os.killpg(p.pid,sig)
                    except ProcessLookupError:
                        break
                    time.sleep(.75)
                status['hold']='per-case/aggregate timeout or interactive build interrupted'
            finally:
                if old is not None:
                    os.tcsetpgrp(0,os.getpgrp())
                    signal.signal(signal.SIGTTOU,old)
            if stopped:
                p.wait(timeout=5)
    return status


def probe_spec(lane):
    compiler, buildreq = ('clang','clang') if lane=='LLVM' else ('gcc','gcc')
    return f'''Name: pm-u1-isa-probe
Version: 1
Release: 1
Summary: Private compiler ISA evidence
License: MIT
BuildRequires: {buildreq}
BuildRequires: binutils
%description
Tiny compiler probe. Never published.
%prep
:
%build
set -x
c=%{{__cc}}
test -n "$c"
if test ! -x "$c" && ! command -v "$c"; then exit 1; fi
echo u1-probe-driver "$c"
type {compiler} || :
"$c" --version
echo u1-probe-optflags %{{optflags}}
echo 'int x(int a) {{ return a*3+1; }}' > x.c
echo u1-probe-default-trace
"$c" -### -c x.c
echo u1-probe-optflags-trace
"$c" %{{optflags}} -### -c x.c
for driver in "$c" {compiler}; do
    if ! command -v "$driver" >/dev/null; then continue; fi
    echo u1-probe-binary "$driver"
    "$driver" -### -c x.c
    exe=$(command -v "$driver")
    resolved=$(readlink -f "$exe")
    for dir in /usr/bin "$(dirname "$exe")" "$(dirname "$resolved")" /etc/clang; do
        for path in "$dir"/clang.cfg "$dir"/clang++.cfg "$dir"/*-clang.cfg "$dir"/*-clang++.cfg; do
            if test -f "$path"; then
                set +x
                echo u1-probe-cfg "$path"
                sha256sum "$path"
                head -c 16384 "$path"
                echo u1-probe-cfg-end
                set -x
            fi
        done
    done
done
"$c" -c x.c -o bare.o
"$c" %{{optflags}} -c x.c -o opt.o
echo u1-probe-bare-symbols
readelf -Ws bare.o
echo u1-probe-opt-symbols
readelf -Ws opt.o
echo u1-probe-end
%install
mkdir -p %{{buildroot}}/usr/share/pm-u1-isa-probe
cp bare.o opt.o %{{buildroot}}/usr/share/pm-u1-isa-probe/
%files
/usr/share/pm-u1-isa-probe/
'''


def logs(folder):
    root = folder/'gbs-root'/'local'
    paths = [folder/'gbs.log']
    base=root/'repos'
    if base.is_dir():
        paths.extend(sorted(base.rglob('log.txt'))[:48])
    seen = set()
    for p in paths:
        if valid_file(p,folder) and p.stat().st_size<=128*MIB and p.resolve() not in seen:
            seen.add(p.resolve())
            yield p


def probe_driver(audit, receipt, effective, lane, directory, deadline):
    need(effective is not None, 'the exact unpatched config was not retained from the publication')
    folder=directory/'driver'
    folder.mkdir()
    source=folder/'src'
    source.mkdir()
    filename='pm-u1-isa-probe.spec'
    (source/filename).write_text(probe_spec(lane))
    git=['git','-c','core.hooksPath=/dev/null']
    for cmd in (['init','-q'],['add','--',filename],
                ['-c','user.name=U1 probe','-c','user.email=probe@invalid','-c','commit.gpgsign=false',
                 'commit','-qm','Private driver probe']):
        args_run(git+cmd,deadline,cwd=source)
    profile = audit['stage_config'](receipt['product'],folder) if lane=='LLVM' else gcc_profile(receipt,folder)
    out=run_gbs(folder,source,filename,profile,effective,deadline,1500)
    seen=[]
    for log in logs(folder):
        raw=log.read_bytes()
        lines=raw.decode(errors='replace').splitlines()
        picked=[]
        capture=False
        for i,line in enumerate(lines,1):
            if re.search(r'(?:u1-probe-|"-cc1"|cc1(?: |$)|^\s*(?:Target:|Configured with:|COLLECT_GCC))',line):
                if not re.search(r'^.*\+ (?:echo|readelf|head) ',line):
                    if 'u1-probe-' in line:
                        capture=not ('u1-probe-end' in line)
                    picked.append([i,line[:1600]])
            elif capture and (re.search(r'\$[at](?:[.\s]|$)',line) or
                              re.search(r'u1-probe-cfg(?: |$)',picked[-1][1] if picked else '') or
                              bool(re.search(r'^\s*-(?:m|f|O|X|target)',line))):
                picked.append([i,line[:600]])
            if len(picked)>=180:
                break
        if picked:
            sections={}
            for start,end,label in [('bare-symbols','opt-symbols','bare'),('opt-symbols','end','optflags')]:
                marks=[i for i,l in picked if 'u1-probe-'+start in l]
                if marks:
                    following=next((i for i,l in picked if i>marks[-1] and 'u1-probe-'+end in l),None)
                    if following:
                        section='\n'.join(lines[marks[-1]:following-1])
                        tags=set(re.findall(r'\$([at])(?:[.\s]|$)',section))
                        sections[label]={'a':'ARM','t':'Thumb','at':'Mixed','':'Unknown'}[''.join(sorted(tags))]
            seen.append(dict(log=str(log.relative_to(folder)),sha256=sha(raw),evidence=picked,
                             objects=sections))
    out['logs'] = seen
    if out.get('exit') not in (None,0):
        out.setdefault('hold','unpatched driver probe build did not pass')
    if not any(a['objects'].get('bare') in ('ARM','Thumb','Mixed') and a['objects'].get('optflags') in
               ('ARM','Thumb','Mixed') for a in seen):
        out.setdefault('hold','probe lacks observed bare/optflags mappings')
    return out


def retained(audit):
    raw = bounded_read(PRIOR/'u1-verification.json',PRIOR,40*MIB)
    receipt=json.loads(raw)
    d=receipt['details']
    pub=d['a_publication']
    need(pub['product']==A and pub['job']=='19608709' and pub['base']==audit['BASE'] and
         pub['buildconf_version'].endswith(audit['CANON']+'@14452507') and d['config_sha256']==PATCHED,
         'retained U1 receipt is not the specified rebuilt Official run')
    return dict(receipt_sha256=sha(raw),operator_reported_packet_sha256=PRIOR_PACKET,
                workdir=str(PRIOR),publication=pub),d


def case_name(tag):
    return tag.removeprefix('asm-')


def named_case(d, name):
    values=[r for r in d.get('gb_results',[]) if case_name(r['case'])==name]
    need(len(values)<=1, 'ambiguous retained matrix entry for '+name)
    return values[0] if values else None


def source_root(p):
    s=str(p)
    if '/rpmbuild/BUILD/' in s:
        return s.split('/rpmbuild/BUILD/',1)[1]
    return s.lstrip('./')


def strip_ansi(line):
    return re.sub(r'\x1b\[[0-9;?]*[A-Za-z]','',line)


def parse_commands(paths, folder, deadline):
    rows=defaultdict(set)
    for log in paths:
        remain(deadline,1)
        cwd=None
        with log.open(errors='replace') as stream:
            for i,line in enumerate(stream,1):
                if i%4096==0:
                    remain(deadline,1)
                if len(line)>25000:
                    continue
                line=strip_ansi(line.strip())
                enter=re.search(r"Entering directory [`']([^'`]+)['`]",line)
                if enter:
                    cwd=enter[1]
                if re.search(r'\bLeaving directory\b',line):
                    cwd=None
                if ' -c ' not in line or ' -o' not in line:
                    continue
                try:
                    tokens=shlex.split(line)
                    driver=next(j for j,t in enumerate(tokens) if COMPILER.fullmatch(Path(t).name))
                    tokens=tokens[driver+1:]
                    if '-c' not in tokens or any(t.startswith('@') for t in tokens):
                        continue
                    source=[t for t in tokens if not t.startswith('-') and t.endswith(SOURCE_EXT)]
                    if '-o' in tokens:
                        obj=tokens[tokens.index('-o')+1]
                    else:
                        obj=next(t[2:] for t in tokens if t.startswith('-o') and t.endswith('.o'))
                    if len(source)!=1 or not obj.endswith('.o'):
                        continue
                    src=source[0]
                    scope=cwd
                    if driver>2 and tokens and ' && ' in line:
                        cd=re.search(r'\bcd\s+([^ ]+)\s+&&',line)
                        if cd:
                            scope=cd[1].strip('"\'')
                    path=lambda t:os.path.normpath(os.path.join(scope or '',t))
                    treat=path(obj)
                    rows[Path(obj).name].add((treat,path(src),str(log.relative_to(folder)),i,line[-500:]))
                except (ValueError,StopIteration,IndexError):
                    continue
    return rows


def under_build(build, reference, anchor):
    p=Path(reference)
    paths=[]
    if '/rpmbuild/BUILD/' in reference:
        paths.append(build/reference.split('/rpmbuild/BUILD/',1)[1])
    elif not p.is_absolute():
        paths.extend((anchor/p,build/p))
    return [p.resolve() for p in paths if valid_file(p,build)]


def classify_objs(d, name, deadline):
    case=named_case(d,name)
    if not case or not case.get('source_fixture_git'):
        return dict(package=name,status='HOLD',reason='retained build case or artifact unavailable')
    folder=PRIOR/('case-'+case['case'])
    roster=json.loads(bounded_read(folder/'objects.json',folder,32*MIB))
    root=folder/'gbs-root'
    by_base=Counter(Path(x['path']).name for x in roster)
    pins=case.get('log_hashes',{})
    verified=[p for p in logs(folder) if sha(p.read_bytes())==pins.get(str(p.relative_to(folder)))]
    commands=parse_commands(verified,folder,deadline)
    counts=Counter()
    details=[]
    for i,record in enumerate(roster):
        if i%100==0:
            remain(deadline,1)
        mode=record['isa']
        if mode not in ('ARM','Mixed'):
            counts[mode]+=1
            continue
        p=root/record['path']
        if not valid_file(p,root) or '/rpmbuild/BUILD/' not in str(p):
            counts['unresolved ARM/Mixed']+=1
            details.append(dict(object=record['path'],isa=mode,reason='retained object is unavailable'))
            continue
        build=Path(str(p).split('/rpmbuild/BUILD/',1)[0]+'/rpmbuild/BUILD')
        matches=defaultdict(list)
        alternatives=set()
        obj_rel=source_root(p)
        for out,src,log,num,line in commands.get(p.name,[]):
            out_rel=source_root(out)
            exact = out_rel==obj_rel or (not Path(out).is_absolute() and
                       len(Path(out_rel).parts)>1 and obj_rel.endswith('/'+out_rel))
            if not exact and by_base[p.name]!=1:
                continue
            if not exact and len(Path(out_rel).parts)>1 and not Path(out_rel).parts[0]=='..':
                continue
            alternatives.add((out,src))
            for s in set(under_build(build,src,p.parent)):
                matches[s].append((not exact,log,num,line))
        row=dict(object=record['path'],isa=mode)
        if len(matches)!=1 or not matches or (len(alternatives)>1 and not
                any(not x[0] for refs in matches.values() for x in refs)):
            row.update(category='unresolved ARM/Mixed',reason='no unambiguous compile argv/source binding')
        else:
            source,refs=next(iter(matches.items()))
            weak,log,n,line=min(refs)
            asm=source.suffix in ('.s','.S','.sx')
            row.update(source=str(source.relative_to(build)),argv=[log,n,line],
                       binding='unique basename and source' if weak else 'compile output path')
            marker=None
            if not asm and source.stat().st_size<=SOURCE_EVIDENCE_MAX:
                source_text=source.read_text(errors='replace')
                # Keep line offsets, but ignore C comments. A quoted directive needs nearby inline asm.
                clean=re.sub(r'/[*].*?[*]/|//[^\n]*',
                             lambda m:'\n'*m.group(0).count('\n'),source_text,flags=re.S)
                source_lines=clean.splitlines()
                for lnum,s in enumerate(source_lines,1):
                    if (ASM_MODE.search(s) and re.search(r'["]\s*[.](?:arm\b|code\s+32\b)',s)
                        and re.search(r'\b(?:asm|__asm__|__asm)\b','\n'.join(source_lines[max(0,lnum-12):lnum]))):
                        marker=[lnum,s.strip()[:240]]
                        break
            if asm or marker:
                row.update(category='expected explicit assembly',directive=marker)
            elif source.stat().st_size>SOURCE_EVIDENCE_MAX:
                row.update(category='unresolved ARM/Mixed',reason='source exceeds mode-evidence read cap')
            else:
                row.update(category='ARM/Mixed in other sources')
        counts[row['category']]+=1
        details.append(row)
    if not roster:
        status='HOLD'
    elif counts['ARM/Mixed in other sources'] or case.get('explicit_outline_hits') or case.get('build_exit')!=0:
        status='FAIL'
    elif counts['unresolved ARM/Mixed'] or counts['Unknown-code'] or not counts['Thumb']:
        status='HOLD'
    else:
        status='RECLASSIFIED'
    return dict(package=name,case=case['case'],status=status,counts=dict(counts),objects=details,
                original_status=case['status'],original_argv_gaps=len(case.get('objects_without_matching_compile_argv',[])),
                original_outline=case.get('explicit_outline_hits',[]),
                original_build_exit=case.get('build_exit'))


def first_error(folder, deadline, pinned=None):
    backup=None
    # GBS mirrors build stdout when available. The secondary local RPM logs cover silent GBS wrappers.
    for p in logs(folder):
        if pinned is not None:
            key=str(p.relative_to(folder))
            if key not in pinned or sha(p.read_bytes())!=pinned[key]:
                continue
        with p.open(errors='replace') as f:
            for i,l in enumerate(f,1):
                if i%4096==0:
                    remain(deadline,1)
                line=strip_ansi(l.rstrip())
                if ERROR.search(line) and not CASCADE.search(line):
                    return dict(log=str(p.relative_to(folder)),line=i,error=line[:650])
                if not backup and (CASCADE.search(line) or re.search(
                        r'\b(?:permission denied|no space left on device|nothing provides|command not found)\b',line,re.I)):
                    backup=dict(log=str(p.relative_to(folder)),line=i,
                                environment_or_cascade=line[:650])
    return backup


def fixture_source(folder, spec, case, out, deadline):
    orig=folder/'src'
    need(orig.is_dir() and (orig/'.git').is_dir() and orig.resolve().is_relative_to(folder.resolve()),
         'retained source fixture is missing')
    head=case.get('source_fixture_git','')
    need(bool(re.fullmatch(r'[a-f0-9]{40}',head)), 'no pinned original source fixture commit')
    dst=out/'src'
    git=['git','-c','core.hooksPath=/dev/null']
    args_run(git+['clone','--quiet','--no-hardlinks','--no-checkout','--',str(orig),str(dst)],deadline,120)
    args_run(git+['checkout','-q','--detach',head],deadline,120,cwd=dst)
    need(args_run(git+['rev-parse','HEAD'],deadline,cwd=dst).decode().strip()==head,
         'source fixture git hash differs')
    specs=[p for p in dst.rglob(spec) if valid_file(p,dst)]
    need(len(specs)==1,'control source does not contain exactly one matching spec')
    for prefix,dirs,files in os.walk(dst,followlinks=False):
        if '.git' in dirs:
            dirs.remove('.git')
        d=Path(prefix)
        for file in dirs+files:
            p=d/file
            if p.is_symlink():
                need(p.resolve().is_relative_to(dst),'external source symlink: '+file)
    return dst


def control(audit,d,name,config,out,deadline):
    case=named_case(d,name)
    if not case:
        return dict(package=name,status='HOLD',reason='no exact original case/fixture')
    tag=case['case']
    folder=PRIOR/('case-'+tag)
    result=dict(package=name,case=tag,u1_exit=case.get('build_exit'),
                original=first_error(folder,deadline,case.get('log_hashes',{})),source_fixture_git=case.get('source_fixture_git'))
    if case.get('build_exit') is None:
        result.update(status='HOLD',reason='original terminal build status is not retained')
        return result
    if config is None:
        result.update(status='HOLD',reason='live exact rebuilt Product/Base or config failed verification')
        return result
    try:
        spec=Path(d['build_matrix']['plan'][tag]).name
        need(bool(re.fullmatch(r'[A-Za-z0-9_.+@-]+\.spec',spec)), 'invalid retained spec name')
        dest=out/('control-'+name)
        dest.mkdir()
        source=fixture_source(folder,spec,case,dest,deadline)
        cfg=audit['stage_config'](A,dest)
        result['control']=run_gbs(dest,source,spec,cfg,config,deadline,1200)
        result['control']['first_error']=first_error(dest,deadline)
    except (OSError,ValueError,KeyError,subprocess.SubprocessError) as e:
        result.update(status='HOLD',reason=str(e)[:500])
        return result
    gcc=result['control']
    u1_failed=result['u1_exit']!=0
    if 'hold' in gcc:
        result.update(status='HOLD',reason=gcc['hold'])
    elif u1_failed and gcc['exit']==0:
        if result['original'] and 'error' in result['original']:
            result.update(status='U1-ONLY FAILURE',reason='original compiler/linker error, exact unpatched control passed')
        else:
            result.update(status='HOLD',reason='control passed but original compiler/linker error is not retained')
    elif u1_failed:
        result.update(status='BOTH FAILED',reason='not a U1-only failure on this control')
    elif gcc['exit']==0:
        result.update(status='BOTH BUILT',reason='prior status may have been an object/coverage failure')
    else:
        result.update(status='CONTROL FAILED',reason='not a U1-only failure on this control')
    return result


def logical_lines(text):
    current=''
    start=1
    for i,line in enumerate(text.splitlines(),1):
        if not current:
            start=i
        if line.rstrip().endswith('\\'):
            current+=line.rstrip()[:-1]+' '
        else:
            yield start,(current+line).strip()
            current=''
    if current:
        yield start,current.strip()


def code_evidence(path,root):
    raw=bounded_read(path,root,SOURCE_EVIDENCE_MAX).decode(errors='replace')
    strong,headers,maybe,unmatched_ko=[],[],[],[]
    in_files=False
    for num,line in logical_lines(raw):
        if not line or line.startswith('#') and not re.match(r'#\s*include\b',line):
            continue
        if re.match(r'^%(?:files|build|install|prep|check|package|description)(?:[ \t]|$)',line):
            in_files=line.startswith('%files')
        e=[str(path.relative_to(root)),num,line[:310]]
        if KOBJ.search(line) or (in_files and KO_PATH.search(line)):
            strong.append(e)
        elif KO_PATH.search(line):
            unmatched_ko.append(e)
        elif HEADER.search(line):
            headers.append(e)
        elif re.search(r'\bkbuild\b|\bKDIR\b|\bKERNEL_SRC\b|/lib/modules|BuildRequires\s*:.*tztv-kernel',line,re.I):
            maybe.append(e)
    return strong[:8],headers[:8],(maybe+unmatched_ko)[:8]


def classify_exempts(audit,d,deadline):
    data=d['exempt_scan']
    src=audit['SRC']
    gaps=set(data['missing_allowlist'])
    candidates=defaultdict(list)
    for x in data['kernel_candidates']:
        candidates[x['name']].append(x)
    rows=[]
    for name in sorted(candidates):
        remain(deadline,1)
        evidence,headers,weak,errors=[],[],[],[]
        matched=True
        for entry in candidates[name]:
            path=src/entry['path']
            try:
                strong,h,w=code_evidence(path,src)
                saved=entry.get('evidence',[])
                current=set(l[:210] for _,l in logical_lines(path.read_text(errors='replace')))
                if any(l not in current for l in saved):
                    matched=False
                evidence.extend(strong)
                headers.extend(h)
                weak.extend(w)
                # The sibling package is part of the same source checkout as its spec.
                pkg=audit['spec_sources'](path)
                for make in [pkg/'Makefile',pkg/'Kbuild',pkg/'src/Makefile',pkg/'src/Kbuild']:
                    if valid_file(make,src):
                        k,_,_=code_evidence(make,src)
                        evidence.extend(k)
            except (OSError,ValueError) as e:
                errors.append(str(e)[:270])
        if not matched or errors:
            state='HOLD_SOURCE_BINDING'
        elif evidence:
            state='KERNEL_OBJECTS'
        elif headers and not weak:
            state='HEADERS_ONLY'
        else:
            state='HOLD_NEEDS_BUILD_EVIDENCE'
        rows.append(dict(package=name,status=state,not_exempt=name in gaps,
                         evidence=(evidence or weak or headers)[:3],headers=headers[:2],
                         original_spec_paths=[e['path'] for e in candidates[name]],
                         holds=errors,retained_spec_match=matched))
    return dict(counts=dict(Counter(r['status'] for r in rows)),scanned=len(rows),
                previously_unlisted=len(gaps),unmatched_a_source_count=data['unmatched_a_source_count'],
                proposals=[r['package'] for r in rows if r['status']=='KERNEL_OBJECTS' and r['not_exempt']],
                rows=rows)


def emit(data,out):
    raw=(json.dumps(data,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
    (out/'u1-isa-followup.json').write_bytes(raw)
    def packet(value):
        return base64.b64encode(zlib.compress(json.dumps(value,ensure_ascii=False,separators=(',',':')).encode(),9)).decode()
    # Keep the complete object ledger locally. Send counts and representative object evidence
    # if an unusually large assembler-heavy package would exceed a practical paste.
    payload=packet(data)
    if len(payload)>75000:
        light=dict(data)
        light['reclassifications']=[dict(r,objects=r.get('objects',[])[:18],
            total_object_records=len(r.get('objects',[]))) for r in data.get('reclassifications',[])]
        light['packet_scope']='Full counts and exemptions. Up to 18 object records per package in the paste.'
        payload=packet(light)
    total=(len(payload)+5499)//5500
    print('U1_ISA_FOLLOWUP_BEGIN',sha(payload.encode()),total)
    for i in range(total):
        print(f'U1_ISA_FOLLOWUP_PART {i+1}/{total}',payload[i*5500:(i+1)*5500])
    print('U1_ISA_FOLLOWUP_END',sha(raw))
    print('NATIVE_WORKDIR',out)
    print('HQ_STATUS HOLD · No submission')


def baseline(audit,repo,out,deadline):
    data={'phase':'baseline','lanes':{},'decision':'HOLD_NEEDS_BASELINE'}
    for lane in ('LLVM','GCC'):
        repo['fetch'].__globals__['DEADLINE']=min(deadline,time.monotonic()+90)
        folder=out/lane
        folder.mkdir()
        try:
            pub,config=publication(audit,repo,lane,folder)
            data['lanes'][lane]=pub
            read_deadline=min(deadline,time.monotonic()+300)
            repo['fetch'].__globals__['DEADLINE']=read_deadline
            def early(row):
                if lane=='LLVM' and 'Thumb' in row['observed']:
                    data['decision']='PM_REVIEW_THUMB_IN_SHIPPED_LLVM'
                    print('U1_BASELINE_THUMB_OBSERVED',row['role'],row['nevra'],row['observed'],flush=True)
            sample_rpms(repo,pub,folder,read_deadline,early)
            pub['_config']=config
        except (OSError,ValueError,AttributeError,ET.ParseError,subprocess.SubprocessError) as e:
            data['lanes'][lane]=dict(hold=str(e)[:500])
    for lane,pub in data['lanes'].items():
        if 'product' not in pub:
            continue
        try:
            pub['driver']=probe_driver(audit,pub,pub.pop('_config'),lane,out/lane,deadline)
        except (OSError,ValueError,subprocess.SubprocessError) as e:
            pub['driver']=dict(hold=str(e)[:500])
        pub['classified_rpms']=sum(bool(x.get('observed')) for x in pub.get('samples',[]))
    return data


def followup(audit,repo,out,deadline,pm_reference):
    meta,d=retained(audit)
    data=dict(phase='followup',prior=meta,pm_disposition_reference=pm_reference,reclassifications=[],controls=[])
    for n in RECLASSIFY:
        try:
            row=classify_objs(d,n,deadline)
        except (OSError,ValueError,KeyError,subprocess.SubprocessError) as e:
            row=dict(package=n,status='HOLD',reason=str(e)[:500])
        data['reclassifications'].append(row)
    try:
        data['exemptions']=classify_exempts(audit,d,deadline)
    except (OSError,ValueError,KeyError) as e:
        data['exemptions']=dict(hold=str(e)[:500])
    folder=out/'unpatched'
    folder.mkdir()
    config=None
    try:
        repo['fetch'].__globals__['DEADLINE']=min(deadline,time.monotonic()+300)
        pub,p=publication(audit,repo,'LLVM',folder)
        need(p is not None,'exact unpatched build.conf unavailable')
        # Both current Product and Base Prime reads are mandatory before changing any build inputs.
        _,pub['metadata']=rpm_rows(repo,pub,deadline)
        need(sha(bounded_read(audit['PRE'],audit['TOP'],3*MIB))==audit['PRE_SHA'],
             'local unpatched preimage differs')
        config=p
        data['unpatched']=pub
    except (OSError,ValueError,ET.ParseError,AttributeError,subprocess.SubprocessError) as e:
        data['unpatched']=dict(hold=str(e)[:500])
    for name in CONTROLS:
        try:
            row=control(audit,d,name,config,out,deadline)
        except (OSError,ValueError,subprocess.SubprocessError) as e:
            row=dict(package=name,status='HOLD',reason=str(e)[:500])
        data['controls'].append(row)
    return data


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--phase',choices=('baseline','followup'),default='baseline')
    p.add_argument('--work',type=Path,required=True)
    p.add_argument('--budget-seconds',type=int,required=True)
    p.add_argument('--pm-baseline-disposition',default='')
    a=p.parse_args()
    cap=4000 if a.phase=='baseline' else 8100
    need(60<=a.budget_seconds<=cap,'invalid phase budget')
    if a.phase=='followup':
        need(bool(a.pm_baseline_disposition.strip()) and len(a.pm_baseline_disposition)<=240,
             'obtain the PM baseline decision before launching followup')
    out=a.work.resolve()
    need(out.parent==WS.resolve() and out.name.startswith('pm-u1-isa.') and out.is_dir(),
         'work directory must be an isolated Native workspace child')
    audit=load_helper(out,'audit.py')
    repo=load_helper(out,'repo-helper.py')
    deadline=time.monotonic()+a.budget_seconds
    try:
        data=(baseline(audit,repo,out,deadline) if a.phase=='baseline' else
              followup(audit,repo,out,deadline,a.pm_baseline_disposition))
    except (OSError,ValueError,KeyError,AttributeError,ET.ParseError,subprocess.SubprocessError) as e:
        data=dict(phase=a.phase,status='HOLD',reason=str(e)[:800])
    emit(data,out)


if __name__=='__main__':
    main()
