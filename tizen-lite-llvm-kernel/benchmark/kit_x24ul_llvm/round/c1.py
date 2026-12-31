"""Optional read-only receipts for Update 11."""

import subprocess

from collect import sh


ZRAM = r"""
found=no
for device in /sys/block/zram*; do
    [ -d "$device" ] || continue
    found=yes
    name=${device##*/}
    if data=$(cat "$device/mm_stat" 2>&1); then
        printf '%s\t%s\n' "$name" "$data"
    else
        printf 'unverified: %s mm_stat: %s\n' "$name" "$data"
    fi
done
if [ "$found" = no ]; then printf 'unverified: no zram devices\n'; fi
"""
MEMORY_FALLBACK = r"""
line=$(grep -rH -m1 'Memory:' /var/log 2>/dev/null | head -n 1)
printf '%s\n' "${line:-unverified}"
"""
UPTIME = r"""read -r uptime rest < /proc/uptime && printf 'uptime_s=%s\n' "$uptime" """


def read_optional(run, label, command, timeout=3):
    """Save command output and status without entering the collector's issue list."""
    try:
        data = sh(command + '\nrc=$?\nprintf "\\nexit_code=%s\\n" "$rc"', timeout)
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        data = f'unverified: {error}\nexit_code=unverified\n'
    run.save(label, data)
    return data


def memory_line(run):
    # A-early-kernel already runs dmesg | grep -m1 'Memory:'.
    source = run.out / 'A-early-kernel.txt'
    try:
        early = source.read_text()
    except OSError:
        early = ''
    found = next((line for line in early.splitlines() if 'Memory:' in line), '')
    if found and not early.startswith('ERROR '):
        run.save('A-kernel-memory-line', f'source=dmesg ({source.name})\n{found}\n')
        return
    read_optional(run, 'A-kernel-memory-line', MEMORY_FALLBACK)


def memory_counters(run, label):
    read_optional(run, label + '-vmstat', UPTIME + '\ncat /proc/vmstat')
    read_optional(run, label + '-zram', UPTIME + '\n' + ZRAM)


def after_smaps(run):
    read_optional(run, 'C600-zram-after-smaps', UPTIME + '\n' + ZRAM)


def b_sample(run, label):
    memory_counters(run, label)
    if label == 'B600':
        run.save(label + '-lsmod', 'reference=B-modules.txt\n')
    else:
        read_optional(run, label + '-lsmod', 'lsmod')


def systemd_analyze(run):
    read_optional(run, 'D-systemd-analyze', 'timeout 10 systemd-analyze', 13)
