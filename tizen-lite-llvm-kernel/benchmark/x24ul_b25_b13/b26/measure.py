"""Record .26 health and v7 verdict evidence around the unchanged kit."""
import json
import os
from pathlib import Path
import re
import shlex
import sys

ROOT = Path(__file__).resolve().parent
BENCHMARK = ROOT.parents[1]
KIT = BENCHMARK / 'kit_x24ul_llvm'
sys.path[:0] = [str(ROOT / 'prepare'), str(KIT), str(KIT / 'round')]

import collect_u11 as kit
from x24ul_board_profile import install
from settle import Board, SERIAL, installer_events, installer_summary, save_json
from board import KNOWN_UNITS, USB
from fixed_state import NETFLIX_EXE
from tv_state import read_state

CATALOG = 'com.samsung.tv.default-actions-catalog'
memory_line = kit.c1.memory_line
memory_counters = kit.c1.memory_counters
b_sample = kit.c1.b_sample
finish_g = kit.g


def cssp_entrypoint(board):
    raw = board.shell("""for f in /opt/share/packages/com.samsung.tv.CSSP.xml /usr/share/packages/com.samsung.tv.CSSP.xml; do
    if test -r "$f"; then grep -m1 'appid="com.samsung.tv.CSSP"' "$f"; break; fi
done; true""")
    match = re.search(r'\bexec="((?:/opt)?/usr/apps/com\.samsung\.tv\.CSSP/bin/[\w.-]+)"', raw)
    return match[1] if match else ''


def process_entrypoints(run, label, cssp):
    pattern = re.escape(cssp) + r'( \(deleted\))?$'
    command = f"""set -e
test "$(cat /proc/sys/kernel/random/boot_id)" = {run.boot}
printf 'BOOT|%s\\n' {run.boot}
printf 'UPTIME|'; cat /proc/uptime
printf 'HZ|'; getconf CLK_TCK
cssp={shlex.quote(cssp)}
printf 'CSSP_ENTRY|%s\\n' "$cssp"
mapped=''
if test -n "$cssp"; then
    mapped=$(grep -El {shlex.quote(' ' + pattern)} /proc/[0-9]*/maps 2>/dev/null | cut -d/ -f3 | tr '\\n' ' ')
fi
find /proc/[0-9]*/exe -maxdepth 0 -type l -printf '%p|%l\\n' 2>/dev/null |
while IFS='|' read -r link exe; do
    path=${{link%/exe}}
    pid=${{path##*/}}
    entry=''
    method=''
    if test "$exe" = {shlex.quote(NETFLIX_EXE)}; then
        entry="$exe"
        method=netflix-exe
    elif test -n "$cssp" && test "$exe" = "$cssp"; then
        entry="$cssp"
        method=cssp-exe
    elif test -n "$cssp"; then
        case " $mapped " in
            *" $pid "*) entry="$cssp"; method=cssp-managed-map ;;
        esac
        if test -z "$entry"; then
            case "$exe" in
                *dotnet*|*mono*|*launcher*)
                    if tr '\\000' '\\n' < "$path/cmdline" 2>/dev/null | grep -Fxq -- "$cssp"; then
                        entry="$cssp"
                        method=cssp-managed-argv
                    fi ;;
            esac
        fi
    fi
    test -n "$entry" || continue
    {{ IFS= read -r prior < "$path/stat"; }} 2>/dev/null || continue
    set -- ${{prior##*) }}
    test "$#" -ge 20 && test "$1" != Z && test "$(($7 & 2097152))" -eq 0 || continue
    start=${{20}}
    test "$(readlink "$link" 2>/dev/null)" = "$exe" || continue
    {{ IFS= read -r after < "$path/stat"; }} 2>/dev/null || continue
    set -- ${{after##*) }}
    test "${{20}}" = "$start" || continue
    printf 'MATCH|%s|%s|%s|%s|%s\\n' "$pid" "$start" "$method" "$entry" "$exe"
done
printf 'DONE|yes\\n'"""
    kit.c1.read_optional(run, f'{label}-process-entrypoints', command, timeout=15)


def package_rows(folder, stage, profile):
    return {line.split('|', 1)[0]: line.split('|')[1:]
            for line in (folder / f'{stage}-{profile}.txt').read_text().splitlines() if '|' in line}


def check_catalog(run, events):
    catalog = [row for row in events if row['package'] == CATALOG]
    before = {profile: package_rows(run.out, 'A', profile) for profile in ('system', 'user')}
    after = {profile: package_rows(run.out, 'G', profile) for profile in ('system', 'user')}
    installed = after['user'].get(CATALOG) or after['system'].get(CATALOG) or []
    starts = [row for row in catalog if row['status'] == 'START']
    failures = [row for row in catalog if row['status'] == 'FAIL']
    qualifies = bool(installed and starts and failures and len(starts) + len(failures) == len(catalog)
                     and {row['pid'] for row in starts} == {row['pid'] for row in failures}
                     and all(row['version'] == installed[0] for row in starts)
                     and all(row['uptime_s'] < 233 for row in failures))
    waived = []
    for profile, prior in before.items():
        latest = after[profile]
        changes = {name for name in prior.keys() | latest.keys() if prior.get(name) != latest.get(name)}
        issue = f'{profile} changed during boot or measurement'
        if qualifies and changes == {CATALOG} and issue in run.issues:
            run.issues.remove(issue)
            waived.append(issue)
    save_json(run.out / 'G-catalog-verdict.json', dict(g_version=installed[0] if installed else None,
                                                      qualifies=qualifies, events=catalog, waived=waived))


