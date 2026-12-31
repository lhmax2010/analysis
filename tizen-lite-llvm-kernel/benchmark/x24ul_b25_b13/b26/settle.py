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
CSSP_EXTENDED_VERSION = '127.26.12301'


def settle_limit(records):
    cssp_changed = any(change['package'] == CSSP and change['after'] == CSSP_EXTENDED_VERSION
                       for boot in records for change in boot['package_changes'])
    cssp_changed = cssp_changed or any(event['package'] == CSSP and event['version'] == CSSP_EXTENDED_VERSION
                                       for boot in records for event in boot.get('installer_version_changes', []))
    return 8 if cssp_changed else 4


def app_versions(board, output, label):
    for profile, directory in [('system', ''), ('user', 'user/5001/')]:
        raw = board.shell(f"sqlite3 -readonly /opt/dbspace/{directory}.pkgmgr_parser.db '{PACKAGE_SQL}'", 35)
        (output / f'{label}-{profile}.txt').write_text(raw)
    rpm = board.shell("/usr/bin/rpm -qa --qf '%{NAME}|%{EPOCH}|%{VERSION}|%{RELEASE}|%{ARCH}|%{INSTALLTIME}\\n'", 65)
    if not rpm.strip():
        raise RuntimeError('RPM inventory is unavailable')
    (output / f'{label}-rpm.txt').write_text('\n'.join(sorted(rpm.splitlines())) + '\n')
    return read_versions(output, label)


def read_versions(output, label):
    versions = {}
    for profile in ('system', 'user'):
        versions[profile] = {}
        path = output / f'{label}-{profile}.txt'
        for line in path.read_text().splitlines():
            package, version, _, _ = line.split('|')
            if package in versions[profile]:
                raise RuntimeError(f'Duplicate package in {profile}: {package}')
            versions[profile][package] = version
    if not versions['system'] or not any(CSSP in rows for rows in versions.values()):
        raise RuntimeError('System package list or CSSP version is unavailable')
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


def installer_summary(events):
    pending, successful, changes = {}, [], []
    for event in events:
        request = (event['pid'], event['package'])
        if event['status'] == 'START':
            pending[request] = event
        elif event['status'] in {'SUCCESS', 'FAIL'}:
            start = pending.pop(request, None)
            action = event['action'].lower()
            if event['status'] == 'SUCCESS' and action in {'update', 'install', 'uninstall'}:
                successful.append(event)
                if action != 'update' or start is None or start['version'] != event['version']:
                    changes.append(event)
    return successful, changes, list(pending.values())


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
    parser.add_argument('--resume', action='store_true')
    args = parser.parse_args()
    preflight = json.loads((args.step0 / 'passed.json').read_text())
    usb = (args.step0 / 'usb.txt').read_text()
    board = Board(SERIAL)
    summary = args.output / 'settle.json'
    active = None
    records = []
    streak = 0
    if args.resume:
        if summary.is_file():
            records = json.loads(summary.read_text())['boots']
        if records:
            latest = records[-1]
            streak = latest['consecutive_stable']
            if streak == 2:
                return
            prior = read_versions(args.output / f'boot-{latest["number"]:02d}', 'G')
        else:
            prior = read_versions(args.output, 'before-settle')
        next_boot = args.output / f'boot-{len(records)+1:02d}'
        if next_boot.is_dir():
            active = json.loads((next_boot / 'identity-early.json').read_text())
        check_id = active['boot_id'] if active else records[-1]['boot_id'] if records else preflight['boot_id']
        current = board.check_boot(check_id)
    else:
        current = board.check_boot(preflight['boot_id'])
    if any(current[key] != preflight[key] for key in ('build_id', 'version')):
        raise RuntimeError('Image identity differs from Step 0')
    board.peer()
    if args.resume:
        previous_versions = prior
    else:
        args.output.mkdir(parents=True)
        previous_versions = app_versions(board, args.output, 'before-settle')
    for number in range(len(records) + 1, 9):
        if number > settle_limit(records):
            break
        attempt = args.output / f'boot-{number:02d}'
        if active:
            active = None
            print(f'Resuming settle {number} on the existing boot', flush=True)
        else:
            attempt.mkdir()
            current = new_boot(board, current, attempt)
            board.kernel(attempt, 'early', whole=True)
        boot = current['boot_id']
        print(f'Settle {number}: {boot} at uptime {current["uptime_s"]:.2f} s', flush=True)
        board.kernel(attempt, 'resume-check')
        current_usb = board.shell(USB)
        if sorted(current_usb.splitlines()) != sorted(usb.splitlines()):
            raise RuntimeError('USB inventory differs from Step 0')
        btime = int(board.shell("awk '$1 == \"btime\" {print $2}' /proc/stat").strip())
        (attempt / 'btime.txt').write_text(f'{btime}\n')
        while (uptime := board.check_boot(boot)['uptime_s']) < 720:
            if uptime >= 360:
                progress = installer_events(board, btime)
                _, version_changes, pending = installer_summary(progress)
                if version_changes and not pending and uptime - progress[-1]['uptime_s'] >= 120:
                    break
            time.sleep(min(720 - uptime, 30))
            board.kernel(attempt, 'during')
        versions = app_versions(board, attempt, 'G')
        events = installer_events(board, btime)
        save_json(attempt / 'installer-this-boot.json', events)
        changes = [dict(profile=profile, package=package, before=previous.get(package), after=rows.get(package))
                   for profile, rows in versions.items()
                   for previous in [previous_versions[profile]]
                   for package in sorted({*previous, *rows}) if previous.get(package) != rows.get(package)]
        updates, installer_changes, pending = installer_summary(events)
        stable = not changes and not installer_changes and not pending
        streak = streak + 1 if stable else 0
        final = board.check_boot(boot)
        board.kernel(attempt, 'end', whole=True)
        (attempt / 'peer-end.txt').write_text(board.peer())
        records.append(dict(number=number, boot_id=boot, uptime_s=final['uptime_s'],
                            stable=stable, consecutive_stable=streak, package_changes=changes,
                            successful_installer_events=updates, installer_version_changes=installer_changes,
                            pending_installer_events=pending,
                            cssp={profile: rows.get(CSSP) for profile, rows in versions.items()}))
        update = summary.with_suffix('.tmp')
        save_json(update, dict(result='stable' if streak == 2 else 'pending',
                               limit=settle_limit(records), boots=records))
        update.replace(summary)
        print(f'Settle {number}: {len(changes)} package-list changes, {len(installer_changes)} installer version changes, '
              f'{len(pending)} pending, stable streak {streak}', flush=True)
        if streak == 2:
            return
        previous_versions = versions
    save_json(summary, dict(result='unstable', limit=settle_limit(records), boots=records))
    print(f'{len(records)} settle boots completed without two consecutive stable boots (v5 §5 fallback)', flush=True)


if __name__ == '__main__':
    main()
