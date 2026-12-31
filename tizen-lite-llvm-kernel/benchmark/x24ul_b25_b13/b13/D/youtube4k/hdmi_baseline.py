"""Apply the one v7.9 HDMI1 press/release permitted before each T0."""
import json
from pathlib import Path
import re
import sys
import time

from board import case, helpers, network, save, usb_baseline
from collect_u11 import DEVICES, KEYMAP, hdmi_command, hdmi_plan
from tv_state import SOURCE_READ, is_hdmi1
import collect


def drive(board,n):
    folder=case(board,n)
    boot=json.loads((folder/'ready.json').read_text())['boot_id']
    r=helpers.Recorder(board,folder.name+'/hdmi-baseline',boot)
    if r.peers('peer')!='0':
        raise RuntimeError('HDMI1 baseline UID or SDB peer changed')
    helpers.usb_check(r,usb_baseline(board))
    network(r,'network')
    helpers.get(r,'source-before',SOURCE_READ)
    keys=helpers.get(r,'keymap',KEYMAP,12)
    events=helpers.get(r,'devices',DEVICES,12)
    code,event,name,plan=hdmi_plan(keys,events)
    (r.out/'key-selection.txt').write_text(plan)
    if code!=363 or event!='event1' or not re.search(r'rc device|infrared|\bir\b',name,re.I):
        raise RuntimeError('HDMI1 keycode 363 on the verified event1 remote is unavailable')
    kit=hdmi_command(boot,code,event,name)
    assert kit.count('up >= 0 && up < 200')==1
    # The attended test happens after 600 s, unlike measured block A.
    cmd=kit.replace('up >= 0 && up < 200','up >= 600')
    (r.out/'injection-command.txt').write_text(cmd+'\n')
    wire=collect.shell_request(('(\n'+cmd+'\n) 2>&1; r=$?; echo; echo STATUS=$r').encode())
    if wire is None:
        raise RuntimeError('Input receipt would require a temporary upload')
    marker=r.out/'one-injection.json'
    with marker.open('x') as output:
        json.dump(dict(boot_id=boot,event=event,keycode=code),output)
    collect.SDB=r.sdb
    output=collect.sh(cmd,12)
    (r.out/'injection-output.txt').write_text(output+'\n')
    stamped=re.search(r'(?m)^INJECTION_UPTIME\|([\d.]+)$',output)
    if not stamped or float(stamped[1])<600 or 'HDMI1_PRESS_RELEASE|done' not in output.splitlines():
        raise RuntimeError('Single HDMI1 press/release could not be verified')
    deadline=time.monotonic()+15
    i=0
    while time.monotonic()<deadline:
        i+=1
        state=helpers.get(r,f'source-after-{i:02d}',SOURCE_READ)
        if is_hdmi1(state):
            break
        time.sleep(1)
    else:
        raise RuntimeError('HDMI1 source did not settle')
    start=float(r.last_uptime)
    time.sleep(60)
    state=helpers.get(r,'source-after-60s',SOURCE_READ)
    if not is_hdmi1(state) or float(r.last_uptime)-start<60:
        raise RuntimeError('HDMI1 60-second baseline not verified')
    save(folder/'hdmi-ready.json',dict(boot_id=boot,event=event,keycode=code,
          injection_uptime_s=float(stamped[1]),confirmed_uptime_s=start,settled_uptime_s=float(r.last_uptime)))
    print(f'.{board} run {n}: HDMI1 verified after {float(r.last_uptime)-start:.2f} s',flush=True)


if __name__=='__main__':
    drive(sys.argv[1],int(sys.argv[2]))
