"""Read this boot's service and swap evidence and classify active zram swap."""
import argparse
from pathlib import Path
import json
import re
import subprocess
import time

parser = argparse.ArgumentParser(description=__doc__)
for arg in ('root','serial','qb','boot'):
    parser.add_argument(arg)
a = parser.parse_args()
folder = Path(a.root)/a.qb/a.boot
if not (folder/'identity.log').is_file():
    raise SystemExit('Missing verified identity')
cmd = """cat /proc/sys/kernel/random/boot_id
cat /proc/uptime
echo STATUS
LC_ALL=C SYSTEMD_COLORS=0 systemctl --no-pager status kzram.service -l
echo STATUS_RC=$?
echo JOURNAL
LC_ALL=C SYSTEMD_COLORS=0 journalctl --no-pager -b -u kzram.service
echo JOURNAL_RC=$?
echo SWAPS
cat /proc/swaps
echo SWAPS_RC=$?
echo DEVICES
for d in /sys/block/zram*; do
    test -d "$d" || continue
    echo DEVICE "$d" MAJ_MIN "$(cat "$d/dev")"
    for n in disksize comp_algorithm mm_stat; do
       echo "$d/$n"; cat "$d/$n"; echo READ_RC=$?
    done
done
echo FREE
free
echo FREE_RC=$?
cat /proc/sys/kernel/random/boot_id"""
p = subprocess.run(['sdb','-s',a.serial,'shell',cmd], capture_output=True, timeout=40)
name=f'zram-{time.time_ns()}'
(folder/(name+'.log')).write_bytes(p.stdout+p.stderr)
lines=p.stdout.decode(errors='replace').splitlines()
if p.returncode or lines[:1]!=[a.boot] or lines[-1:]!=[a.boot]:
    raise SystemExit('Boot continuity missing')
start=lines.index('SWAPS')
end=lines.index('DEVICES')
rows=lines[start+1:end]
if not rows or not rows[0].startswith('Filename') or rows[-1]!='SWAPS_RC=0':
    raise SystemExit('Incomplete swap inventory')
swaps=[line.split()[0] for line in rows[1:-1] if line.strip()]
devices=[line.split()[1] for line in lines[end+1:lines.index('FREE')] if line.startswith('DEVICE ')]
# A vendor block alias can remain ambiguous when zram devices exist.
active=any(re.fullmatch(r'zram\d+', Path(path).name) for path in swaps)
state='zram active' if active else 'zram inactive' if not swaps else 'swap device identity unverified'
result=dict(boot=a.boot,qb=a.qb,state=state,swaps=swaps,devices=devices,source=name+'.log')
configuration = {}
for device in devices:
    size_key = device + '/disksize'
    algo_key = device + '/comp_algorithm'
    size = lines[lines.index(size_key)+1] if size_key in lines else ''
    algo = lines[lines.index(algo_key)+1] if algo_key in lines else ''
    match = re.search(r'\[([^]]+)\]', algo)
    configuration[device] = dict(disksize_bytes=int(size) if size.isdecimal() else None,
                                 algorithm=match[1] if match else None)
profile = dict(state=state, swap_paths=sorted(swaps), devices=configuration)
baseline = json.loads((Path(a.root)/'operator/A-zram-profile.json').read_text())
result.update(profile=profile, memory_profile_matches_A=(profile == baseline))
(folder/(name+'.json')).write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
