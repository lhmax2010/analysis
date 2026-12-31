"""SDB transport, read-only board checks, and remote input for X24UL."""
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
import struct
import sys
import tempfile
import time
import types
import uuid

BENCHMARK = Path(__file__).resolve().parents[1]
KIT = BENCHMARK / 'kit_x24ul_llvm'
sys.path[:0] = [str(KIT), str(KIT / 'round'), str(BENCHMARK / 'x24ul_b25_b13/0021g-kit')]

import collect
from collect_u11 import DEVICES, KEYMAP, hdmi_plan
from r1 import PIPELINE, has_pipeline_abort
from tv_state import SOURCE_READ, is_hdmi1

# Reuse the pinned classifier with the categories from v7 Step 0.
step0 = types.ModuleType('step0')
step0.CLASSES = {
    '1': r'WARNING:|BUG:|\bOops\b|Unable to handle|Kernel panic|Call trace',
    '2': r'Unknown symbol|disagrees about version|module verification failed|invalid module format|version magic',
    '3': r'kmemleak|soft lockup|hung task|rcu.*stall',
}
sys.modules['step0'] = step0
from kernel_health import classify

APP = 'com.samsung.tv.cobalt-yt'
VIDEO_ID = 'LXb3EKWsInQ'
DEEP_LINK = f'app_launcher -s {APP} PAYLOAD "#play?v={VIDEO_ID}"'
KEYS = {'up': 103, 'down': 108, 'left': 105, 'right': 106, 'ok': 28, 'back': 1}
USB = """for path in /sys/bus/usb/devices/*; do
    test -r "$path/idVendor" || continue
    printf '%s|' "${path##*/}"
    for field in idVendor idProduct bDeviceClass; do
        printf '%s|' "$(cat "$path/$field")"
    done
    printf '\n'
done"""
KNOWN_UNITS = {'app2sd-server', 'kzram', 'security-emdaemon', 'ses-usb-installer@sda1',
               'svc_db_backup', 'bootmode-graphical', 'media-analytics-service'}


def save_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')


