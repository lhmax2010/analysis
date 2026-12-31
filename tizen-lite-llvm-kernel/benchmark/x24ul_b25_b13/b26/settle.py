"""Run linked, read-only application version checks on .26 settle boots."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import sys
import time

YOUTUBE_TOOLS = Path(__file__).resolve().parents[2] / 'youtube_tools'
sys.path.insert(0, str(YOUTUBE_TOOLS))
from board import Board, USB, save_json

SERIAL = '192.168.108.26:26101'
PACKAGE_SQL = ('select package,package_version,package_update,installed_time '
               'from package_info order by package')
INSTALLER_LOG = '/var/log/appfw/app-installers/installation-history.log'
CSSP = 'com.samsung.tv.CSSP'


def app_versions(board, output, label):
    versions = {}
    for profile, directory in [('system', ''), ('user', 'user/5001/')]:
        raw = board.shell(f"sqlite3 -readonly /opt/dbspace/{directory}.pkgmgr_parser.db '{PACKAGE_SQL}'", 35)
        (output / f'{label}-{profile}.txt').write_text(raw)
        versions[profile] = {}
        for line in raw.splitlines():
            package, version, _, _ = line.split('|')
            if package in versions[profile]:
                raise RuntimeError(f'Duplicate package in {profile}: {package}')
            versions[profile][package] = version
    if not versions['system'] or not any(CSSP in rows for rows in versions.values()):
        raise RuntimeError('System package list or CSSP version is unavailable')
    rpm = board.shell("/usr/bin/rpm -qa --qf '%{NAME}|%{EPOCH}|%{VERSION}|%{RELEASE}|%{ARCH}|%{INSTALLTIME}\\n'", 65)
    if not rpm.strip():
        raise RuntimeError('RPM inventory is unavailable')
    (output / f'{label}-rpm.txt').write_text('\n'.join(sorted(rpm.splitlines())) + '\n')
    return versions


def installer_events(board, btime):
    raw = board.shell(f'cat {INSTALLER_LOG}', 30)
    events = []
    for line in raw.splitlines():
        columns = line.split('|')
        if len(columns) < 6 or not re.fullmatch(r'\d{8}\.\d{6}\.\d{3}UTC', columns[0]):
            continue
        timestamp = datetime.strptime(columns[0], '%Y%m%d.%H%M%S.%fUTC').replace(tzinfo=timezone.utc)
        uptime = round(timestamp.timestamp() - btime, 3)
        if uptime >= 0:
            events.append(dict(uptime_s=uptime, timestamp=columns[0], pid=columns[1],
                               package=columns[2], version=columns[3],
                               action=columns[4], status=columns[5]))
    return events


def new_boot(board, previous, output):
    try:
        command = f'''set -e
test "$(cat /proc/sys/kernel/random/boot_id)" = {previous['boot_id']}
exec /usr/sbin/reboot'''
        reply = subprocess.run(board.sdb + ['shell', command], capture_output=True, text=True, timeout=8)
        (output / 'reboot.txt').write_text(reply.stdout + reply.stderr + f'exit={reply.returncode}\n')
    except subprocess.TimeoutExpired:
        (output / 'reboot.txt').write_text('Reboot transport timed out; checking boot ID.\n')
    except OSError as error:
        (output / 'reboot.txt').write_text(str(error) + '\n')
    end = time.monotonic() + 150
    while time.monotonic() < end:
        try:
            board.connect()
            after = board.status()
        except (RuntimeError, subprocess.SubprocessError):
            time.sleep(2)
            continue
        if after['boot_id'] != previous['boot_id']:
            break
        time.sleep(2)
    else:
        raise RuntimeError('No new boot was observed on .26')
    if any(after[key] != previous[key] for key in ('build_id', 'version')):
        raise RuntimeError('Image identity changed during settle')
    if after['uid']:
        (output / 'root-on.txt').write_text(board.root())
    board.check_boot(after['boot_id'])
    (output / 'peer.txt').write_text(board.peer())
    save_json(output / 'identity-early.json', after)
    return after


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--step0', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    preflight = json.loads((args.step0 / 'passed.json').read_text())
    usb = (args.step0 / 'usb.txt').read_text()
    board = Board(SERIAL)
    current = board.check_boot(preflight['boot_id'])
    if any(current[key] != preflight[key] for key in ('build_id', 'version')):
        raise RuntimeError('Image identity differs from Step 0')
    board.peer()
    args.output.mkdir(parents=True)
    previous_versions = app_versions(board, args.output, 'before-settle')
    records = []
    streak = 0
    for number in range(1, 5):
        attempt = args.output / f'boot-{number:02d}'
        attempt.mkdir()
        current = new_boot(board, current, attempt)
        boot = current['boot_id']
        print(f'Settle {number}: {boot} at uptime {current["uptime_s"]:.2f} s', flush=True)
        board.kernel(attempt, 'early', whole=True)
        current_usb = board.shell(USB)
        if sorted(current_usb.splitlines()) != sorted(usb.splitlines()):
            raise RuntimeError('USB inventory differs from Step 0')
        btime = int(board.shell("awk '$1 == \"btime\" {print $2}' /proc/stat").strip())
        (attempt / 'btime.txt').write_text(f'{btime}\n')
        warmup = 720
        while (left := warmup - board.check_boot(boot)['uptime_s']) > 0:
            time.sleep(min(left, 30))
            board.kernel(attempt, 'during')
        versions = app_versions(board, attempt, 'G')
        events = installer_events(board, btime)
        save_json(attempt / 'installer-this-boot.json', events)
        changes = [dict(profile=profile, package=package, before=previous.get(package), after=rows.get(package))
                   for profile, rows in versions.items()
                   for previous in [previous_versions[profile]]
                   for package in sorted({*previous, *rows}) if previous.get(package) != rows.get(package)]
        updates = [event for event in events if event['status'] == 'SUCCESS'
                   and event['action'].lower() in {'update', 'install', 'uninstall'}]
        pending = {}
        for event in events:
            request = (event['pid'], event['package'])
            if event['status'] == 'START':
                pending[request] = event
            elif event['status'] in {'SUCCESS', 'FAIL'}:
                pending.pop(request, None)
        stable = not changes and not updates and not pending
        streak = streak + 1 if stable else 0
        final = board.check_boot(boot)
        board.kernel(attempt, 'end', whole=True)
        (attempt / 'peer-end.txt').write_text(board.peer())
        records.append(dict(number=number, boot_id=boot, uptime_s=final['uptime_s'],
                            stable=stable, consecutive_stable=streak, package_changes=changes,
                            successful_installer_events=updates, pending_installer_events=list(pending.values()),
                            cssp={profile: rows.get(CSSP) for profile, rows in versions.items()}))
        save_json(args.output / 'settle.json', dict(result='stable' if streak == 2 else 'pending', boots=records))
        print(f'Settle {number}: {len(changes)} version changes, {len(updates)} successes, '
              f'{len(pending)} pending, stable streak {streak}', flush=True)
        if streak == 2:
            return
        previous_versions = versions
    save_json(args.output / 'settle.json', dict(result='unstable', boots=records))
    raise RuntimeError('Two consecutive stable settle boots were not observed within four boots')


if __name__ == '__main__':
    main()
