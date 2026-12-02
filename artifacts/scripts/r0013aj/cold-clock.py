"""Witness a new cold or warm boot from the workstation and record its systemd clock."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

parser = argparse.ArgumentParser(description=__doc__)
for name in ('kit', 'root'):
    parser.add_argument(name, type=Path)
for name in ('serial', 'qb', 'run', 'previous_boot'):
    parser.add_argument(name)
parser.add_argument('--warm', action='store_true', help='Start PM memory sampling on a new soft boot')
args = parser.parse_args()
kit = [sys.executable, '-B', str(args.kit)]
visit = [str(args.root.resolve()), args.serial, args.qb, args.run]
transport = ['sdb', '-s', args.serial, 'shell']
boot_pattern = re.compile(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}')
# The operator may leave the TV at Home between physical trials.
deadline = time.monotonic() + 12 * 3600
boot = None
while time.monotonic() < deadline:
    try:
        p = subprocess.run(transport + ['cat /proc/sys/kernel/random/boot_id'], capture_output=True, timeout=4)
        new_boot = p.stdout.decode(errors='replace').strip()
        if not boot_pattern.fullmatch(new_boot):
            subprocess.run(['sdb', 'connect', args.serial], capture_output=True, timeout=5)
        elif new_boot == args.previous_boot:
            time.sleep(8)
        else:
            if boot and new_boot != boot:
                sys.exit('Boot changed again before collection completed')
            boot = new_boot
            # Wait for /etc/prd_info.ini and the build-ID note before publishing any value.
            ok = subprocess.run(kit + ['collect'] + visit + ['id'], capture_output=True)
            if ok.returncode == 0:
                print(ok.stdout.decode(), end='', flush=True)
                break
            if b'build ID mismatch' in ok.stderr:
                sys.exit(ok.stderr.decode(errors='replace'))
    except subprocess.TimeoutExpired:
        pass
    time.sleep(2)
else:
    sys.exit('No newly qualified boot within the observation window')

os.environ['BOARD_AUDIT_BOOT'] = boot
folder = args.root / args.qb / boot
hdmi = subprocess.check_output(transport + [r'cat /proc/sys/kernel/random/boot_id; dmesg | grep -Ei "ENUM_INPUT:|JackId_Status|\[KANTSU2E\].*eSrc" | tail -60'])
(folder/'hdmi-early.log').write_bytes(hdmi)

mode = 'warm' if args.warm else 'cold'
sampler = None
if args.warm:
    current = subprocess.check_output(transport + ['cat /proc/uptime'], timeout=15)
    if float(current.split()[0]) >= 360:
        sys.exit('Late start of warm sampler')
    (folder / 'warm-sampler-start.log').write_bytes(current)
    sampler = subprocess.Popen([sys.executable, '-B', str(Path(__file__).with_name('warm-roster.py')),
                                str(args.root), args.serial, args.qb, boot])
else:
    subprocess.run(kit + ['collect'] + visit + ['boot'], check=True)
    # Some dmesg builds insert SGR resets between the timestamp and the message.
    # Keep the original log as the receipt and normalize display escapes only for matching.
    if not (args.root / 'records' / args.qb / 'kernel_init_s' / f'{args.run}.json').exists():
        for log in sorted(folder.glob('dmesg-*.log'), reverse=True):
            plain = re.sub(rb'\x1b\[[0-9;]*m', b'', log.read_bytes())
            hits = re.findall(rb'^\[\s*([0-9.]+)\]\s+Run /\S+ as init process\s*$', plain, re.M)
            if len(hits) == 1:
                subprocess.run(kit + ['record'] + visit + [boot, 'kernel_init_s', hits[0].decode(), str(log)],
                               check=True)
                break
# The manager reports 0 while initial jobs are still running.
clock_query = ('cat /proc/sys/kernel/random/boot_id; cat /proc/uptime; '
               'systemctl show -p FinishTimestampMonotonic -p SystemState; '
               'cat /proc/sys/kernel/random/boot_id')
deadline = time.monotonic() + 480
while time.monotonic() < deadline:
    p = subprocess.run(transport + [clock_query], capture_output=True, timeout=15)
    lines = p.stdout.decode(errors='replace').splitlines()
    if not lines or lines[0] != boot or lines[-1] != boot:
        sys.exit('Missing boot continuity for systemd clock')
    match = re.search(rb'^FinishTimestampMonotonic=(\d+)\r?$', p.stdout, re.M)
    uptime = float(lines[1].split()[0])
    if match and 0 < int(match[1]) <= (uptime + 0.1) * 1e6:
        seconds = int(match[1]) / 1e6
        evidence = folder / f'{mode}-clock-{time.time_ns()}.log'
        with evidence.open('xb') as out:
            out.write(p.stdout)
        cohort = subprocess.run([sys.executable, '-B', str(Path(__file__).with_name('boot-units.py')),
                                 str(args.root), args.serial, args.qb, boot], check=True,
                                stdout=subprocess.PIPE, text=True)
        print(cohort.stdout, flush=True)
        comparable = cohort.stdout.startswith('MATCH_A ')
        if comparable:
            subprocess.run(kit + ['record'] + visit + [boot, f'{mode}_home_s', f'{seconds:.6f}', str(evidence)], check=True)
        else:
            # Preserve the early kernel receipts outside the comparable report.
            for metric in ('kernel_code_kib', 'reserved_kib', 'kernel_init_s'):
                path = args.root / 'records' / args.qb / metric / f'{args.run}.json'
                if path.is_file() and json.loads(path.read_text())['boot'] == boot:
                    target = folder / 'excluded-receipts' / metric / path.name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    if target.exists():
                        sys.exit('Excluded receipt already exists: ' + str(target))
                    path.rename(target)
            print('Timing held; continuing scheduled display evidence', flush=True)
        break
    time.sleep(5)
else:
    sys.exit('Missing systemd completion timestamp')

if sampler is not None and sampler.wait() != 0:
    sys.exit('Warm memory sampler incomplete')

if mode == 'cold':
    # Finish timing first, then take the per-boot 360 s screenshot.
    env = dict(os.environ, BOARD_AUDIT_BOOT=boot)
    if Path(os.environ.get('BOARD_AUDIT_ROOT', '.')).resolve() != args.root.resolve():
        sys.exit('Missing audited SDB context')
    uptime = float(subprocess.check_output(transport + ['cat /proc/uptime'], env=env).split()[0])
    time.sleep(max(0, 355 - uptime))
    account = transport[:-1] + ['root']
    try:
        subprocess.run(account + ['on'], check=True, env=env)
        uptime = float(subprocess.check_output(transport + ['cat /proc/uptime'], env=env).split()[0])
        time.sleep(max(0, 360 - uptime))
        subprocess.run([sys.executable, '-B', str(Path(__file__).with_name('idle-display.py')), str(folder)],
                       check=True, env=env)
    finally:
        subprocess.run(account + ['off'], check=True, env=env)
        if subprocess.check_output(transport + ['id -u'], env=env).strip() != b'5001':
            sys.exit('Normal SDK account unconfirmed')
    from hdmi_protocol import write_condition
    write_condition(folder)

if not comparable:
    sys.exit('Timing held for failed-unit set difference')
