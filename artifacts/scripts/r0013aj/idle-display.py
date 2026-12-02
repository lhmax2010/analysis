"""Workstation capture; use the audited root session and keep the screenshot bound to this boot."""
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import time

from PIL import Image

folder = Path(sys.argv[1])
boot = folder.name
if not re.fullmatch(r'[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}', boot):
    raise SystemExit('Unexpected boot ID')
sdb = ['sdb', '-s', os.environ['BOARD_AUDIT_SERIAL']]
def shell(command):
    return subprocess.check_output(sdb + ['shell', command], timeout=30).replace(b'\r\n', b'\n')
if folder.parent.name != os.environ['BOARD_AUDIT_QB']:
    raise SystemExit('Unexpected image folder')
if shell('cat /proc/sys/kernel/random/boot_id; id -u').splitlines() != [boot.encode(), b'0']:
    raise SystemExit('Boot or account mismatch')
up = float(shell('cat /proc/uptime').split()[0])
window = '360' if 355 <= up <= 365 else 'supplemental'
name = f'pm0013aj-{boot}-{window}-{time.time_ns()}.png'
remote = '/root/' + name
log = folder / (name + '.log')
def append(data):
    with log.open('ab') as f:
        f.write(data + b'\n')
append(f'UPTIME {up} {window}'.encode())
def source():
    append(shell('cat /proc/sys/kernel/random/boot_id; cat /proc/uptime; '
                 'gdbus call --system --dest org.tizen.tv.avoc --object-path /org/tizen/tv/avoc '
                 '--method org.tizen.tv.avoc.AvOutputControl.GetPictureInformation; '
                 'read -r up rest < /proc/uptime; end=${up%.*}; '
                 'vlogutil -s -v hwclock --start-from=$((end-60)) --end-to=$end | '
                 'grep -iE "current_source|no.?signal|signal.?status|signal.?detected|input.?source|source.?switch|source.?changed|signal.?lock|JackId_Status|cable removed|hotplug" | tail -60'))
cmd = f'test ! -e {remote} && /usr/bin/enlightenment_info -dump_screen -p /root/ -n {name}'
append(shell(cmd))
for _ in range(5):
    digest = shell(f'if test -s {remote}; then sha256sum {remote}; fi').split()
    if digest and re.fullmatch(rb'[0-9a-f]{64}', digest[0]):
        break
    time.sleep(0.5)
else:
    source()
    sys.exit('Screenshot file unavailable; see ' + str(log))
dest = folder / name
subprocess.run(sdb + ['pull', remote, str(dest)], check=True, stdout=subprocess.PIPE)
if hashlib.sha256(dest.read_bytes()).hexdigest().encode() != digest[0]:
    sys.exit('Screenshot transfer hash mismatch')
append(b'SHA256 ' + digest[0])
try:
    with Image.open(dest) as img:
        append(f'{img.format} {img.size}'.encode())
        img.verify()
finally:
    append(shell(f'rm -- {remote} && test ! -e {remote} && echo REMOVED'))
source()
print(log)
