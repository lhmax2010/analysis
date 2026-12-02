#!/usr/bin/env python3
"""Workstation SDB interposer. Save timestamped argv before dispatch and bind shell reads to boot ID."""
import datetime
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import uuid

args = sys.argv[1:]
root = Path(os.environ['BOARD_AUDIT_ROOT']).resolve()
scope = os.environ['BOARD_AUDIT_BOOT']
qb = os.environ['BOARD_AUDIT_QB']
ident = str(uuid.uuid4())
boot_pattern = r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}'
if not re.fullmatch(boot_pattern, scope) or not qb.isdigit():
    sys.exit('Invalid audit context')
def entry(boot, phase, **extra):
    folder = root / qb / boot
    folder.mkdir(parents=True, exist_ok=True)
    row = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), id=ident,
               phase=phase, argv=args, **extra)
    with (folder/'sdb-audit.jsonl').open('a') as f:
        f.write(json.dumps(row, ensure_ascii=False)+'\n')
        f.flush()
        os.fsync(f.fileno())
entry(scope, 'dispatch')
real = '/home/toolchain/.local/bin/sdb'
argv = list(args)
prefix = 'read -r pm_audit_boot < /proc/sys/kernel/random/boot_id; printf "PM_AUDIT_BOOT %s\\n" "$pm_audit_boot"; '
if len(args)==4 and args[:3]==['-s',os.environ['BOARD_AUDIT_SERIAL'],'shell']:
    argv[-1] = prefix + argv[-1]
p = subprocess.run([real]+argv,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
out=p.stdout
boot=scope
if argv!=args:
    m=re.search(rb'(?m)^PM_AUDIT_BOOT ([-0-9a-f]{36})\r?\n',out)
    if m and re.fullmatch(boot_pattern,m[1].decode()):
        boot=m[1].decode()
        out=out[:m.start()]+out[m.end():]
entry(boot,'result',rc=p.returncode,dispatch_boot=scope,boot_probe=prefix if argv!=args else None)
sys.stdout.buffer.write(out)
sys.exit(p.returncode)
