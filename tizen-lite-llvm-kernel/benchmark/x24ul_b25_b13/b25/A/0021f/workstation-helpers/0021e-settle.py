from datetime import datetime, timezone
import difflib
import gzip
import json
from pathlib import Path
import re
import sys
import time

sys.path.insert(0, '.0021b')
import capture
from capture import ANSI, PLANS, Recorder
from step0 import BASE, CLASSES, USB

capture.WORK = Path('.0021e')
INSTALL = '/opt/var/log/appfw/app-installers/installation-history.log'
CLOCK = "date +%s; grep '^btime ' /proc/stat; cat /proc/uptime"
VIEWS = {'system': '', 'user': 'user/5001/'}


def get(r, name, command, timeout=30):
    rc, out, boot, uptime = r.one(name, command, timeout)
    if rc != 0:
        raise RuntimeError(f'{name} failed with status {rc}')
    return out


def versions(r, label):
    data = {}
    for name, subdir in VIEWS.items():
        data[name] = get(r, f'{label}-{name}', 'sqlite3 -readonly /opt/dbspace/' + subdir +
                         ".pkgmgr_parser.db 'select package,package_version,package_update,installed_time from package_info order by package'")
        if (name == 'system' and not data[name].strip()) or any(len(line.split('|')) != 4 for line in data[name].splitlines()):
            raise RuntimeError(f'{label}-{name} incomplete')
    return data


def version_lines(views):
    return [name+'|'+line.split('|',2)[0]+'|'+line.split('|',2)[1] for name, data in views.items() for line in data.splitlines()]


def usb_check(r, baseline):
    out = get(r, 'usb', USB)
    if sorted(out.splitlines()) != sorted(baseline.splitlines()):
        raise RuntimeError('USB inventory changed since Step 0')


def sample_kernel(r):
    raw = get(r,'early-dmesg','dmesg',35)
    with (r.out/'early-dmesg.txt').open('rb') as src, (r.out/'early-dmesg.txt.gz').open('wb') as dst:
        with gzip.GzipFile(fileobj=dst,mode='wb',mtime=0) as compressed:
            compressed.write(src.read())
    (r.out/'early-dmesg.txt').unlink()
    lines = ANSI.sub('',raw).splitlines()
    kernel = {}
    for category, pattern in CLASSES.items():
        kernel[category] = [line for line in lines if re.search(pattern,line)]
        (r.out/f'early-kernel-class{category}.txt').write_text(''.join(line+'\n' for line in kernel[category]))
    if kernel['1'] or kernel['2']:
        raise RuntimeError('Early current-boot dmesg has class 1 or class 2 messages')
    return {number:len(matches) for number,matches in kernel.items()}


def after_reboot(r, old):
    deadline = time.monotonic()+120
    while time.monotonic() < deadline:
        if r.local('reconnect-%03d' % round(120-deadline+time.monotonic()), ['sdb','connect',r.serial], 4)[0] == 0:
            rc, data, boot, up = r.one('boot-probe-%03d' % round(120-deadline+time.monotonic()), 'id -u', 5)
            if rc == 0 and boot and boot != old:
                r.boot = boot
                break
        time.sleep(2)
    else:
        raise RuntimeError('No new boot within 120 s')
    if r.local('root-on',r.sdb+['root','on'],15)[0] != 0:
        raise RuntimeError('Standard SDB root on failed')
    for n in range(15):
        rc, data, _, _ = r.one(f'uid-{n:02d}','id -u',5)
        if rc == 0 and data.strip() == '0':
            break
        time.sleep(.6)
    else:
        raise RuntimeError('Could not confirm UID 0 after standard SDB root on')
    if r.peers('peer') != '0':
        raise RuntimeError('Sole peer or UID 0 not verified')
    r.identify()


def installers(r, elapsed):
    clock = get(r, 'installer-clock', CLOCK).splitlines()
    epoch, btime, uptime = int(clock[0]), int(clock[1].split()[1]), float(clock[2].split()[0])
    if abs(epoch-btime-uptime) > 2:
        raise RuntimeError('Installer epoch could not be linked to uptime')
    log = get(r, 'installer-tail', f'tail -n 250 {INSTALL}')
    rows = []
    for raw in log.splitlines():
        words = raw.split('|')
        if len(words)!=6 or not words[0].endswith('UTC'):
            continue
        stamp = datetime.strptime(words[0],'%Y%m%d.%H%M%S.%fUTC').replace(tzinfo=timezone.utc).timestamp()
        offset = stamp-btime
        if 0 <= offset <= uptime+1:
            rows.append(f'{offset:.3f}|'+raw)
    (r.out/'installer-this-boot.txt').write_text('uptime_est_s|utc|pid|package|version|operation|result\n'+'\n'.join(rows)+'\n')
    return rows


def main(board):
    image = PLANS[board][0]
    folder = f'settle-{board}'
    baseline = BASE/f'b{board}'/image/'step0'
    if (baseline/'reconnected'/'result.json').is_file():
        baseline = baseline/'reconnected'
    prev = Recorder(board,folder+'-pre')
    starts = []
    stable = 0
    verdict = None
    try:
        previous = json.loads((baseline/'result.json').read_text())
        if previous['gates']:
            raise RuntimeError('Step 0 gates did not pass')
        if prev.peers('peer') != '0' or prev.boot != previous['boot_id']:
            raise RuntimeError('Board changed after Step 0')
        prev.identify()
        usb_check(prev,(baseline/'usb.txt').read_text())
        latest = versions(prev,'before')
        for n in range(1,5):
            print(f'.{board} settle {n}',flush=True)
            r = Recorder(board,folder+f'-{n:02d}',prev.boot)
            if r.peers('before-peer') != '0':
                raise RuntimeError('Before-reboot peer or UID gate')
            old = r.boot
            r.one('warm-reboot','/usr/sbin/reboot',5)
            r.boot = None
            starts.append({'attempt':n,'before_boot':old})
            after_reboot(r,old)
            starts[-1]['boot'] = r.boot
            starts[-1]['early_kernel'] = sample_kernel(r)
            usb_check(r,(baseline/'usb.txt').read_text())
            secs = float(r.last_uptime)
            time.sleep(max(0,180-secs))
            current = versions(r,'end')
            rows = installers(r,secs)
            usb_again = get(r,'usb-end',USB)
            if sorted(usb_again.splitlines()) != sorted((baseline/'usb.txt').read_text().splitlines()):
                raise RuntimeError('USB inventory changed during settle')
            before, after = version_lines(latest), version_lines(current)
            diff = list(difflib.unified_diff(before,after,fromfile='previous',tofile='current',lineterm=''))
            (r.out/'version-diff.txt').write_text(''.join(row+'\n' for row in diff))
            stable = 0 if diff else stable+1
            cssp = [line for line in after if '|com.samsung.tv.CSSP|' in line]
            starts[-1].update(version_change=bool(diff), installer_events=len(rows), cssp=cssp, uptime_s=r.last_uptime)
            print(json.dumps(starts[-1]),flush=True)
            latest, prev = current, r
            if stable >= 2:
                break
        if len(cssp) != 1:
            raise RuntimeError('Final CSSP version missing or ambiguous')
        verdict = 'stable' if stable >= 2 else 'four boots, app versions still changing'
    except Exception as error:
        verdict = f'STOP: {error}'
        raise
    finally:
        Path(f'.0021e/{folder}.json').write_text(json.dumps({'result':verdict,'stable_boots':stable,'attempts':starts},indent=2)+'\n')


if __name__ == '__main__':
    main(sys.argv[1])
