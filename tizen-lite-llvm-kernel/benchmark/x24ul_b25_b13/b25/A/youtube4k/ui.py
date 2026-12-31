"""v7.13 playback UI evidence and explicitly allowlisted remote key presses."""

import hashlib
import json
from pathlib import Path
import re
import shlex
import sys
import time
import uuid

from board import case, helpers
from collect_u11 import DEVICES, event_bytes
from sample import APP
from tv_state import SOURCE_READ

YOUTUBE = 'com.samsung.tv.cobalt-yt'
KEYS = {
    'up': ('Up', 103), 'down': ('Down', 108),
    'left': ('Left', 105), 'right': ('Right', 106),
    'ok': ('Return', 28), 'back': ('XF86Back', 1),
    'info': ('XF86Info', 188), 'pause': ('XF86AudioPause', 201),
}


def rec(board, n, label):
    folder = case(board, n)
    boot = json.loads((folder / 'ready.json').read_text())['boot_id']
    (folder / "ui").mkdir(exist_ok=True)
    return helpers.Recorder(board, f'{folder.name}/ui/{label}', boot)


def show_state(r):
    for name, cmd in {
        'focus': 'aul_window get_focused_pid; enlightenment_info -topvwins | head -27',
        'cobalt': APP,
        'source': SOURCE_READ,
    }.items():
        print(name, helpers.get(r, name, cmd, 12))


def screen(r):
    name = f'pm0021q-{uuid.uuid4().hex}.png'
    remote = '/root/' + name
    dest = r.out / 'screen.png'
    owned = False
    try:
        check = f'test "$(id -u)" = 0 && test "$(cat /proc/sys/kernel/random/boot_id)" = {r.boot}'
        helpers.get(r, 'screenshot-unoccupied', f'{check} && test ! -e {remote}', 10)
        owned = True
        helpers.get(r, 'screenshot-capture',
                    f'{check} && enlightenment_info -dump_screen -p /root/ -n {name}', 12)
        digest = None
        for n in range(6):
            raw = helpers.get(r, f'screenshot-hash-{n}', f'if test -s {remote}; then sha256sum {remote}; fi', 12)
            match = re.match(r'^([0-9a-f]{64})\s', raw)
            if match:
                digest = match[1]
                break
            time.sleep(.4)
        if digest is None:
            raise RuntimeError('Compositor screenshot file unavailable')
        if r.local('screenshot-pull', r.sdb + ['pull', remote, str(dest)], 24)[0] != 0:
            raise RuntimeError('Compositor screenshot SDB pull failed')
        if hashlib.sha256(dest.read_bytes()).hexdigest() != digest:
            raise RuntimeError('Compositor screenshot transfer hash mismatch')
        print(dest)
    finally:
        if owned:
            helpers.get(r, 'screenshot-remove',
                        f'{check} && rm -f -- {remote} && test ! -e {remote}', 10)


def keys(r, names):
    if r.peers('key-peer') != '0':
        raise RuntimeError('Input check failed')
    app = helpers.get(r, 'focus-before-key', 'aul_window get_focused_pid; ' + APP, 10)
    focus = re.search(r'(?m)^\[get_focused_pid\] result: ([1-9][0-9]*)$', app)
    if not focus or not re.search(rf'(?im)^{focus[1]}\s+\S*cobalt\S*$', app):
        raise RuntimeError('Keys require the Cobalt playback app in the foreground')
    dev = helpers.get(r, 'key-input', DEVICES, 10)
    device = re.search(r'(?m)^/sys/class/input/event1\s+(.+?)\s+KEY=([0-9a-fA-F ]+)\s*$', dev)
    if not device or not re.search(r'(?i)rc device|infrared|\bir\b', device[1]):
        raise RuntimeError('Input event1 IR recipient is unverified')
    device_name, bitmap = device.groups()
    caps = [int(word, 16) for word in reversed(bitmap.split())]
    keymap = helpers.get(r, 'key-map',
                         "enlightenment_info -keymap 2>&1 | grep -E ' +((Up|Down|Left|Right|Return|XF86Back|XF86Info|XF86AudioPause) +)'",
                         12)
    for i, name in enumerate(names, 1):
        expected, fallback = KEYS[name]
        mapped = set(re.findall(rf'(?m)^\s*(\d+)\s+{expected}\s', keymap))
        if len(mapped) != 1:
            raise RuntimeError(f'{name} does not have one verified X keycode')
        code = int(next(iter(mapped))) - 8
        word, bit = divmod(code, 32)
        if code != fallback or word >= len(caps) or not caps[word] & (1 << bit):
            raise RuntimeError(f'{name} expected evdev and IR bitmap do not agree')
        begin = f"""set -e
test "$(id -u)" = 0
test "$(getconf LONG_BIT)" = 32
test "$(cat /proc/sys/kernel/random/boot_id)" = {r.boot}
test "$(cat /sys/class/input/event1/device/name)" = {shlex.quote(device_name)}
"""
        cmd = begin + f"""printf '{event_bytes(code,1)}' > /dev/input/event1
sleep 0.2
printf '{event_bytes(code,0)}' > /dev/input/event1
echo KEY_DONE"""
        result = helpers.get(r, f'key-{i:02d}-{name}-{code}', cmd, 8)
        if result.strip() != 'KEY_DONE':
            raise RuntimeError(f'{name} press/release is unverified')
        time.sleep(.25)


if __name__ == '__main__':
    board, n, label, action, *args = sys.argv[1:]
    r = rec(board, int(n), label)
    if action == 'screen':
        screen(r)
    elif action == 'state':
        show_state(r)
    elif action == 'key':
        keys(r,args)
    else:
        raise ValueError('Unknown UI operation')