def media_server(run, board):
    pids = set()
    for stage in ('B', 'E'):
        receipt = run.out / f'{stage}-P2.txt'
        if receipt.is_file():
            pids.update(re.findall(r'(?m)^over 10%: (\d+) media-server\s+[\d.]+%', receipt.read_text()))
    if not pids:
        return
    selected = ' '.join(sorted(pids, key=int))
    board.check_boot(run.boot)
    command = f'''set -e
test "$(cat /proc/sys/kernel/random/boot_id)" = {run.boot}
cat /proc/uptime
for pid in {selected}; do
    if [ "$(cat /proc/$pid/comm 2>/dev/null)" != media-server ]; then
        printf 'media-server PID %s no longer matches\\n' "$pid"
        continue
    fi
    for task in /proc/$pid/task/[0-9]*; do
        [ -r "$task/stat" ] || continue
        printf '%s\\n' "$task"
        cat "$task/comm" "$task/stat" || true
    done
done'''
    run.save('G-media-server-threads', board.shell(command))
    read_state(run, 'G-media-server')


def health(run, board, stage, usb):
    board.check_boot(run.boot)
    current_usb = board.shell(USB)
    run.save(f'{stage}-usb-sysfs', current_usb)
    if sorted(current_usb.splitlines()) != sorted(usb.splitlines()):
        raise RuntimeError(f'{stage}: USB inventory differs from Step 0')
    board.kernel(run.out, f'{stage}-compat', whole=True)


def run_measurement(board, usb):
    def a(run):
        memory_line(run)
        health(run, board, 'A', usb)
        run.save('A-cssp-entrypoint', (cssp or 'unverified') + '\n')

    def e(run, label):
        memory_counters(run, label)
        if label == 'E-pre':
            health(run, board, label, usb)

    def b(run, label):
        b_sample(run, label)
        process_entrypoints(run, label, cssp)

    def g(run):
        finish_g(run)
        health(run, board, 'G', usb)
        board.check_boot(run.boot)
        btime = int(board.shell("awk '$1 == \"btime\" {print $2}' /proc/stat").strip())
        events = installer_events(board, btime)
        save_json(run.out / 'G-installer-this-boot.json', events)
        _, version_changes, _ = installer_summary(events)
        if version_changes:
            run.issue('Installer recorded application version changes')
        check_catalog(run, events)
        media_server(run, board)
        modules = (run.out / 'G-modules.txt').read_text()
        sound = run.capture('G-cards', 'cat /proc/asound/cards')
        home = run.capture('G-native-home', "ps -ww -eo pid,etimes,comm | grep '[n]ative-home'")
        run.capture('G-kallsyms-count', 'wc -l /proc/kallsyms')
        failed = set(re.findall(r'(?m)^\s*(?:●\s+)?([\w.@-]+)\.service\s+loaded\s+failed',
                                (run.out / 'G-failed.txt').read_text()))
        home_running = re.search(r'(?m)^\s*\d+\s+\d+\s+\S*native-home\s*$', home)
        if not re.search(r'(?m)^utpa2k\s', modules) or not re.search(r'(?m)^\s*\d+\s+\[', sound) or not home_running:
            raise RuntimeError('G: utpa2k, ALSA card or native-home missing')
        if failed - KNOWN_UNITS:
            raise RuntimeError(f'G: unexpected failed units {sorted(failed - KNOWN_UNITS)}')
        kills = {(row['process'], row['uptime_s'], row['pid'])
                 for receipt in run.out.glob('*-compat-kernel-health.json')
                 for row in json.loads(receipt.read_text())['d_sigkill']}
        p1_failed = any((run.out / f'{stage}-P1.txt').read_text().startswith('FAIL') for stage in ('A', 'E'))
        affected = failed | ({'bt-service'} if p1_failed else set())
        if any(sum(name == process for name, _, _ in kills) > 1 for process in affected):
            raise RuntimeError('G: repeated D-state SIGKILL affected a failed service or P1')

    kit.c1.memory_line = a
    kit.c1.memory_counters = e
    kit.c1.b_sample = b
    kit.g = g
    install(kit.u7)
    cssp = cssp_entrypoint(board)
    kit.main()


if __name__ == '__main__':
    args = kit.parse_args()
    if args.serial != SERIAL or os.environ.get('R2_RECOVER_HOST_SERVER'):
        sys.exit('Only .26 is supported; shared SDB server recovery is prohibited.')
    checks = [ROOT / image / 'step0' / 'recheck' / 'passed.json' for image in ('C', 'A')]
    match = next((path for path in checks if path.is_file()
                  and json.loads(path.read_text())['build_id'] == args.expected_build), None)
    if match is None:
        sys.exit('Expected BUILD_ID must be verified for case 3 before measurement.')
    usb = match.with_name('usb.txt').read_text()
    run_measurement(Board(SERIAL), usb)
