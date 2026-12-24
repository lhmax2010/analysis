"""Read-only Update 7 process and CPU checks."""
from dataclasses import dataclass
import re
import subprocess
import time

from collect import sh

TRACKED = ('netflix-app', 'UnifiedPlayer.dll', 'bms-service', 'primevideo')
P1_READ = r"""
cat /proc/uptime || exit 1
getconf CLK_TCK || exit 1
if kernel_log="$(dmesg 2>/dev/null)"; then
    printf 'FAULTS|%s\n' "$(printf '%s\n' "$kernel_log" | grep -c 'kpi_fault_info.*bt-service')"
    printf 'KPI_TOTAL|%s\n' "$(printf '%s\n' "$kernel_log" | grep -c 'kpi_fault_info')"
    printf 'RT_THROTTLE|%s\n' "$(printf '%s\n' "$kernel_log" | grep -Eic 'RT throttling')"
else
    printf 'FAULTS|unavailable\nKPI_TOTAL|unavailable\nRT_THROTTLE|unavailable\n'
fi
pids="$(pidof bt-service 2>/dev/null)"
if test -n "$pids" && result="$(ps -o pid,etimes,comm -p $pids 2>/dev/null)" &&
   printf '%s\n' "$result" | grep -Eq '^[[:space:]]*[0-9]+[[:space:]]+[0-9]+[[:space:]]+bt-service$'; then
    printf 'METHOD|ps etimes\n%s\n' "$result"
else
    printf 'METHOD|/proc stat starttime\n'
    for file in /proc/[0-9]*/stat; do
        IFS= read -r entry < "$file" 2>/dev/null || continue
        case "$entry" in *' (bt-service) '*) printf 'STAT|%s\n' "$entry";; esac
    done
fi
true
"""
P1_JOURNAL = r"""
if entry="$(journalctl -b -k --no-pager -o short-monotonic 2>&1)"; then
    rows="$(printf '%s\n' "$entry" | grep -E '^\[[[:space:]]*[0-9]+\.[0-9]+\]')"
    if test -n "$rows"; then
        printf 'source=kernel journal for current boot\n'
        printf 'kernel_lines=%s\n' "$(printf '%s\n' "$rows" | wc -l)"
        printf 'kpi_fault_info_count=%s\n' "$(printf '%s\n' "$rows" | grep -c 'kpi_fault_info')"
    else
        printf 'source=kernel journal unavailable (no kernel lines)\n'
    fi
else
    printf 'source=kernel journal query failed\n'
fi
true
"""
P2_READ = r"""
printf 'BOOT|'; cat /proc/sys/kernel/random/boot_id || exit 1
printf 'UPTIME|'; cat /proc/uptime || exit 1
printf 'HZ|'; getconf CLK_TCK || exit 1
printf 'CPU|'; head -n 1 /proc/stat || exit 1
printf 'COLLECTOR|%s\n' "$$"
if test -r /proc/pressure/cpu; then sed 's/^/PRESSURE|/' /proc/pressure/cpu; else echo 'PRESSURE|absent'; fi
for proc in /proc/[0-9]*; do
    IFS= read -r entry < "$proc/stat" 2>/dev/null || continue
    printf 'STAT|%s\n' "$entry"
    comm=${entry#*\(}
    comm=${comm%\)*}
    case "$comm" in dotnet*|mono*|*UnifiedPlayer*|photo-player*)
        if tr '\000' '\n' < "$proc/cmdline" 2>/dev/null |
           grep -Eq '(^|/)(UnifiedPlayer\.dll|photo-player-type-a)([[:space:]]|$)'; then
            printf 'TAG|%s|UnifiedPlayer.dll\n' "${proc##*/}"
        fi
    esac
done
printf 'DONE|yes\n'
"""


def process_family(comm):
    name = comm.casefold()
    if name in ('unifiedplayer.dll', 'unifiedplayer.d', 'unifiedplayer.dl',
                'photo-player-type-a', 'photo-player-ty', 'photo-player-typ'):
        return 'UnifiedPlayer.dll'
    return next((label for label in TRACKED if label.casefold() == name), None)


