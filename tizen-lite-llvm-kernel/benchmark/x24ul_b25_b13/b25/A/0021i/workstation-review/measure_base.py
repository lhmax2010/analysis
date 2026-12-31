"""Additional read-only v7.5 receipts around the frozen X24UL collector."""
import base64
from datetime import datetime
import gzip
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

import collect_u11 as kit
from workflow import helpers, sdb_context
from kernel_health import classify
from capture import ANSI, PLANS, now

one = kit.c.sh
launch = subprocess.run
old_memory_line = kit.c1.memory_line
old_counters = kit.c1.memory_counters
old_g = kit.g


def output_path(argv):
    serial = argv[argv.index('--serial')+1]
    build = argv[argv.index('--expected-build')+1]
    directory = Path(argv[argv.index('--output-dir')+1]) if '--output-dir' in argv else Path('.r3/u11')
    return directory/serial.replace(':','_')/build


def instrument(argv, serial):
    """Record complete SDB command start/end, including during reconnect."""
    if not isinstance(argv,(list,tuple)) or not argv or argv[0] != 'sdb' or serial not in argv:
        return None
    cmd = list(argv)
    if len(cmd) > 4 and cmd[3] == 'shell' and cmd[4].startswith('printf %s '):
        try:
            encoded = base64.b64decode(cmd[4].split()[2],validate=True)
            cmd[4] = (gzip.decompress(encoded) if ' | gzip -dc | sh' in cmd[4] else encoded).decode()
        except (ValueError, IndexError):
            pass
    record = dict(workstation_time=now(),command=' '.join(cmd),argv=cmd,
                  output='boot-probe-kit' if len(cmd)>4 and cmd[:4]==['sdb','-s',serial,'shell'] and cmd[4].startswith('(\n'+kit.c.ID) else '')
    if len(cmd)==6 and cmd[3]=='push' and cmd[5].startswith(kit.c.PUSH_DIR):
        record['pushed_shell']=Path(cmd[4]).read_text()
    return record


def trace(serial, trace_file):
    def run(argv, *args, **kwargs):
        event = instrument(argv, serial)
        if event is None:
            return launch(argv,*args,**kwargs)
        try:
            result = launch(argv,*args,**kwargs)
            event['exit_code'] = result.returncode
            if argv[1]=='connect' or argv[3] in ('root','reboot') or result.returncode:
                output=result.stdout or b''
                event['stdout'] = (output if isinstance(output,str) else output.decode(errors='replace'))[:800]
            return result
        except subprocess.TimeoutExpired:
            event['exit_code'] = 124
            raise
        finally:
            event['end_time'] = now()
            with trace_file.open('a') as f:
                f.write(json.dumps(event,ensure_ascii=False)+'\n')
    subprocess.run = run


def read_compat(run, stage):
    host_start = datetime.fromisoformat(now()).timestamp()
    raw = one("cat /proc/sys/kernel/random/boot_id /proc/uptime; grep '^btime ' /proc/stat; dmesg", 20)
    boot, uptime, clock, data = raw.split('\n',3)
    if boot != run.boot or not clock.startswith('btime '):
        raise RuntimeError(f'{stage} v7.5 kernel receipt changed boot')
    (run.out/(stage+'-dmesg.txt.gz')).write_bytes(gzip.compress(data.encode(),mtime=0))
    result = classify(ANSI.sub('', data))
    result['btime'] = int(clock.split()[1])
    result['host_boot_epoch_estimate'] = host_start - float(uptime.split()[0])
    command_rows=[json.loads(line) for line in TRACE.read_text().splitlines()]
    for event in result['d_sigkill']:
        if event['process']!='sdbd-user':
            continue
        event['sdb_context'] = sdb_context(command_rows,
                                          result['host_boot_epoch_estimate'],event['uptime_s'])
    (run.out/(stage+'-v75.json')).write_text(json.dumps(result,indent=2)+'\n')
    if not result['first_s']:
        raise RuntimeError(f'{stage} v7.5 dmesg contained no timestamped lines')
    if any(result['other'].values()):
        raise RuntimeError(f'{stage} unexpected class 1, 2 or 3 kernel messages')
    return result


