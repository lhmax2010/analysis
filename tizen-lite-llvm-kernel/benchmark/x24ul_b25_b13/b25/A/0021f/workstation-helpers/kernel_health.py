"""Match the two v7.4 exceptions without suppressing other kernel messages."""
import re

from step0 import CLASSES

TIME = re.compile(r'^\[\s*(\d+\.\d+)\]\s*(.*)$')
HID = 'hid_samsung: Unknown symbol hid_is_usb (err -2)'
SDB = re.compile(r"Pid:\d+, Tid:\d+, comm: sdbd-user\[\d+\] exec_start\[[\d.]+\] received SIGKILL in 'D' state")
FRAME = re.compile(r"(?:\[<[0-9a-f]+>\].*|\s*r\d+:[0-9a-f].*|Exception stack.*)")


def classify(text):
    parsed = []
    for line in text.splitlines():
        match = TIME.match(line.strip())
        if match:
            parsed.append((match[1], match[2].rstrip(), line))
    accepted = set()
    hid = []
    sdb = []
    for i, (uptime, message, raw) in enumerate(parsed):
        if message == HID:
            hid.append({'uptime_s': uptime, 'lines': [raw]})
            accepted.add(i)
        if not SDB.fullmatch(message) or i + 1 >= len(parsed):
            continue
        trace_time, trace, trace_raw = parsed[i + 1]
        if trace != 'Call trace:' or not 0 <= float(trace_time) - float(uptime) < .1:
            continue
        stack = []
        for frame_time, frame, frame_raw in parsed[i + 2:]:
            if float(frame_time) - float(uptime) >= .1 or not FRAME.fullmatch(frame):
                break
            stack.append((frame, frame_raw))
        if any(re.search(r'(?<!\w)ptmx_open(?:[+) ]|$)', frame) for frame, _ in stack):
            accepted.update((i, i + 1))
            sdb.append({'uptime_s': uptime, 'trace_uptime_s': trace_time,
                        'lines': [raw, trace_raw, *(raw for _, raw in stack)]})
    classes = {name: [] for name in CLASSES}
    for i, (_, message, raw) in enumerate(parsed):
        if i not in accepted:
            for name, pattern in CLASSES.items():
                if re.search(pattern, message, 0 if name == '1' else re.I):
                    classes[name].append(raw)
    return {'first_s': parsed[0][0] if parsed else None,
            'last_s': parsed[-1][0] if parsed else None,
            'hid': hid, 'sdb': sdb, 'other': classes}