@dataclass(frozen=True)
class Proc:
    pid: int
    comm: str
    ppid: int
    flags: int
    ticks: int
    start: int

    @classmethod
    def parse(cls, line):
        prefix, suffix = line.rsplit(') ', 1)
        pid, comm = prefix.split(' (', 1)
        fields = suffix.split()
        return cls(int(pid), comm, int(fields[1]), int(fields[6]),
                   int(fields[11]) + int(fields[12]), int(fields[19]))


def evaluate_p1(raw, require_fault_free=True):
    lines = raw.splitlines()
    uptime = float(lines[0].split()[0])
    tick_hz = int(lines[1])
    fault_text = next(x.split('|')[1] for x in lines if x.startswith('FAULTS|'))
    faults = int(fault_text) if fault_text.isdigit() else None
    method = next(x.split('|')[1] for x in lines if x.startswith('METHOD|'))
    elapsed = []
    if method == 'ps etimes':
        for row in lines:
            match = re.fullmatch(r'\s*(\d+)\s+(\d+)\s+bt-service', row)
            if match:
                elapsed.append((int(match[1]), float(match[2])))
    elif method == '/proc stat starttime':
        for line in lines:
            if line.startswith('STAT|'):
                proc = Proc.parse(line[5:])
                elapsed.append((proc.pid, uptime - proc.start / tick_hz))
    passed = bool(elapsed) and all(0 <= uptime - e <= 120 for _, e in elapsed)
    if require_fault_free:
        passed = passed and faults == 0
    return passed, uptime, method, faults, elapsed


def p1(run, stage, enforce=True, require_fault_free=True, journal=False):
    raw = sh(P1_READ)
    run.save(stage + '-P1-raw', raw)
    passed, uptime, method, faults, elapsed = evaluate_p1(raw, require_fault_free)
    run.save(stage + '-P1', f'{"PASS" if passed else "FAIL"}\nuptime_s={uptime:.2f}\n'
             f'method={method}\nfault_count={faults if faults is not None else "unavailable"}\n'
             f'fault_source=current dmesg ring\nfault_count_is_gate={str(require_fault_free).lower()}\n'
             + ''.join(f'pid={pid} elapsed_s={age:.2f}\n' for pid, age in elapsed))
    if journal:
        try:
            result = sh(P1_JOURNAL, 5)
        except (RuntimeError, subprocess.TimeoutExpired) as error:
            result = f'source=kernel journal unavailable ({type(error).__name__})\n'
        run.save(stage + '-P1-journal', result)
    if enforce and not passed:
        raise RuntimeError(stage + ' P1 failed: missing, recently restarted or faulted bt-service')
    return passed


def parse_p2(raw):
    values, process, tags, pressure = {}, {}, {}, []
    for line in raw.splitlines():
        key, sep, value = line.partition('|')
        if not sep:
            continue
        if key == 'STAT':
            proc = Proc.parse(value)
            process[proc.pid] = proc
        elif key == 'TAG':
            pid, label = value.split('|', 1)
            tags[int(pid)] = label
        elif key == 'PRESSURE':
            pressure.append(value)
        else:
            values[key] = value
    if values.get('DONE') != 'yes' or not process or not values['CPU'].startswith('cpu '):
        raise ValueError('incomplete /proc CPU snapshot')
    return values, process, tags, pressure


