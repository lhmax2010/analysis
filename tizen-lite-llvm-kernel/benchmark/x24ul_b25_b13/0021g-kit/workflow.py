"""Reuse the 0021f workstation probes and explicit board bindings."""
from datetime import datetime
import json
from pathlib import Path
import sys

sys.path.append('.0021e')
from importlib.util import module_from_spec, spec_from_file_location

spec = spec_from_file_location('settle_helpers', '.0021e/settle.py')
helpers = module_from_spec(spec)
spec.loader.exec_module(helpers)
helpers.capture.WORK = Path('.0021g')


def sdb_context(rows, epoch, event_uptime):
    target = epoch+float(event_uptime)
    nearby = []
    reconnect_active = False
    for row in rows:
        start = datetime.fromisoformat(row['workstation_time']).timestamp()
        end = datetime.fromisoformat(row.get('end_time',row['workstation_time'])).timestamp()
        if start <= target + 12 and end >= target - 12:
            nearby.append(row)
        is_reconnect = 'sdb connect ' in row['command'] or row['output'].startswith('boot-probe-')
        if is_reconnect and start <= target+5 and end >= target-5:
            reconnect_active = True
    return {'clock_basis':'host time aligned with the same boot /proc/uptime; printk clock may differ',
            'reconnect_within_5s':reconnect_active,'nearby_commands':nearby}
