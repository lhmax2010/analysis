"""Recalculate the three idle gates and publish only accepted raw observations."""
import json
from pathlib import Path
import runpy
import subprocess
import sys
from types import SimpleNamespace
import hashlib

kit_path, root, qb, boot = sys.argv[1:]
if hashlib.sha256(Path(kit_path).read_bytes()).hexdigest() != 'b10c78221b608a9a41ee92c92b6afdb011db8d09c9be1f623973349cbe0fbb68':
    sys.exit('Collector hash mismatch')
kit = runpy.run_path(kit_path)
root = Path(root)
folder = root/qb/boot
subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('idle-review.py')),str(root),qb,boot],check=True)
n = json.loads((folder/'warm-reboot.json').read_text())['trial']
clock = json.loads((root/'records'/qb/'warm_home_s'/f'{n}.json').read_text())
if clock['boot'] != boot:
    sys.exit('Warm timing linked to another boot')
a = SimpleNamespace(root=root,qb=qb,run=n,serial=clock['board'])
for sample in json.loads((folder/'home-idle-gates.json').read_text()):
    if not sample['technical_pass']:
        continue
    t = sample['target']
    mem = sample['memory_kib']
    values = {f'available_{t}_kib': mem['MemAvailable']}
    if t == 360:
        values.update(memtotal_kib=mem['MemTotal'],slab_kib=mem['Slab'],modules_bytes=sample['modules_bytes'])
    raw = folder/sample['source']
    for m,value in values.items():
        dest = root/'records'/qb/m/f'{n}.json'
        if dest.is_file():
            prev = json.loads(dest.read_text())
            if (prev['boot'],prev['source'],prev['value'],prev['sha256']) != (boot,str(raw.relative_to(root)),value,kit['sha'](raw.read_bytes())):
                sys.exit('Conflicting existing receipt')
        else:
            kit['save'](a,boot,m,value,raw)