def evaluate_p2(first, last, boot_id):
    a, early, early_tags, pressure_a = parse_p2(first)
    z, late, late_tags, pressure_z = parse_p2(last)
    if a['BOOT'] != boot_id or z['BOOT'] != boot_id or a['HZ'] != z['HZ']:
        raise ValueError('P2 changed boot identity or CLK_TCK')
    t0, t1 = (float(x['UPTIME'].split()[0]) for x in (a, z))
    hz = int(a['HZ'])
    if not 59.5 <= t1 - t0 <= 62 or hz < 1:
        raise ValueError(f'P2 window has unexpected duration {t1 - t0:.2f} s')
    if sum(map(int, z['CPU'].split()[1:9])) < sum(map(int, a['CPU'].split()[1:9])):
        raise ValueError('aggregate CPU counters went backwards')

    def collector(proc, procs, shell_pid):
        seen = set()
        while proc and proc.pid not in seen:
            if proc.pid == shell_pid or proc.comm == 'sdbd':
                return True
            seen.add(proc.pid)
            proc = procs.get(proc.ppid)
        return False

    rates = []
    observed = {name: [False, False, 0.0, 0] for name in TRACKED}
    for i, (procs, tags) in enumerate(((early, early_tags), (late, late_tags))):
        for pid, proc in procs.items():
            family = tags.get(pid) or process_family(proc.comm)
            if family:
                observed[family][i] = True
    for pid, proc in late.items():
        prior = early.get(pid)
        same = prior is not None and prior.start == proc.start
        if not same and proc.start < t0 * hz:
            continue
        ticks = proc.ticks - (prior.ticks if same else 0)
        if ticks < 0:
            raise ValueError(f'PID {pid} CPU counters went backwards')
        pct = ticks * 100 / (t1 - t0) / hz
        exempt = ('kernel' if proc.flags & 0x00200000 else
                  'collector' if collector(proc, late, int(z['COLLECTOR']))
                  or (same and collector(prior, early, int(a['COLLECTOR']))) else '')
        rates.append((pct, proc, exempt))
        family = late_tags.get(pid) or process_family(proc.comm)
        if family:
            observed[family][2] += pct
            observed[family][3] += 1
    rates.sort(key=lambda item: (-item[0], item[1].pid))
    failed = [(pct, proc.pid, proc.comm) for pct, proc, exempt in rates if not exempt and pct > 10]
    before_only = sum(pid not in late or proc.start != late[pid].start for pid, proc in early.items())
    lines = [f'{"FAIL" if failed else "PASS"}', f't0={t0:.2f} t1={t1:.2f} CLK_TCK={hz}',
             f'CPU t0: {a["CPU"]}', f'CPU t1: {z["CPU"]}', f'PIDs lost before t1: {before_only}',
             f'PSI t0: {"; ".join(pressure_a)}', f'PSI t1: {"; ".join(pressure_z)}',
             'top 15 percent of one core (pid | comm | percent | exclusion)']
    lines += [f'{proc.pid} | {proc.comm} | {pct:.3f} | {exempt or "-"}'
              for pct, proc, exempt in rates[:15]]
    lines += [f'{name} | t0={"present" if pre else "absent"} | t1={"present" if post else "absent"} | '
              + (f'{pct:.3f}% of one core' if samples else 'CPU unavailable')
              for name, (pre, post, pct, samples) in observed.items()]
    lines += [f'over 10%: {pid} {comm} {pct:.3f}%' for pct, pid, comm in failed]
    return not failed, '\n'.join(lines) + '\n'


def bms_cpu(summary):
    row = next((line for line in summary.splitlines() if line.startswith('bms-service |')), '')
    match = re.search(r'([0-9.]+)% of one core', row)
    if match:
        return float(match[1])
    return 0.0 if 't0=absent | t1=absent' in row else None


def p2(run, stage, start=None, observe_tv=None, enforce=True):
    if start is not None:
        run.wait(start)
    t_start = time.monotonic()
    first = sh(P2_READ, 25)
    run.save(stage + '-P2-t0', first)
    if observe_tv:
        observe_tv(run, stage + '-P2-t0')
    time.sleep(max(0, 60 - (time.monotonic() - t_start)))
    last = sh(P2_READ, 25)
    run.save(stage + '-P2-t1', last)
    okay, summary = evaluate_p2(first, last, run.boot)
    if start is not None:
        row = next(line for line in first.splitlines() if line.startswith('UPTIME|'))
        actual = float(row.split('|', 1)[1].split()[0])
        if not start <= actual <= start + 1.5:
            okay = False
            summary = 'FAIL\n' + summary.split('\n', 1)[1] + f'P2 started outside the {start:.0f} s slot\n'
    run.save(stage + '-P2', summary)
    if observe_tv:
        observe_tv(run, stage + '-P2-t1')
    if enforce and not okay:
        raise RuntimeError(stage + ' P2 failed; inspect the exact window and background CPU receipt')
    return okay, bms_cpu(summary)
