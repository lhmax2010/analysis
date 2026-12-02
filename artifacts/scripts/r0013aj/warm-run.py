"""One attended image's warm campaign. Requires the host-side command audit interposer."""
from pathlib import Path
import json
import os
import re
import shutil
import subprocess
import sys
import time

here=Path(__file__).resolve().parent
root=Path(os.environ['BOARD_AUDIT_ROOT'])
qb=os.environ['BOARD_AUDIT_QB']
serial=os.environ['BOARD_AUDIT_SERIAL']
kit=Path(sys.argv[1]).resolve()
first,last=map(int,sys.argv[2:])
if not 1<=first<=last<=5 or Path(shutil.which('sdb')).resolve()!=here/'audit-sdb.py':
    sys.exit('Invalid trial range or absent audit interposer')
sdb=['sdb','-s',serial]
kitcmd=[sys.executable,'-B',str(kit)]

def remote(command, timeout=20):
    return subprocess.check_output(sdb+['shell',command],timeout=timeout).decode(errors='replace').strip()

def account(mode, uid):
    subprocess.run(sdb+['root',mode],check=True,timeout=20)
    for _ in range(12):
        if remote('id -u')==uid: return
        time.sleep(1)
    raise RuntimeError(f'Account transition to {uid} unverified')

def witness(prior):
    until=time.monotonic()+240
    while time.monotonic()<until:
        try:
            b=remote('cat /proc/sys/kernel/random/boot_id',4)
            if re.fullmatch(r'[a-f0-9-]{36}',b) and b!=prior: return b
        except (subprocess.SubprocessError,OSError): pass
        subprocess.run(['sdb','connect',serial],capture_output=True,timeout=10)
        time.sleep(3)
    raise RuntimeError('No distinct new boot')

def run(n):
    visit=[str(root),serial,qb,str(n)]
    check=subprocess.check_output(kitcmd+['collect']+visit+['id']).decode()
    prior=remote('cat /proc/sys/kernel/random/boot_id')
    if prior not in check or prior!=os.environ['BOARD_AUDIT_BOOT']:
        raise RuntimeError('Previous boot identity changed')
    if (root/'records'/qb/'warm_home_s'/f'{n}.json').exists():
        raise RuntimeError('Trial already has a warm timing receipt')
    if remote('id -u')!='5001':
        raise RuntimeError('Expected normal SDK account before warm trial')
    account('on','0')
    print('REBOOT',n,prior,flush=True)
    out=remote('/usr/sbin/reboot')
    if out: print('REBOOT_RESPONSE',out,flush=True)
    boot=witness(prior)
    os.environ['BOARD_AUDIT_BOOT']=boot
    folder=root/qb/boot
    folder.mkdir(exist_ok=True,parents=True)
    (folder/'warm-reboot.json').write_text(json.dumps(dict(trial=n,previous_boot=prior,boot=boot,
                                                           method='/usr/sbin/reboot'))+'\n')
    if remote('id -u')!='5001': account('off','5001')
    subprocess.run(kitcmd+['collect']+visit+['id'],check=True)
    (folder/'hdmi-early.log').write_text(remote('cat /proc/sys/kernel/random/boot_id; dmesg | grep -Ei "ENUM_INPUT:|JackId_Status|eSrc.*disconnect" | tail -60')+'\n')
    until=time.monotonic()+300
    while time.monotonic()<until:
        clock=remote('cat /proc/sys/kernel/random/boot_id; cat /proc/uptime; systemctl show -p FinishTimestampMonotonic -p SystemState; cat /proc/sys/kernel/random/boot_id')
        lines=clock.splitlines()
        m=re.search(r'(?m)^FinishTimestampMonotonic=(\d+)\s*$',clock)
        if lines[0]!=boot or lines[-1]!=boot: raise RuntimeError('Boot changed')
        if m and 0<int(m[1])<=float(lines[1].split()[0])*1e6:break
        time.sleep(4)
    else:raise RuntimeError('Warm boot clock unavailable')
    evidence=folder/'warm-completion.log'
    evidence.write_text(clock+'\n')
    cohort=subprocess.check_output([sys.executable,'-B',str(here/'boot-units.py'),str(root),serial,qb,boot]).decode()
    if not cohort.startswith('MATCH_A '):raise RuntimeError(cohort)
    subprocess.run(kitcmd+['record']+visit+[boot,'warm_home_s',str(int(m[1])/1e6),str(evidence)],check=True)
    account('on','0')
    up=remote('cat /proc/uptime')
    if float(up.split()[0])>=360:raise RuntimeError('Late memory sampler start')
    (folder/'warm-sampler-start.log').write_text(up+'\n')
    print('WARM_SAMPLER',n,boot,up,flush=True)
    subprocess.run([sys.executable,'-B',str(here/'warm-roster.py'),str(root),serial,qb,boot],check=True)
    account('off','5001')
    subprocess.run([sys.executable,'-B',str(here/'record-idle.py'),str(kit),str(root),qb,boot],check=True)
    print('WARM_CAPTURED',n,boot,'SDK_UID_5001',flush=True)
try:
    for trial in range(first,last+1):run(trial)
finally:
    if remote('id -u')!='5001': account('off','5001')
    print('SESSION_NORMAL_UID',remote('id -u'),flush=True)
