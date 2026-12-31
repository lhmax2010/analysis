"""Read-only Update 7 process and CPU checks."""
from dataclasses import dataclass
import re
import subprocess
import time

from collect import sh

TRACKED = ('netflix-app', 'UnifiedPlayer.dll', 'bms-service', 'primevideo')
NETFLIX_EXE = '/opt/usr/apps/org.tizen.netflix-app/bin/netflix-app'
B3_EXCLUSION = 'exempt (B3 netflix-app by exe)'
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
EXE_SCAN = r"""
scan_executables() {
    mode=$1
    for proc in /proc/[0-9]*; do
        { IFS= read -r stat < "$proc/stat"; } 2>/dev/null || continue
        set -- ${stat##*) }
        [ "$#" -ge 20 ] || continue
        [ "$1" != Z ] && [ "$(($7 & 2097152))" -eq 0 ] || continue
        pid=${proc##*/}
        start=${20}
        if ! exe=$(readlink "$proc/exe" 2>&1); then
            printf 'EXE_ERROR|%s|%s|%s\n' "$pid" "$start" "${exe:-readlink failed or process exited}"
            continue
        fi
        if ! { IFS= read -r current < "$proc/stat"; } 2>/dev/null; then
            printf 'EXE_ERROR|%s|%s|process exited while reading exe\n' "$pid" "$start"
            continue
        fi
        set -- ${current##*) }
        if [ "${20}" != "$start" ]; then
            printf 'EXE_ERROR|%s|%s|process starttime changed while reading exe\n' "$pid" "$start"
            continue
        fi
        if [ "$mode" = p2 ] || [ "$exe" = "$netflix_exe" ]; then
            printf 'EXE|%s|%s|%s\n' "$pid" "$start" "$exe"
        fi
        [ "$exe" = "$netflix_exe" ] || continue
        if [ "$mode" != p2 ]; then printf 'STAT|%s\n' "$current"; fi
        if [ "$mode" = presence ]; then continue; fi
        read -r thread_uptime rest < /proc/uptime
        printf 'NETFLIX_CLOCK|%s|%s\n' "$pid" "$thread_uptime"
        for task in "$proc"/task/[0-9]*/stat; do
            { IFS= read -r entry < "$task"; } 2>/dev/null || continue
            printf 'THREAD|%s|%s\n' "$pid" "$entry"
        done
    done
    printf 'EXE_SCAN|yes\n'
}
"""
EXE_SCAN = f"netflix_exe='{NETFLIX_EXE}'\n" + EXE_SCAN
NETFLIX_READ = r"""
printf 'BOOT|'; cat /proc/sys/kernel/random/boot_id || exit 1
printf 'UPTIME|'; cat /proc/uptime || exit 1
printf 'HZ|'; getconf CLK_TCK || exit 1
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


class Executables:
    def __init__(self, raw):
        self.paths, self.errors, self.threads, self.clocks = {}, {}, {}, {}
        self.captured = False
        for line in raw.splitlines():
            kind, _, value = line.partition('|')
            if kind in ('EXE', 'EXE_ERROR'):
                pid, start, path = value.split('|', 2)
                entries = self.paths if kind == 'EXE' else self.errors
                entries[int(pid), int(start)] = path
            elif kind == 'THREAD':
                pid, stat = value.split('|', 1)
                thread = Proc.parse(stat)
                self.threads.setdefault(int(pid), {})[thread.pid, thread.start] = thread
            elif kind == 'NETFLIX_CLOCK':
                pid, uptime = value.split('|', 1)
                self.clocks[int(pid)] = float(uptime)
            elif kind == 'EXE_SCAN':
                self.captured = value == 'yes'

    def netflix(self, proc):
        return proc is not None and self.paths.get((proc.pid, proc.start)) == NETFLIX_EXE


def netflix_rows(first, last, early, late, seconds, hz):
    """Describe executable-confirmed process and thread deltas on matching lifetimes."""
    pids = sorted({proc.pid for snapshot, processes in ((first, early), (last, late))
                   for proc in processes.values() if snapshot.netflix(proc)})
    lines = ['Netflix by exe | PID | comm | t0 | t1 | percent of one core']
    if not pids:
        lines.append('Netflix executable not observed at either endpoint')
    for pid in pids:
        a, z = early.get(pid), late.get(pid)
        a_ok, z_ok = first.netflix(a), last.netflix(z)
        same = a_ok and z_ok and a.start == z.start
        pct = (f'{(z.ticks-a.ticks)*100/(seconds*hz):.3f}%'
               if same and z.ticks >= a.ticks else 'unverified')
        proc = z if z_ok else a
        lines.append(f'PID | {pid} | {proc.comm} | {"yes" if a_ok else "unverified"} | '
                     f'{"yes" if z_ok else "unverified"} | {pct}')
        before, after = first.threads.get(pid, {}), last.threads.get(pid, {})
        elapsed = last.clocks.get(pid, 0) - first.clocks.get(pid, 0)
        for key in sorted(before.keys() | after.keys()):
            t0, t1 = before.get(key), after.get(key)
            thread = t1 or t0
            pct = 'unverified'
            if same and t0 and t1 and pid in first.clocks and elapsed > 0 and t1.ticks >= t0.ticks:
                pct = f'{(t1.ticks-t0.ticks)*100/(elapsed*hz):.3f}%'
            lines.append(f'Thread | {pid} | {thread.pid} | {thread.comm} | {pct}')
    return lines


def netflix_presence(run, stage):
    raw = sh(NETFLIX_READ + EXE_SCAN + '\nscan_executables presence\n', 25)
    run.save(stage + '-netflix-app-raw', raw)
    exe = Executables(raw)
    if f'BOOT|{run.boot}' not in raw.splitlines() or not exe.captured:
        raise ValueError(stage + ' Netflix presence snapshot incomplete or changed boot')
    pids = sorted(pid for (pid, _), path in exe.paths.items() if path == NETFLIX_EXE)
    run.save(stage + '-netflix-app',
             f'netflix-app running: {"yes" if pids else "no"}\n'
             f'PIDs matching {NETFLIX_EXE}: {", ".join(map(str, pids)) or "none"}\n'
             f'unreadable executable observations: {len(exe.errors)}\n')


def netflix_e_endpoint(run, stage):
    raw = sh(NETFLIX_READ + EXE_SCAN + '\nscan_executables window\n', 25)
    run.save('E-netflix-app-' + stage, raw)
    if f'BOOT|{run.boot}' not in raw.splitlines() or not Executables(raw).captured:
        raise ValueError('E Netflix snapshot incomplete or changed boot')
    if stage == 't0':
        run.save('E-netflix-app', 'Before-first receipt captured. After-last comparison unverified.\n')
        return
    before = (run.out / 'E-netflix-app-t0.txt').read_text()
    clocks = []
    processes = []
    for sample in (before, raw):
        uptime = float(re.search(r'(?m)^UPTIME\|([\d.]+)', sample)[1])
        hz = int(re.search(r'(?m)^HZ\|(\d+)$', sample)[1])
        clocks.append((uptime, hz))
        process = [Proc.parse(row[5:]) for row in sample.splitlines() if row.startswith('STAT|')]
        processes.append({proc.pid: proc for proc in process})
    (t0, hz), (t1, last_hz) = clocks
    if hz <= 0 or last_hz != hz or t1 <= t0:
        raise ValueError('E Netflix snapshot clocks inconsistent')
    rows = netflix_rows(Executables(before), Executables(raw), *processes, t1-t0, hz)
    run.save('E-netflix-app', f't0={t0:.2f} t1={t1:.2f} CLK_TCK={hz}\n' + '\n'.join(rows) + '\n')


def evaluate_p2(first, last, boot_id, p2_exempt=None):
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
    early_exe, late_exe = Executables(first), Executables(last)
    by_exe = early_exe.captured or late_exe.captured

    def family(proc, tags, exe):
        if by_exe:
            if exe.netflix(proc):
                return 'netflix-app'
            if process_family(proc.comm) == 'netflix-app':
                return None
        return tags.get(proc.pid) or process_family(proc.comm)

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
    for i, (procs, tags, exe) in enumerate(((early, early_tags, early_exe), (late, late_tags, late_exe))):
        for proc in procs.values():
            label = family(proc, tags, exe)
            if label:
                observed[label][i] = True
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
        label = family(proc, late_tags, late_exe)
        if by_exe and label == 'netflix-app' and not (same and early_exe.netflix(prior)):
            continue
        if label:
            observed[label][2] += pct
            observed[label][3] += 1
    rates.sort(key=lambda item: (-item[0], item[1].pid))
    high = [(pct, proc) for pct, proc, exempt in rates if not exempt and pct > 10]
    exempt_pid = None
    if p2_exempt == 'netflix-app' and len(high) == 1:
        proc = high[0][1]
        prior = early.get(proc.pid)
        if prior and prior.start == proc.start and early_exe.netflix(prior) and late_exe.netflix(proc):
            exempt_pid = proc.pid
    failed = [(pct, proc) for pct, proc in high if proc.pid != exempt_pid]
    before_only = sum(pid not in late or proc.start != late[pid].start for pid, proc in early.items())
    lines = [f'{"FAIL" if failed else "PASS"}', f't0={t0:.2f} t1={t1:.2f} CLK_TCK={hz}',
             f'CPU t0: {a["CPU"]}', f'CPU t1: {z["CPU"]}', f'PIDs lost before t1: {before_only}',
             f'PSI t0: {"; ".join(pressure_a)}', f'PSI t1: {"; ".join(pressure_z)}',
             'top 15 percent of one core (pid | comm | percent | exclusion)']
    lines += [f'{proc.pid} | {proc.comm} | {pct:.3f} | '
              f'{B3_EXCLUSION if proc.pid == exempt_pid else exempt or "-"}'
              for pct, proc, exempt in rates[:15]]
    lines += [f'{name} | t0={"present" if pre else "absent"} | t1={"present" if post else "absent"} | '
              + (f'{pct:.3f}% of one core' if samples else 'CPU unavailable')
              for name, (pre, post, pct, samples) in observed.items()]
    if exempt_pid is not None:
        lines.append(f'over 10% exempted: {exempt_pid} {B3_EXCLUSION}')
    for pct, proc in failed:
        lines.append(f'over 10%: {proc.pid} {proc.comm} {pct:.3f}%')
        if by_exe or p2_exempt:
            key = (proc.pid, proc.start)
            for label, endpoint in (('t0', early_exe), ('t1', late_exe)):
                path = endpoint.paths.get(key)
                reason = endpoint.errors.get(key, 'no matching PID/starttime executable receipt')
                lines.append(f'  {proc.pid} {label} exe: {path}' if path else
                             f'  {proc.pid} {label} exe unreadable: {reason}')
    if by_exe:
        lines.extend(netflix_rows(early_exe, late_exe, early, late, t1-t0, hz))
    return not failed, '\n'.join(lines) + '\n'


def bms_cpu(summary):
    row = next((line for line in summary.splitlines() if line.startswith('bms-service |')), '')
    match = re.search(r'([0-9.]+)% of one core', row)
    if match:
        return float(match[1])
    return 0.0 if 't0=absent | t1=absent' in row else None


def p2(run, stage, start=None, observe_tv=None, enforce=True, *,
       record_netflix=False, p2_exempt=None, start_slack=0):
    if start is not None:
        run.wait(start)
    # E has no fixed uptime in the original procedure. When slack is selected,
    # use its own board-clock opening target immediately before the scan.
    opening = start if start is not None else run.state()[1] if start_slack else None
    t_start = time.monotonic()
    command = EXE_SCAN + P2_READ + '\nscan_executables p2\n' if record_netflix else P2_READ
    first = sh(command, 25)
    run.save(stage + '-P2-t0', first)
    if observe_tv:
        observe_tv(run, stage + '-P2-t0')
    time.sleep(max(0, 60 - (time.monotonic() - t_start)))
    last = sh(command, 25)
    run.save(stage + '-P2-t1', last)
    okay, summary = evaluate_p2(first, last, run.boot, p2_exempt)
    if opening is not None:
        row = next(line for line in first.splitlines() if line.startswith('UPTIME|'))
        actual = float(row.split('|', 1)[1].split()[0])
        limit = opening + 1.5 + start_slack
        if start_slack:
            run.save(stage + '-P2-opening',
                     f'target_s={opening:.2f} latest_s={limit:.2f} actual_s={actual:.2f} slack_s={start_slack:g}\n')
        if not opening <= actual <= limit:
            okay = False
            summary = 'FAIL\n' + summary.split('\n', 1)[1] + f'P2 started outside the {opening:.0f} s slot\n'
    run.save(stage + '-P2', summary)
    if observe_tv:
        observe_tv(run, stage + '-P2-t1')
    if enforce and not okay:
        raise RuntimeError(stage + ' P2 failed; inspect the exact window and background CPU receipt')
    return okay, bms_cpu(summary)
