"""Paired ARM object measurements in completed Official package roots, as abuild."""
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile
import zlib

W = Path('/home1/chengkai/vd-tree/workspace')
N5 = W / 'temp/pm0013-pkg.2nlPFS/000-N5-org.tizen.webserver'
CONFIG = W / 'qb-evidence/37777148-TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261125.1/published-build.conf'
CONFIG_SHA = '98690f234ec8b79c728ae624f3ea91b12e6db5d918c70cfacb277d798dc95e03'
WEAK, STRONG = '-fstack-protector', '-fstack-protector-strong'
# Representative CUs with externally observable stack storage at -Os.
CASES = {
    'scalar.c': 'extern void sink(void *); int address(int x){sink(&x);return x;} int leaf(int x){return x+7;}',
    'buffer.c': 'extern void sink(void *); void small(void){char b[3];sink(b);} void large(void){char b[64];sink(b);}',
    'array.c': 'extern void sink(void *); int integers(int n){int v[3]={n,2,3};sink(v);return v[2];}'
}
SHA = lambda b: hashlib.sha256(b).hexdigest()


class Guest:
    def __init__(self, lane):
        self.root = N5 / lane / 'GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.0'
        uid, gid = next(s.split(':')[2:4] for s in (self.root/'etc/passwd').read_text().splitlines()
                        if s.startswith('abuild:'))
        if min(int(uid), int(gid)) <= 0:
            raise ValueError('invalid abuild identity')
        self.prefix = ['sudo','-n','chroot','--userspec='+uid+':'+gid,'--groups='+gid,str(self.root),
                       '/usr/bin/env','LC_ALL=C','PATH=/usr/bin:/bin']
        self.tmp = self.run('mktemp','-d','/tmp/pm0013au.XXXXXX').strip()
        if not re.fullmatch(r'/tmp/pm0013au\.[a-zA-Z0-9]+',self.tmp):
            raise ValueError('invalid guest scratch')
        self.cc = '/usr/bin/armv7l-tizen-linux-gnueabi-clang'
        self.version = self.run('rpm','-q','clang').strip()
        if not re.fullmatch(r'clang-22\.1\.8-9\.1(?:\.armv7l)?',self.version):
            raise ValueError(self.version)

    def run(self,*args,data=None):
        p = subprocess.run(self.prefix+list(args),input=data,capture_output=True,text=True)
        if p.returncode:
            raise ValueError(str(args[:4])+': '+p.stderr[-800:])
        return p.stdout

    def compile(self,cwd,cc,flags,source,stem):
        result = {}
        for mode,option in [('weak',WEAK),('strong',STRONG)]:
            output = self.tmp+'/'+stem+'-'+mode+'.o'
            argv = [cc,*flags,option,'-c',source,'-o',output]
            shell = 'cd "$1" || exit; shift; exec "$@"'
            self.run('/bin/bash','-c',shell,'compile',cwd,*argv)
            trace = self.run('/bin/bash','-c','cd "$1" || exit; shift; exec "$@" 2>&1',
                             'trace',cwd,cc,'-###',*argv[1:])
            cc1 = [shlex.split(s) for s in trace.splitlines() if '"-cc1"' in s]
            level = str(1 if mode=='weak' else 2)
            if len(cc1)!=1 or ['-stack-protector',level] not in [cc1[0][i:i+2] for i in range(len(cc1[0]))]:
                raise ValueError('unproved cc1 protector level')
            dis = self.run('objdump','-drw',output)
            # Request one relocation per line, including in inline-printed (-w) instructions.
            sizes = self.run('size','-A',output)
            sections = re.findall(r'^\s*(\.text(?:\.\S+)?)\s+(\d+)\s+',sizes,re.M)
            if not sections or not sum(int(n) for _,n in sections):
                raise ValueError('no native .text')
            head = self.run('readelf','-h',output)
            if not re.search(r'Machine:\s+ARM\s*$',head,re.M):
                raise ValueError('not ARM')
            functions, sites = [], []
            for line in dis.splitlines():
                label = re.match(r'^\s*[0-9a-f]+ <(.+)>:$',line)
                if label:
                    functions.append(label[1])
                if re.search(r'R_ARM_(?:THM_)?(?:CALL|JUMP24|PC24)\s+__stack_chk_fail(?:_local)?\b',line):
                    if not functions:
                        raise ValueError('unattributed fail call')
                    sites.append(functions[-1])
            result[mode] = dict(argv=argv,cc1=cc1[0],functions=functions,fail_sites=sites,
                                text=sum(int(n) for _,n in sections),sha256=self.run('sha256sum',output).split()[0])
        return result


