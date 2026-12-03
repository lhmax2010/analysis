"""One attended GBS build. Recompile coreutils cat.c inside the configured guest."""
import base64
import configparser
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import zlib

from summary import census, losses

HERE = Path(__file__).resolve().parent
T = Path('/home1/chengkai/vd-tree/workspace/temp')
BASE = '20261113.1'

def load(name):
    return runpy.run_path(str(HERE / (name + '.py.txt')))

def instrument(spec, driver):
    pattern = r'(?m)^%build[ \t]*$'
    if len(re.findall(pattern, spec)) != 1:
        raise ValueError('ambiguous %build')
    setup = """export PM13_GUARD_DIR=%{_builddir}/.pm13at
for tool in mkdir cat chmod ln; do
    command -v "$tool" >/dev/null || { echo "GUARD_MISSING_TOOL $tool"; exit 2; }
done
mkdir -p "$PM13_GUARD_DIR/bin"
cat >"$PM13_GUARD_DIR/bin/clang" <<'PM13AT_DRIVER'
""" + driver.replace('%','%%') + """
PM13AT_DRIVER
chmod 755 "$PM13_GUARD_DIR/bin/clang"
ln -s clang "$PM13_GUARD_DIR/bin/armv7l-tizen-linux-gnueabi-clang"
export PATH="$PM13_GUARD_DIR/bin:$PATH"
"""
    return re.sub(pattern, lambda m: m[0]+'\n'+setup, spec)

def measurements(path):
    def elf(*args):
        return subprocess.check_output(['readelf', *args, path], text=True)
    header = elf('-h')
    if not re.search(r'Machine:\s+ARM\s*$', header, re.M) or not re.search(r'Type:\s+REL\b', header):
        raise ValueError('expected native ARM relocatable object')
    sections = elf('-SW')
    code = re.findall(r'^\s*\[\s*\d+\]\s+\S+\s+PROGBITS\s+\w+\s+\w+\s+([\da-f]+)\s+\w+\s+\w*X\w*\s',sections,re.I|re.M)
    if not sum(int(s,16) for s in code):
        raise ValueError('no native executable code')
    rels = elf('-rW')
    refs = [s for s in rels.splitlines() if re.search(r'\b__stack_chk_(?:fail(?:_local)?|guard)\b',s)]
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'exec_bytes':sum(int(s,16) for s in code),
            'fail_relocs':sum('__stack_chk_fail' in line for line in refs),'guard_relocs':sum('__stack_chk_guard' in line for line in refs),
            'relocations':refs}

def main():
    if HERE.parent != T: raise ValueError('fresh workspace staging directory required')
    pkg, repo, ole = load('pkg'), load('image-repo-lib'), load('olevel')
    tracks = load('tracks')
    old, buildconf, _ = ole['capture_identity'](tracks['CAP'])
    conf = (T.parent.parent / 'config/gbs_vd_llvm_11.16_qb37777148.conf').read_bytes()
    cfg = configparser.ConfigParser(interpolation=None)
    cfg.read_string(conf.decode())
    repos = cfg[cfg['general']['profile']]['repos'].split(',')
    base = repo['PREFIX'] + BASE + '/'
    if [cfg[r.strip()]['url'].rstrip('/')+'/' for r in repos] != [old, base]:
        raise ValueError('published repo or order differs')
    conf, _ = pkg['dependency_product'](conf, old, base, repo)
    root = HERE/'GBS-ROOT'
    conf, n = re.subn(rb'(?m)^([ \t]*buildroot[ \t]*=)[^\r\n]+', lambda m:m[1]+b' '+os.fsencode(root), conf)
    if n != 1 or root.exists():raise ValueError('isolated GBS root')
    gbsconf = HERE/'probe.conf'
    gbsconf.write_bytes(conf)
    inv=tracks['inventories'](HERE)
    rec, = [r for r in inv if r['repo']=='Base' and r['name']=='coreutils' and r['arch']=='armv7l']
    paths, _, _ = census()
    cat, = [r for r in losses(paths)['ssp']['coreutils'] if r['path'] == '/usr/bin/cat']
    rpm = repo['cached_rpm']((rec['url'], rec['sha256']), HERE)
    dump = subprocess.check_output(['rpm', '-qp', '--dump', rpm], text=True)
    digests = {r.split()[3] for r in dump.splitlines() if r.split()[0] in ('/bin/cat', '/usr/bin/cat')}
    if digests != {cat['llvm_sha256']}:
        raise ValueError('Base RPM cat does not match the measured image')
    print('OFFICIAL_CAT', cat['llvm_sha256'], 'GCC_CAT', cat['gcc_sha256'])
    sr = rec['srpm']
    archive=load('matched-qb')['find_srpm'](repo,'official',HERE,sr)
    _,spec=ole['stage_srpm'](sr,dict(path=str(archive),sha256=ole['file_hash'](archive)),HERE)
    spec.write_text(instrument(spec.read_text(),(HERE/'guard-driver.sh').read_text()))
    cpu = str(min(os.sched_getaffinity(0)))
    cmd=['taskset','-c',cpu,'gbs','-c',str(gbsconf),'build','-A','armv7l','-B',str(root),'-D',str(buildconf),
         '--threads','1','--style','obs',str(spec.parent)]
    print('WORKDIR',HERE,'SOURCE',sr,'BASE',base,'GBS_LOG',HERE/'gbs.log',flush=True)
    rc=pkg['run_owned'](cmd,spec.parent,HERE/'gbs.log',12*3600,False)
    if rc:raise ValueError('GBS rc '+str(rc)+'; see gbs.log')
    guest,=(root/'local/BUILD-ROOTS').glob('scratch.armv7l.*')
    samples=sorted((guest/'home/abuild/rpmbuild/BUILD/.pm13at').glob('sample.*'))
    if not samples: raise ValueError('no intercepted cat.c compile in the retained root')
    for d in samples:
        compiler=(d/'compiler').read_text().strip()
        if not re.fullmatch(r'clang-22\.1\.8-9\.1(?:\.armv7l)?',compiler):raise ValueError('unexpected compiler '+compiler)
        values={m:measurements(d/(m+'.o')) for m in ('as-built','repeat','strong')}
        proof=dict(compiler=compiler,cwd=(d/'cwd').read_text().strip(),source=(d/'source.sha256').read_text().strip(),
                   argv=(d/'argv').read_bytes().decode().rstrip('\0').split('\0'),objects=values)
        (d/'proof.json').write_text(json.dumps(proof,indent=2))
        if values['as-built']!=values['repeat']:
            print('GUARD_BASELINE_HOLD',d, 'as-built and repeated object differ')
            continue
        print('GUARD_CU',proof['source'],compiler,[(k,v['exec_bytes'],v['fail_relocs'],v['guard_relocs']) for k,v in values.items()],
              'options',[s for s in proof['argv'] if 'stack-protector' in s], 'proof',d/'proof.json')
        raw=(d/'proof.json').read_bytes()
        print('GUARD_PACKET', hashlib.sha256(raw).hexdigest(),base64.b64encode(zlib.compress(raw,9)).decode())
if __name__=='__main__':
    with (T/'pm0013-pkg.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        load('pkg')['admit_lane'](HERE,10,4)
        main()
