"""Qualify the boot using the operator's final test condition and the target's own evidence."""
import hashlib
import json
from pathlib import Path
import re

PROTOCOL = '6a07a12690d773a1a7dee34a7ab865a5a2aa7ed0616ce9ab34effc73dca42109'

def check_root(root):
    p = root/'operator/final-protocol.txt'
    if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != PROTOCOL:
        raise ValueError('Final HDMI-out cohort required')

def boot_condition(folder):
    check_root(folder.parent.parent)
    boot = folder.name
    early = (folder/'hdmi-early.log').read_text()
    plain=re.sub(r'\x1b\[[0-9;]*m', '', early)
    if re.search(r'eSrc\s*=\s*0x[0-9a-f]+,\s*5v\(1\)|JackId_Status\[Connect(?:ed)?\]', plain, re.I):
        raise ValueError(f'{boot}: HDMI signal conflicts with unplugged baseline')
    if boot not in early.splitlines() or not re.search(r'eSrc\[0x80002\]\s*:\s*disconnect|Current_Src\[0x80002\], JackId_Status\[Disconnect\]', plain, re.I):
        raise ValueError(f'{boot}: missing boot-matched HDMI disconnect')
    logs = list(folder.glob('pm0013aj-*-360-*.png.log'))
    for path in logs:
        lines = path.read_text().splitlines()
        if boot not in lines:
            continue
        hits = [s.strip() for s in lines if 'TA_native-home:' in s and 'sourceState=SOURCE_STATE_NO_SIGNAL' in s]
        if hits:
            return dict(boot=boot, hdmi='disconnected', source='Home: no signal', event=hits[0],
                        hdmi_log='hdmi-early.log', home_log=path.name,
                        antenna='unchanged', usb='same port', idle_input='none per PM protocol')
    raise ValueError(f'{boot}: missing boot-matched Home NO_SIGNAL')

def write_condition(folder):
    condition = boot_condition(folder)
    (folder/'cabling-and-signal.json').write_text(json.dumps(condition, indent=2)+'\n')
    return condition
