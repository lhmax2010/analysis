from datetime import datetime
import difflib
import gzip
import json
from pathlib import Path
import sys
import time

sys.path.append('.0021e')
# Import the previous settle helpers without shadowing this entry point.
from importlib.util import module_from_spec, spec_from_file_location
spec = spec_from_file_location('settle_helpers', '.0021e/settle.py')
helpers = module_from_spec(spec)
spec.loader.exec_module(helpers)

from kernel_health import classify

BASE = helpers.BASE
WORK = Path('.0021f')
helpers.capture.WORK = WORK


def save(path, item):
    path.write_text(json.dumps(item, ensure_ascii=False, indent=2)+'\n')


def sdb_context(rows, btime, event_uptime):
    target = btime + float(event_uptime)
    commands = [(datetime.fromisoformat(row['workstation_time']).timestamp(), row) for row in rows]
    nearby = [row for stamp, row in commands if abs(stamp-target) <= 12]
    reconnect = [row for stamp, row in commands if abs(stamp-target) <= 5 and
                 ('sdb connect ' in row['command'] or row['output'].startswith('boot-probe-'))]
    return {'meaning': 'host command start timestamps vs board btime+uptime; proximity alone does not prove cause',
            'reconnect_within_5s': bool(reconnect), 'nearby_commands': nearby}


def capture_health(r, suffix):
    name = suffix + '-dmesg'
    raw = helpers.get(r, name, 'dmesg', 35)
    source = r.out/(name+'.txt')
    (r.out/(name+'.txt.gz')).write_bytes(gzip.compress(source.read_bytes(), mtime=0))
    source.unlink()
    result = classify(helpers.ANSI.sub('', raw))
    save(r.out/(suffix+'-kernel-health.json'), result)
    check_health(result)
    return result


def check_health(result):
    if result['first_s'] is None:
        raise RuntimeError('dmesg has no timestamped lines')
    if result['other']['1'] or result['other']['2']:
        raise RuntimeError('Unexpected class 1 or class 2 kernel message')


def main(board):
    image = helpers.PLANS[board][0]
    root = BASE/f'b{board}'/image
    baseline = root/'step0'
    if board == '13':
        baseline /= 'reconnected'
    prior = root/'settle'
    label = f'settle-{board}'
    boot = json.loads((prior/'result.json').read_text())['attempts'][0]['boot']
    latest = {name:(prior/'pre'/f'before-{name}.txt').read_text() for name in helpers.VIEWS}
    usb = (baseline/'usb.txt').read_text()
    starts = []
    stable = 0
    verdict = None
    try:
        for n in range(1, 5):
            if n == 1:
                r = helpers.Recorder(board, label+'-01-resume', boot)
                if r.local('connect', ['sdb','connect',r.serial])[0] != 0 or r.peers('peer') != '0':
                    raise RuntimeError('Cannot verify existing settle boot and UID 0')
                r.identify()
                prior_boot = prior/'boot-01'
                early = classify(helpers.ANSI.sub('', gzip.decompress((prior_boot/'early-dmesg.txt.gz').read_bytes()).decode()))
                save(r.out/'early-kernel-health.json', early)
                check_health(early)
                early_commands = (prior_boot/'commands.jsonl').read_text().splitlines()
            else:
                r = helpers.Recorder(board, label+f'-{n:02d}', boot)
                if r.peers('before-peer') != '0':
                    raise RuntimeError('Before-reboot peer or UID gate')
                r.one('warm-reboot','/usr/sbin/reboot',5)
                r.boot = None
                helpers.after_reboot(r,boot)
                boot = r.boot
                early = capture_health(r,'early')
                early_commands = []
            print(f'.{board} settle {n}: {boot}', flush=True)
            row = {'attempt':n, 'boot':boot, 'resume':n==1}
            starts.append(row)
            helpers.usb_check(r,usb)
            seconds = float(r.last_uptime)
            time.sleep(max(0,180-seconds))
            current = helpers.versions(r,'end')
            rows = helpers.installers(r,seconds)
            if sorted(helpers.get(r,'usb-end',helpers.USB).splitlines()) != sorted(usb.splitlines()):
                raise RuntimeError('USB inventory changed during settle')
            end = capture_health(r,'end')
            clock = (r.out/'installer-clock.txt').read_text().splitlines()
            btime = int(clock[1].split()[1])
            command_rows = [json.loads(line) for line in early_commands+(r.out/'commands.jsonl').read_text().splitlines()]
            combined = {}
            for kind in ('hid','sdb'):
                events = {event['uptime_s']:event for snapshot in (early,end) for event in snapshot[kind]}
                combined[kind] = list(events.values())
            for event in combined['sdb']:
                event['sdb_context'] = sdb_context(command_rows,btime,event['uptime_s'])
            save(r.out/'v74-events.json', combined)
            before, after = helpers.version_lines(latest), helpers.version_lines(current)
            diff = list(difflib.unified_diff(before,after,fromfile='previous',tofile='current',lineterm=''))
            (r.out/'version-diff.txt').write_text(''.join(line+'\n' for line in diff))
            stable = 0 if diff else stable+1
            cssp = [line for line in after if '|com.samsung.tv.CSSP|' in line]
            row.update(version_change=bool(diff), installer_events=len(rows), cssp=cssp,
                       uptime_s=r.last_uptime, hid=len(combined['hid']), sdb=len(combined['sdb']),
                       visible_s=[[early['first_s'],early['last_s']],[end['first_s'],end['last_s']]])
            print(json.dumps(row),flush=True)
            latest = current
            if stable >= 2:
                break
        if len(cssp) != 1:
            raise RuntimeError('Final CSSP version missing or ambiguous')
        verdict = 'stable' if stable >= 2 else 'four boots, app versions still changing'
    except Exception as exc:
        verdict = f'STOP: {exc}'
        raise
    finally:
        save(WORK/f'{label}.json',{'result':verdict,'stable_boots':stable,'attempts':starts})


if __name__ == '__main__':
    main(sys.argv[1])