class Board:
    def __init__(self, serial):
        host = serial.removesuffix(':26101')
        if host not in {'192.168.108.13', '192.168.108.25', '192.168.108.26'}:
            raise ValueError('Use the assigned X24UL serial (.13, .25 or .26)')
        self.serial = host + ':26101'
        self.sdb = ['sdb', '-s', self.serial]
        collect.SDB = self.sdb
        collect.SERIAL = self.serial

    def shell(self, cmd, timeout=20):
        return collect.sh(cmd, timeout)

    def status(self):
        raw = self.shell('id -u; cat /proc/sys/kernel/random/boot_id /proc/uptime /proc/version; grep "^BUILD_ID=" /etc/tizen-release')
        uid, boot, uptime, version, build = raw.splitlines()
        if not re.fullmatch(r'[0-9a-f-]{36}', boot) or not build.startswith('BUILD_ID=T-X24ULJAKUC'):
            raise RuntimeError('X24UL identity was not verified')
        return dict(uid=int(uid), boot_id=boot, uptime_s=float(uptime.split()[0]),
                    version=version, build_id=build.removeprefix('BUILD_ID='))

    def connect(self):
        return subprocess.run(['sdb', 'connect', self.serial], capture_output=True,
                              text=True, check=True, timeout=6).stdout

    def root(self):
        return subprocess.run(self.sdb+['root', 'on'], capture_output=True,
                              text=True, check=True, timeout=15).stdout

    def peer(self):
        raw = self.shell("netstat -nt | grep ':26101 ' || true")
        peers = [line for line in raw.splitlines() if 'ESTABLISHED' in line]
        target = re.escape(self.serial)
        if len(peers) != 1 or not re.search(rf'{target}\s+192\.168\.107\.10:\d+\s+ESTABLISHED', peers[0]):
            raise RuntimeError('Expected the sole SDB peer from workstation 192.168.107.10')
        return raw

    def check_boot(self, boot_id):
        state = self.status()
        if state['uid'] or state['boot_id'] != boot_id:
            raise RuntimeError('Boot changed or SDB UID is not 0')
        return state

    def kernel(self, out, label, whole=False):
        raw = re.sub(r'\x1b\[[0-9;]*m', '', self.shell('dmesg', 22))
        result = classify(raw)
        category2 = result['other']['2']
        exempt = [line for line in category2 if re.search('hid_samsung: Unknown symbol', line)]
        result['other']['2'] = [line for line in category2 if line not in exempt]
        if exempt:
            result['hid'].extend({'lines': [line]} for line in exempt)
        failed = not result['first_s'] or any(result['other'].values())
        if whole or failed:
            (out/f'{label}-dmesg.txt.gz').write_bytes(gzip.compress(raw.encode(), mtime=0))
            save_json(out/f'{label}-kernel-health.json', result)
        decoder = [line for line in raw.splitlines() if
                   re.search(r'\[SOC_CODEC_VDEC\].*VIDEOINFO.*Resolution:\d+x\d+', line)]
        (out/f'{label}-decoder.txt').write_text(''.join(line+'\n' for line in decoder))
        if failed:
            raise RuntimeError(f'{label}: blocking kernel diagnostic or missing dmesg')

    def health(self, out, usb):
        checks = {
            'modules': 'lsmod',
            'cards': 'cat /proc/asound/cards',
            'home': "ps -ww -eo pid,etimes,comm | grep '[n]ative-home'",
            'failed': 'SYSTEMD_COLORS=0 systemctl --failed --no-pager --no-legend',
            'pipeline': PIPELINE,
            'usb': USB,
            'setup': "stat -c '%n|%y' /home/owner/share/pnp_done && systemctl show app-boot-manager.service -p SubState,Result,ExecMainStatus",
            'network': '/sbin/ip -4 route; /sbin/iptables -S OUTPUT; /sbin/ip6tables -S OUTPUT',
        }
        data = {name: self.shell(cmd) for name, cmd in checks.items()}
        for name, raw in data.items():
            (out/f'{name}.txt').write_text(raw)
        if sorted(data['usb'].splitlines()) != sorted(usb.splitlines()):
            raise RuntimeError('USB inventory changed from the pre-reboot baseline')
        if not re.search(r'(?m)^utpa2k\s', data['modules']) or not re.search(r'(?m)^\s*\d+\s+\[', data['cards']):
            raise RuntimeError('utpa2k or ALSA card missing')
        if not data['home'].strip():
            raise RuntimeError('Home process missing')
        if 'NRestarts=0' not in data['pipeline'].splitlines() or has_pipeline_abort(data['pipeline']):
            raise RuntimeError('PipelineTV restart or abort')
        setup = set(data['setup'].splitlines())
        if not {'Result=success', 'ExecMainStatus=0'} <= setup or not {'SubState=exited','SubState=dead'} & setup:
            raise RuntimeError('Setup wizard completion unverified')
        if re.search(r'--sport 26101|! -d 192\.168\.108\.0/24|-A OUTPUT -o eth0 -j DROP', data['network']):
            raise RuntimeError('Measurement isolation rules are active')
        failed = set(re.findall(r'(?m)^\s*(?:●\s+)?(\S+?)\.service\s+loaded\s+failed', data['failed']))
        if failed - KNOWN_UNITS:
            raise RuntimeError(f'Unrecognized failed units: {sorted(failed-KNOWN_UNITS)}')
        self.kernel(out, 'health', whole=True)

    def uptime_anchor(self):
        before = time.monotonic()
        now = float(self.shell('cat /proc/uptime').split()[0])
        return now, (before + time.monotonic()) / 2

    def wait_until(self, target):
        now, midpoint = self.uptime_anchor()
        time.sleep(max(0, target - now + midpoint - time.monotonic()))

    def press(self, run, boot, names, target=None):
        command = ('cat /sys/class/input/event1/device/name /sys/class/input/event1/device/capabilities/key; '
                   'cat /proc/sys/kernel/random/boot_id; id -u')
        hdmi = names == ['hdmi']
        if not hdmi:
            command += ("; p=$(aul_window get_focused_pid | awk '/result:/ {print $NF}'); "
                        'cat "/proc/$p/comm"')
        device, bitmap, active_boot, uid, *foreground = self.shell(command).splitlines()
        if device != 'wt61p807 rc device' or active_boot != boot or uid != '0':
            raise RuntimeError('Remote event1, boot or UID changed')
        if hdmi:
            code, event, _, proof = hdmi_plan(self.shell(KEYMAP), self.shell(DEVICES))
            if (code, event) != (363, 'event1'):
                raise RuntimeError('HDMI1 key/device mismatch')
            (run/'hdmi-keymap.txt').write_text(proof)
            codes = [code]
        else:
            if not foreground or not foreground[0].lower().startswith('cobalt'):
                raise RuntimeError('Cobalt is not the focused application')
            codes = [KEYS[name] for name in names]
        caps = [int(word, 16) for word in reversed(bitmap.split())]
        for code in codes:
            word, bit = divmod(code, 32)
            if word >= len(caps) or not caps[word] & (1 << bit):
                raise RuntimeError(f'event1 does not support evdev {code}')
        lines = [
            'set -e', 'test "$(id -u)" = 0', 'test "$(getconf LONG_BIT)" = 32',
            f'test "$(cat /proc/sys/kernel/random/boot_id)" = {boot}',
            'test "$(cat /sys/class/input/event1/device/name)" = "wt61p807 rc device"',
        ]
        if target is not None:
            lines += ['read -r now idle < /proc/uptime',
                      f"""delay=$(awk -v now="$now" -v target={target:.2f} 'BEGIN {{print target-now}}')""",
                      """awk -v d="$delay" 'BEGIN {exit !(d >= 0 && d < 8)}'""",
                      'sleep "$delay"']
        lines += ['echo PRESS; cat /proc/uptime']
        for code in codes:
            for value, pause in ((1, '0.12'), (0, '0.23')):
                binary = struct.pack('<iiHHi', 0, 0, 1, code, value) + bytes(16)
                escaped = ''.join(f'\\{byte:03o}' for byte in binary)
                lines += [f"printf '{escaped}' > /dev/input/event1", f'sleep {pause}']
        lines += ['echo DONE; cat /proc/uptime']
        raw = self.shell('\n'.join(lines), 25)
        press, done = [float(line.split()[0]) for line in raw.splitlines()[1::2]]
        with (run/'key-actions.txt').open('a') as handle:
            print(boot, f'{press:.2f}', f'{done:.2f}', names, codes, file=handle)
        print(f'event1 {names} {codes} {press:.2f} / {done:.2f}', flush=True)
        return press

    def screenshot(self, out, boot):
        self.check_boot(boot)
        token = uuid.uuid4().hex
        name = f'x24ul-youtube-{token}.png'
        remote = '/root/' + name
        directory = Path(tempfile.mkdtemp(prefix='x24ul-youtube-'))
        path = directory/'screen.png'
        owned = False
        try:
            self.shell(f'test ! -e {remote}')
            owned = True
            self.shell(f'enlightenment_info -dump_screen -p /root/ -n {name}')
            for _ in range(12):
                digest = self.shell(f'if test -s {remote}; then sha256sum {remote}; fi').strip()
                if digest:
                    break
                time.sleep(.3)
            else:
                raise RuntimeError('Compositor screenshot unavailable')
            subprocess.run(self.sdb+['pull', remote, str(path)], capture_output=True, check=True, timeout=22)
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
            if actual != digest.split()[0]:
                raise RuntimeError('Screenshot checksum mismatch')
            with (out/'screen-checks.txt').open('a') as handle:
                print(boot, f'{self.status()["uptime_s"]:.2f}', actual, file=handle)
            with (out/'temporary-screens.txt').open('a') as handle:
                print(path, file=handle)
            return path
        except Exception:
            path.unlink(missing_ok=True)
            directory.rmdir()
            raise
        finally:
            if owned:
                self.shell(f'rm -f -- {remote}')
