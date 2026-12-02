"""Save per-boot systemd diagnostics and classify timing against the first completed A cold boot."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import time

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('root', type=Path)
for name in ('serial', 'qb', 'boot'):
    parser.add_argument(name)
args = parser.parse_args()
folder = args.root / args.qb / args.boot
if not (folder / 'identity.log').is_file():
    raise SystemExit('Missing verified board identity')

query = """cat /proc/sys/kernel/random/boot_id
cat /proc/uptime
systemctl show -p FinishTimestampMonotonic -p SystemState
echo FAILED_BEGIN
LC_ALL=C SYSTEMD_COLORS=0 systemctl --failed --all --full --no-legend --no-pager
echo FAILED_RC=$?
echo BLAME_BEGIN
if command -v systemd-analyze >/dev/null 2>&1; then
    blame=$(LC_ALL=C SYSTEMD_COLORS=0 systemd-analyze blame 2>&1)
    rc=$?
    printf '%s\\n' "$blame" | head -20
    echo BLAME_RC=$rc
else
    echo SYSTEMD_ANALYZE_UNAVAILABLE
fi
cat /proc/sys/kernel/random/boot_id"""
def save_activation_table(blob, name):
    records = blob.decode().replace('\r\n', '\n').splitlines()
    if not records or records[0] != args.boot or records[-2:] != ['PROPERTIES_RC=0', args.boot]:
        raise ValueError('Incomplete activation property read')
    ranked = []
    for block in '\n'.join(records[1:-2]).split('\n\n'):
        unit = dict(line.split('=', 1) for line in block.splitlines() if '=' in line)
        start = int(unit.get('InactiveExitTimestampMonotonic', 0))
        end = int(unit.get('ActiveEnterTimestampMonotonic', 0))
        if end > start > 0:
            ranked.append((end - start, unit['Id']))
    ranked.sort(key=lambda item: (-item[0], item[1]))
    (folder / name).write_text('activation_usec\tunit\n' +
                               ''.join(f'{duration}\t{unit}\n' for duration, unit in ranked[:20]))
    return len(ranked)


raw = subprocess.check_output(['sdb', '-s', args.serial, 'shell', query], timeout=45)
stamp = time.time_ns()
(folder / f'systemd-units-{stamp}.log').write_bytes(raw)
lines = raw.decode().splitlines()
if lines[0] != args.boot or lines[-1] != args.boot or 'FAILED_RC=0' not in lines:
    raise SystemExit('Boot continuity or failed-unit query incomplete')
if not any(re.fullmatch(r'FinishTimestampMonotonic=[1-9]\d*', line) for line in lines):
    raise SystemExit('Starting; recollect after systemd completion')
failed = []
for line in lines[lines.index('FAILED_BEGIN') + 1:lines.index('FAILED_RC=0')]:
    if not line.strip():
        continue
    fields = line.lstrip(' ●*').split()
    if len(fields) < 4 or fields[2] != 'failed':
        raise SystemExit('Unrecognized failed-unit output: ' + line)
    failed.append(fields[0])
failed.sort()
baseline = json.loads((args.root / 'operator/A-cold1-failed-units.json').read_text())
added = sorted(set(failed) - set(baseline))
missing = sorted(set(baseline) - set(failed))
verdict = 'MATCH_A' if failed == baseline else 'FUNCTIONAL_DIFFERENCE'
result = dict(boot=args.boot, qb=args.qb, failed=failed, added=added, missing=missing,
              comparability=verdict, blame_available='BLAME_RC=0' in lines,
              source=f'systemd-units-{stamp}.log')
(folder / f'boot-cohort-{stamp}.json').write_text(json.dumps(result, indent=2)+'\n')
if 'SYSTEMD_ANALYZE_UNAVAILABLE' in lines:
    cmd = ('cat /proc/sys/kernel/random/boot_id; LC_ALL=C SYSTEMD_COLORS=0 systemctl --no-pager show '
           '"*" -p Id -p InactiveExitTimestampMonotonic -p ActiveEnterTimestampMonotonic; '
           'echo PROPERTIES_RC=$?; cat /proc/sys/kernel/random/boot_id')
    props = subprocess.run(['sdb', '-s', args.serial, 'shell', cmd], capture_output=True, timeout=60)
    (folder / f'activation-times-{stamp}.log').write_bytes(props.stdout)
    save_activation_table(props.stdout, f'activation-top20-{stamp}.tsv')
zram = subprocess.run([sys.executable, '-B', str(Path(__file__).with_name('zram.py')),
                       str(args.root), args.serial, args.qb, args.boot], capture_output=True, text=True)
if zram.returncode:
    print('Swap qualification unavailable: ' + zram.stderr.strip(), file=sys.stderr)
print(verdict, json.dumps(result))
