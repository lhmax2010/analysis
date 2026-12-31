import json
from datetime import datetime
from pathlib import Path
import sys

board = sys.argv[1]
root = Path('.0021f')
for result in sorted(root.glob(f'settle-{board}-*/v74-events.json')):
    boot_dir = result.parent
    if boot_dir.name.endswith('01-resume'):
        commands = Path(f'.0021e/settle-{board}-01/commands.jsonl')
    else:
        commands = boot_dir/'commands.jsonl'
    rows = [json.loads(line) for line in commands.read_text().splitlines()]
    good = next(row for row in rows if row['output'].startswith('boot-probe-')
                and row['exit_code'] == 0 and row['uptime_s'] is not None)
    boot_epoch = datetime.fromisoformat(good['workstation_time']).timestamp()-float(good['uptime_s'])
    data = json.loads(result.read_text())
    for event in data['sdb']:
        uptime=float(event['uptime_s'])
        context=[]
        for row in rows:
            delta=datetime.fromisoformat(row['workstation_time']).timestamp()-boot_epoch-uptime
            if abs(delta) <= 15:
                context.append({'seconds_from_event_estimate':round(delta,3),**row})
        event['sdb_context'] = {
            'method':'host time anchored to first confirmed same-boot /proc/uptime; printk and /proc clocks can differ by seconds',
            'first_confirmed_probe':good,
            'reconnect_in_5s_window':any(abs(row['seconds_from_event_estimate'])<=5 and
                                        row['output'].startswith(('reconnect-','boot-probe-'))
                                        for row in context),
            'nearby_commands':context}
    result.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
