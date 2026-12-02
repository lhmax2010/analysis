"""Capture the PM memory evidence using only TV-side reads at the three PM deadlines."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import time

parser = argparse.ArgumentParser(description=__doc__)
for name in ('root', 'serial', 'qb', 'boot'):
    parser.add_argument(name)
args = parser.parse_args()
folder = Path(args.root) / args.qb / args.boot
if not (folder / 'identity.log').is_file():
    raise SystemExit('Missing verified identity')
baseline = None
results = []
for target in (360, 420, 480):
    # One shell enumerates comm, avoiding per-PID child processes. Preserve every row.
    cmd = f'''read -r up rest < /proc/uptime
gap=$(({target}-${{up%.*}}))
test "$gap" -le 0 || sleep "$gap"
cat /proc/sys/kernel/random/boot_id
cat /proc/uptime
pid=$(aul_window get_focused_pid | awk '/result:/ {{print $NF}}')
case "$pid" in ''|*[!0-9]*) echo FOCUS_INVALID;; *) printf 'FOCUS %s ' "$pid"; cat "/proc/$pid/comm";; esac
cat /proc/meminfo
echo SWAPS_BEGIN
cat /proc/swaps
echo SWAPS_END
for d in /sys/block/zram*; do
    test -d "$d" || continue
    printf 'ZRAM %s ' "$d"; cat "$d/disksize" "$d/comp_algorithm" "$d/mm_stat"
done
echo MODULES_BEGIN
cat /proc/modules
echo MODULES_END
echo COMM_BEGIN
for f in /proc/[0-9]*/comm; do
    if IFS= read -r c 2>/dev/null < "$f"; then printf '%s\\t%s\\n' "$f" "$c"
    elif test -d "${{f%/comm}}"; then echo "UNREADABLE $f"; fi
done
echo COMM_END
echo CGROUP_BEGIN
for f in /proc/[0-9]*/cgroup; do
    d=${{f%/cgroup}}
    while IFS= read -r group; do printf '%s\\t%s\\n' "${{d##*/}}" "$group"; done 2>/dev/null < "$f"
done
echo CGROUP_END
cat /proc/uptime
cat /proc/sys/kernel/random/boot_id'''
    q = subprocess.run(['sdb', '-s', args.serial, 'shell', cmd], capture_output=True, timeout=target+30)
    label = f'memory-roster-{target}-{time.time_ns()}'
    (folder / (label + '.log')).write_bytes(q.stdout + q.stderr)
    lines = q.stdout.decode(errors='replace').splitlines()
    if q.returncode or lines[:1] != [args.boot] or lines[-1:] != [args.boot]:
        raise SystemExit('Boot continuity missing')
    if target == 360:
        capture = subprocess.run([sys.executable, '-B', str(Path(__file__).with_name('idle-display.py')), str(folder)],
                                 capture_output=True, timeout=45)
        (folder/'idle-display-status.log').write_bytes(str(capture.returncode).encode() + b'\n' + capture.stdout + capture.stderr)
    data = lines[lines.index('COMM_BEGIN')+1:lines.index('COMM_END')]
    processes = sorted(row.split('\t', 1) for row in data if '\t' in row)
    focus = [line.split(maxsplit=2) for line in lines if line.startswith('FOCUS ')]
    focused = len(focus)==1 and len(focus[0])==3 and focus[0][2]=='TA_native-home' and (
        [f'/proc/{focus[0][1]}/comm', 'TA_native-home'] in processes)
    home = any(name == 'TA_native-home' for _, name in processes)
    if baseline is None:
        baseline = processes
    # An exact visible process roster is sufficient evidence of stability when
    # visibility is complete. Changes need application-level review of the raw rows.
    results.append(dict(target=target, uptime=lines[1], end_uptime=lines[-2],
                        in_window=all(abs(float(up.split()[0])-target)<=5 for up in [lines[1],lines[-2]]),
                        home_observed=home, home_focused=focused, identical_visible_roster=processes==baseline,
                        unreadable=[line for line in data if line.startswith('UNREADABLE ')],
                        source=label+'.log'))
(folder / f'memory-roster-review-{time.time_ns()}.json').write_text(json.dumps(results, indent=2)+'\n')
print('Review app visibility, application rows and the operator no-input receipt before accepting memory.')