def keep_usb(run, stage):
    data = run.save(stage+'-usb-sysfs',one(helpers.USB))
    if sorted(data.splitlines()) != sorted(USB_BASELINE.splitlines()):
        raise RuntimeError(f'{stage} USB inventory changed')


def health_a(run):
    old_memory_line(run)
    keep_usb(run,'A')
    read_compat(run,'A')


def health_e(run,label):
    old_counters(run,label)
    if label=='E-pre':
        read_compat(run,'E-pre')


def health_g(run):
    old_g(run)
    read_compat(run,'G')
    keep_usb(run,'G')
    episodes={}
    for name in ('A','E-pre','G'):
        path=run.out/(name+'-v75.json')
        if path.is_file():
            for event in json.loads(path.read_text())['d_sigkill']:
                episodes[(event['process'],event['uptime_s'],event['pid'])]=event
    repeated={name for name,_,_ in episodes
              if sum(process==name for process,_,_ in episodes)>1}
    p1_failed=any((run.out/(stage+'-P1.txt')).read_text().startswith('FAIL') for stage in ('A','E'))
    after_fail=(run.out/'G-failed.txt').read_text()
    before_fail=(run.out/'A-failed.txt').read_text()
    new_failed={unit for unit in re.findall(r'([\w.@-]+)\.service',after_fail)
                if unit+'.service' not in before_fail}
    if (p1_failed and 'bt-service' in repeated) or repeated & new_failed:
        raise RuntimeError('Repeated D-state SIGKILL associated with a failed service or P1')
    raw=run.save('G-platform-health',one("""
lsmod | grep -E '^(utpa2k|hid_samsung|usbhid)[[:space:]]'
printf 'SOUND\n'
cat /proc/asound/cards
printf 'HOME\n'
ps -ww -eo pid,etimes,args | grep -E '[n]ative-home'
printf 'KALLSYMS\n'
wc -l < /proc/kallsyms
"""))
    modules,rest=raw.split('SOUND\n',1)
    sound,rest=rest.split('HOME\n',1)
    home,_=rest.split('KALLSYMS\n',1)
    if not re.search(r'(?m)^utpa2k\s',modules):
        raise RuntimeError('G utpa2k missing')
    if not re.search(r'(?m)^\s*\d+\s+\[',sound):
        raise RuntimeError('G no ALSA sound cards')
    if not re.search(r'(?m)^\s*\d+\s+\d+\s+\S*native-home(?:[ /]|$)',home):
        raise RuntimeError('G native-home missing')


def main():
    global TRACE, USB_BASELINE
    assert not os.environ.get('R2_RECOVER_HOST_SERVER')
    serial = sys.argv[sys.argv.index('--serial')+1]
    board = serial.split(':')[0].rsplit('.',1)[-1]
    assert board in PLANS and serial == f'192.168.108.{board}:26101'
    folder = output_path(sys.argv)
    prior = sorted(folder.glob('attempt-*'))
    number = len(prior)+1
    out = folder/f'attempt-{number:02d}'
    root = helpers.BASE/f'b{board}'/PLANS[board][0]
    baseline = root/'step0'
    if (baseline/'reconnected').is_dir():
        baseline /= 'reconnected'
    if board == '25':
        baseline = helpers.BASE/'b25/USB-BASELINE-v7.7'
    USB_BASELINE = (baseline/'usb.txt').read_text()
    TRACE = Path('.0021i')/f'measure-{board}-attempt-{number:02d}-sdb.jsonl'
    if TRACE.exists():
        raise RuntimeError('Trace already exists')
    trace(serial,TRACE)
    kit.c1.memory_line = health_a
    kit.c1.memory_counters = health_e
    kit.g = health_g
    try:
        kit.main()
    finally:
        if TRACE.exists() and out.is_dir():
            shutil.copy2(TRACE,out/'v75-sdb-commands.jsonl')


if __name__ == '__main__':
    main()
