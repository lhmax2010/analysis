"""Run PM's five audited blocks on the workstation, using the pinned kit's workloads and receipts."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import time
from types import SimpleNamespace

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('kit',type=Path)
p.add_argument('fixture',type=Path)
p.add_argument('--zeros', required=True, choices=['/root/zeros16m'])
p.add_argument('--first', type=int, default=1)
p.add_argument('--last', type=int, default=5)
args=p.parse_args()
here=Path(__file__).resolve().parent
if Path(shutil.which('sdb')).resolve()!=here/'audit-sdb.py':
    sys.exit('Missing boot-scoped command audit')
if hashlib.sha256(args.kit.read_bytes()).hexdigest()!='b10c78221b608a9a41ee92c92b6afdb011db8d09c9be1f623973349cbe0fbb68':
    sys.exit('Collector pin mismatch')
kit=runpy.run_path(str(args.kit))
if args.fixture.stat().st_size!=16777216 or kit['sha'](args.fixture.read_bytes())!=kit['ZERO_SHA']:
    sys.exit('Workstation input mismatch')
if not 1<=args.first<=args.last<=5:sys.exit('Trial number out of range')
a=SimpleNamespace(root=Path(os.environ['BOARD_AUDIT_ROOT']),serial=os.environ['BOARD_AUDIT_SERIAL'],
                  qb=os.environ['BOARD_AUDIT_QB'],run=args.first)
boot,_=kit['identity'](a)
if boot!=os.environ['BOARD_AUDIT_BOOT']:sys.exit('Unexpected boot')
sdb=['sdb','-s',a.serial]
def shell(cmd,timeout=120):
    return subprocess.check_output(sdb+['shell',cmd],timeout=timeout).replace(b'\r\n',b'\n')
def uid():
    return shell('id -u').strip()
def privilege(mode,expected):
    subprocess.run(sdb+['root',mode],check=True)
    for _ in range(8):
        if uid()==expected:return
        time.sleep(1)
    raise RuntimeError('Account transition failed')
if uid()!=b'5001':sys.exit('Expected SDK uid 5001 before bench')
from hdmi_protocol import write_condition
write_condition(a.root/a.qb/boot)
focus=kit['FOCUS']+' || exit 44'
bench=kit['BENCH']
first=bench.index('case "$scheduler" in')
end=bench.index('workload()',first)
bench=bench[:first]+bench[end:]
first=bench.index(' sched) case')
end=bench.index('\n esac;;',first)+len('\n esac;;')
bench=bench[:first]+''' syscall) dd if=/dev/zero of=/dev/null bs=1 count=1000000;;
 pipe) dd if=/dev/zero bs=1 count=1000000 | dd bs=1 of=/dev/null;;'''+bench[end:]
bench=bench.replace('gzip xz file_io sched','gzip xz file_io syscall pipe')
kit['METRICS'].update(syscall_s='perf',pipe_s='perf')
cmd='set -eu\nexport LC_ALL=C\n'+focus+'\nzeros=/root/zeros16m\n'+bench+'\n'+focus+'\necho PM_BENCH_OK'
try:
    privilege('on',b'0')
    storage=shell('df -h /root; df -Pk /root')
    kit['evidence'](a,boot,'df-before-push',storage)
    print(storage.decode(),flush=True)
    free=int(storage.splitlines()[-1].split()[-3])*1024
    prior=shell('if test -e /root/zeros16m; then sha256sum /root/zeros16m; else echo ABSENT; fi').strip()
    if prior==b'ABSENT':
        if free<args.fixture.stat().st_size:raise RuntimeError('Insufficient space')
        subprocess.run(sdb+['push',str(args.fixture),args.zeros],check=True,timeout=120)
    elif prior.split()[0]!=kit['ZERO_SHA'].encode():
        raise RuntimeError('Existing /root/zeros16m differs; preserved')
    verify=shell('sha256sum /root/zeros16m; wc -c /root/zeros16m')
    kit['evidence'](a,boot,'fixture-verified',verify)
    if verify.splitlines()[0].split()[0].decode()!=kit['ZERO_SHA'] or verify.splitlines()[1].split()[0]!=b'16777216':
        raise RuntimeError('TV input failed verification')
    for n in range(args.first,args.last+1):
        a.run=n
        if any((a.root/'records'/a.qb/(m+'_s')/f'{n}.json').exists() for m in ('gzip','xz','file_io','syscall','pipe')):
            raise RuntimeError('Existing trial; refusing to overwrite')
        thermal=shell('for f in /sys/class/thermal/thermal_zone*/temp; do test -r "$f" || continue; echo "$f"; cat "$f"; done')
        data=shell(cmd,timeout=450)
        ev=kit['evidence'](a,boot,'dd-bench-'+str(n),cmd.encode()+b'\nTHERMAL\n'+thermal+b'\nOUTPUT\n'+data)
        if not data.strip().endswith(b'PM_BENCH_OK') or kit['identity'](a)[0]!=boot:
            raise RuntimeError('Bench focus, command or boot failed: '+str(ev))
        # Both dd ends must report transferring the complete byte count.
        if len(re.findall(rb'(?m)^1000000\+0 records out\s*$',data))!=3:raise RuntimeError('Incomplete dd workload: '+str(ev))
        times=re.findall(rb'(?m)^TIME (\w+) ([0-9.]+) ([0-9.]+)$',data)
        if [t[0] for t in times]!=[b'gzip',b'xz',b'file_io',b'syscall',b'pipe']:raise RuntimeError('Timing rows incomplete')
        for name,start,stop in times:kit['save'](a,boot,name.decode()+'_s',round(float(stop)-float(start),4),ev)
        print('BENCH_COMPLETE',n,flush=True)
        if n<args.last:time.sleep(60)
finally:
    privilege('off',b'5001')
    print('BENCH_END SDK_UID_5001',flush=True)