def policy(guest):
    raw=CONFIG.read_bytes()
    if SHA(raw)!=CONFIG_SHA:
        raise ValueError('build.conf digest')
    # Expand the published clang + common expressions with the retained guest RPM.
    lines=raw.decode().splitlines()
    clang=lines[209].split(None,1)[1]
    common=lines[458].split(None,2)[2]
    if not lines[209].startswith('%__optflags_toolchain_clang ') or not common.startswith('%{__optflags_toolchain} '):
        raise ValueError('published macro selection')
    flags=shlex.split(guest.run('rpm','--define','__optflags_toolchain '+clang,'--eval',common))
    if flags.count(WEAK)!=1 or '-Os' not in flags or any('%{' in f for f in flags):
        raise ValueError('unresolved clang policy '+repr(flags))
    return flags


def package_flags(words):
    retained=[]
    it=iter(words)
    for s in it:
        if s in ('-o','-MF','-MT','-MQ'):
            next(it)
        elif s in ('-MD','-MMD','-MP','-c') or s.startswith('HOOK='):
            continue
        elif s.startswith(('@','-Wp,-M','-save-temps','-fprofile','-MJ','-gsplit-dwarf','-serialize-diagnostics','-Xclang')):
            raise ValueError('unsupported replay option '+s)
        else:
            retained.append(s)
    return retained


def sample(out,lane):
    guest=Guest(lane)
    if lane=='baseline':
        flags=policy(guest)
        for i,(name,source) in enumerate(CASES.items()):
            guest.run('/bin/bash','-c','cat > "$1"','write',guest.tmp+'/'+name,data=source+'\n')
            row=guest.compile(guest.tmp,guest.cc,flags,name,'mechanism'+str(i))
            out['representative'][name]=row
            print('MECHANISM',name,[(k,v['text'],v['fail_sites']) for k,v in row.items()],flush=True)
        expected={'scalar.c':([],['address']), 'buffer.c':(['large'],['large','small']), 'array.c':([],['integers'])}
        for name,(weak,strong) in expected.items():
            r=out['representative'][name]
            if any(sorted(set(r[k]['fail_sites']))!=want for k,want in [('weak',weak),('strong',strong)]):
                raise ValueError('unexpected positive/negative control '+name)
    lane_dir=N5/lane
    proof=json.loads((N5/'n5-cu-proof.json').read_bytes())['lanes'][lane]['cu']
    commands=[shlex.split(s) for s in (lane_dir/'driver-argv.txt').read_text().splitlines() if s.startswith('PM12_DRIVER compile ')]
    for name in ('server.c','buffer.c','main.cpp'):
        records={(r[2],r[3]) for r in proof if Path(r[2]).name==name and 'clang version' in r[4]}
        for i,(src,cwd) in enumerate(sorted(records)):
            if not cwd.startswith('/home/abuild/rpmbuild/BUILD/org.tizen.webserver-0.4/'):
                continue
            def absolute(p):
                return os.path.normpath(os.path.join(cwd,p))
            srcpath=absolute(src)
            selected=set()
            for _,_,driver,*args in commands:
                inputs=[s for s in args if Path(s).name==name and absolute(s)==srcpath]
                if len(inputs)==1:
                    flags=package_flags(args)
                    flags.remove(inputs[0])
                    selected.add((Path(driver).name,tuple(flags)))
            if len(selected)!=1:
                print('CU_HOLD',lane,src,'matching commands',len(selected))
                continue
            driver, flags=selected.pop()
            cc='/usr/bin/'+driver
            if not re.fullmatch(r'(?:armv7l-tizen-linux-gnueabi-)?clang(?:\+\+)?',driver):
                raise ValueError('unexpected compiler')
            try:
                row=guest.compile(cwd,cc,flags,src,'pkg'+name+str(i))
            except ValueError as exc:
                print('CU_HOLD',lane,src,str(exc)[:350])
                continue
            row['source_sha256']=guest.run('sha256sum',srcpath).split()[0]
            out[lane][srcpath]=row
            print('WEBSERVER_CU',lane,name,[(k,row[k]['text'],len(row[k]['fail_sites'])) for k in ('weak','strong')],flush=True)


def main():
    dest=Path(tempfile.mkdtemp(prefix='pm0013au-replay.',dir=W/'temp'))
    print('WORKDIR',dest,flush=True)
    out={'representative':{},'baseline':{},'treatment':{}}
    try:
        for lane in ('baseline','treatment'):
            sample(out,lane)
        common=set(out['baseline']) & set(out['treatment'])
        common={p for p in common if out['baseline'][p]['source_sha256']==out['treatment'][p]['source_sha256']}
        if not common:
            raise ValueError('no matched real CU pairs')
        for lane in ('baseline','treatment'):
            print('MATCHED_OBJECT_TEXT',lane,len(common),[(k,sum(out[lane][p][k]['text'] for p in common)) for k in ('weak','strong')])
    finally:
        raw=json.dumps(out,sort_keys=True).encode()
        (dest/'results.json').write_bytes(raw)
        packet=base64.b64encode(zlib.compress(raw,9)).decode()
        (dest/'results.packet').write_text('\n'.join(packet[i:i+12000] for i in range(0,len(packet),12000))+'\n')
        print('RESULT_SHA256',SHA(raw),'pages',(len(packet)+11999)//12000,'export: cat',dest/'results.packet')
if __name__=='__main__':
    main()
