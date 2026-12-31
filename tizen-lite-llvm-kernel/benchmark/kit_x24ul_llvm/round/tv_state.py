"""Read-only TV focus, decoder evidence and bms-service CPU."""
import re
import time

from collect import sh

SOURCE_READ = r"""
current="$(buxton2ctl get memory memory/eden/source/current_source 2>&1)"
rc=$?
printf 'CURRENT_SOURCE_RC|%s\nCURRENT_SOURCE|%s\n' "$rc" "$current"
source_type="$(buxton2ctl get memory memory/system/source_type 2>&1)"
rc=$?
printf 'SOURCE_TYPE_RC|%s\nSOURCE_TYPE|%s\n' "$rc" "$source_type"
true
"""


def source_value(data, label):
    raw = next((line.split('|', 1)[1] for line in data.splitlines() if line.startswith(label+'|')), '')
    rc = next((line.split('|', 1)[1] for line in data.splitlines() if line.startswith(label+'_RC|')), '')
    if rc != '0' or not raw:
        return 'unavailable' + (': ' + raw if raw else '')
    return raw.rsplit(' = ', 1)[-1]


def is_hdmi1(data):
    return bool(re.search(r'\bSOURCE_TYPE_HDMI1\b', source_value(data, 'CURRENT_SOURCE'))) and (
        'CURRENT_SOURCE_RC|0' in data.splitlines()
    )


FOCUS = r"""
printf 'BOOT|'; cat /proc/sys/kernel/random/boot_id || exit 1
printf 'UPTIME|'; cat /proc/uptime || exit 1
read up rest </proc/uptime
if command -v aul_window >/dev/null; then
    result="$(aul_window get_focused_pid 2>&1)"
    printf '%s\n' "$result"
    pid="$(printf '%s\n' "$result" | sed -n 's/^\[get_focused_pid\] result: \([0-9][0-9]*\)$/\1/p' | head -n 1)"
    if test -n "$pid" && test "$pid" -gt 0; then
        printf 'FOCUS_PID|%s\n' "$pid"
        if test -r "/proc/$pid/comm"; then printf 'FOCUS_COMM|'; cat "/proc/$pid/comm"; fi
        if command -v app_launcher >/dev/null; then
            app_launcher -S 2>/dev/null | awk -v id="($pid)" '$NF==id {print "FOCUS_APP|"$1}'
        fi
    fi
    aul_window foreach_window_stack 2>/dev/null |
        awk '/Process ID:|Visibility:|Is Focused:/ {print "WINDOW|"$0; if (++n==24) exit}'
fi
true
"""

DEVICES = r"""
for node in /sys/class/video4linux/video*; do
    test -r "$node/name" || continue
    IFS= read -r name < "$node/name"
    case "$name" in *-mfc-dec*|*vdec*) printf 'VDEC_NODE|/dev/%s|%s\n' "${node##*/}" "$name";; esac
done
if command -v fuser >/dev/null; then
    for node in /sys/class/video4linux/video*; do
        test -r "$node/name" || continue
        IFS= read -r name < "$node/name"
        case "$name" in
            *-mfc-dec*|*vdec*)
                users="$(fuser "/dev/${node##*/}" 2>/dev/null)"
                rc=$?
                printf 'VDEC_OPENS|/dev/%s|%s|%s\n' "${node##*/}" "$rc" "$users";;
        esac
    done
else
    echo 'VDEC_OPENS_UNAVAILABLE|fuser'
fi
true
"""

VIDEO_LOG = r"""
read up rest </proc/uptime
if kernel="$(dmesg)"; then
    echo 'VDEC_DMESG|read'
    printf '%s\n' "$kernel" |
        awk -v up="$up" 'match($0,/^\[[[:space:]]*[0-9]+\.[0-9]+\]/) {
            t=substr($0,RSTART+1,RLENGTH-2)+0
            if (up-t<=65 && t<=up+5) print
        }' |
        grep -Ei 'SOC_VDEC.*(DecodeFrame|video_info|rc!|stream.?on|stream.?off)|SOC_DRM_VIDEO.*(cur_frame|InHRes)' |
        grep -Eiv 'https?://|token|cookie|authorization|account|secure_log' | cut -c1-320 |
        tail -25 | sed 's/^/KERNEL_VIDEO|/'
else
    echo 'VDEC_DMESG|unavailable'
fi
true
"""

