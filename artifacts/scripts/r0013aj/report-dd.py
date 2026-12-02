"""Use the reviewed 0013ai report with PM's two scheduler replacement metrics."""
from pathlib import Path
import hashlib
import runpy
import sys

parser=Path(sys.argv.pop(1))
if hashlib.sha256(parser.read_bytes()).hexdigest()!='30cfbbc11c00d3c5ef6fe47a82a03096757867f40f70c97d59eba20010118394':
    sys.exit('Unexpected report file')
if len(sys.argv) != 3 or sys.argv[1] not in ('report','export'):
    sys.exit('Expected report/export and the final cohort directory')
import json
from hdmi_protocol import boot_condition, check_root
root=Path(sys.argv[2])
check_root(root)
checked=set()
for receipt in (root/'records').glob('*/*/*.json'):
    row=json.loads(receipt.read_text())
    folder=root/row['qb']/row['boot']
    if folder not in checked:
        boot_condition(folder)
        checked.add(folder)
    metric=row['metric']
    if metric.startswith('available_') or metric in ('slab_kib','memtotal_kib','modules_bytes'):
        target=int(metric.split('_')[1]) if metric.startswith('available_') else 360
        rows=json.loads((folder/'home-idle-gates.json').read_text())
        match=[s for s in rows if s['target']==target and s['technical_pass'] and s['focus'][0][2]=='TA_native-home']
        if len(match)!=1 or row['source']!=str((folder/match[0]['source']).relative_to(root)):
            sys.exit('Unqualified idle source: '+str(receipt))
api=runpy.run_path(str(parser))
api['METRICS'].pop('sched_s')
api['METRICS'].update(syscall_s='perf',pipe_s='perf')
api['main']()