PLAYER_LOG = r"""
if command -v dlogutil >/dev/null; then
    for buf in main system; do
        dlogutil -d -b "$buf" -v threadtime --start-from='now - 65' --end-to=now '*:V' 2>/dev/null |
            grep -Ei '(bms-service|tv.?plus|slive|player|vdec|decoder).*(stream|video.?size|resolution|buffer|playing|playback)' |
            grep -Eiv 'https?://|token|cookie|authorization|account|secure_log' | cut -c1-320 |
            tail -20 | sed 's/^/PLAYER_LOG|/'
    done
fi
true
"""

BMS_READ = r"""
printf 'BOOT|'; cat /proc/sys/kernel/random/boot_id || exit 1
printf 'UPTIME|'; cat /proc/uptime || exit 1
printf 'HZ|'; getconf CLK_TCK || exit 1
for pid in $(pidof bms-service 2>/dev/null); do
    if IFS= read -r entry 2>/dev/null < "/proc/$pid/stat"; then
        printf 'STAT|%s\n' "$entry"
    fi
done
true
"""


def read_state(run, label):
    data = '\n'.join(sh(probe, 15) for probe in (SOURCE_READ, FOCUS, DEVICES, VIDEO_LOG, PLAYER_LOG))
    final_boot = sh('cat /proc/sys/kernel/random/boot_id', 5).strip()
    data += f'\nEND_BOOT|{final_boot}\n'
    run.save(label + '-TV', data)
    if final_boot != run.boot or f'BOOT|{run.boot}' not in data.splitlines():
        raise ValueError('TV evidence came from a different boot')
    apps = [line.split('|', 1)[1] for line in data.splitlines() if line.startswith('FOCUS_APP|')]
    if apps:
        focus = ', '.join(apps)
    else:
        focus = next((line.split('|', 1)[1] for line in data.splitlines() if line.startswith('FOCUS_COMM|')),
                     'unverified')
    opened = any(re.match(r'VDEC_OPENS\|[^|]+\|0\|', line) for line in data.splitlines())
    readable = any(re.match(r'VDEC_OPENS\|[^|]+\|[01]\|', line) for line in data.splitlines())
    decoder = ('recent frame/decoder events' if 'KERNEL_VIDEO|' in data else
               'no recent frame/decoder events' if 'VDEC_DMESG|read' in data else
               'kernel video log unavailable')
    clients = ('decoder device open' if opened else
               'no decoder device open observed' if readable else 'decoder device opens unverified')
    log = 'recent player events retained' if 'PLAYER_LOG|' in data else 'no matching recent player events'
    current = source_value(data, 'CURRENT_SOURCE')
    system = source_value(data, 'SOURCE_TYPE')
    run.save(label + '-TV-summary', f'foreground={focus}\nvideo={decoder}; {clients}\nplayer={log}\n'
             f'current_source={current}\nsource_type={system}\n')
    if getattr(getattr(run, 'args', None), 'ready_hdmi1', False) and not is_hdmi1(data):
        raise RuntimeError(label + ' did not verify HDMI1; see source and window receipts')


def measure_a(run, parse_proc):
    read_state(run, 'A')
    first = sh(BMS_READ, 10)
    time.sleep(5)
    last = sh(BMS_READ, 10)
    for label, data in [('t0', first), ('t1', last)]:
        run.save('A-bms-' + label, data)
        if f'BOOT|{run.boot}' not in data.splitlines():
            raise ValueError('A CPU probe changed boot')
    secs = [float(re.search(r'(?m)^UPTIME\|([\d.]+)', raw)[1]) for raw in (first, last)]
    hz = [int(re.search(r'(?m)^HZ\|(\d+)', raw)[1]) for raw in (first, last)]
    samples = [{(p.pid, p.start): p.ticks for p in
                (parse_proc(line[5:]) for line in raw.splitlines() if line.startswith('STAT|'))}
               for raw in (first, last)]
    if secs[1] <= secs[0] or hz[0] != hz[1] or hz[1] < 1:
        raise ValueError('A CPU probe clocks are inconsistent')
    before, after = samples
    if before.keys() == after.keys():
        delta = sum(after[pid] - before[pid] for pid in before)
        value = f'{100 * delta / hz[1] / (secs[1] - secs[0]):.3f}%'
        if not before:
            value += ' (absent at endpoints)'
    else:
        value = 'unverified (PID set changed)'
    run.save('A-bms', f't0={secs[0]:.2f} t1={secs[1]:.2f}\nbms-service={value}\n')
