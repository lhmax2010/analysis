"""Identify v7.5 record-only SIGKILL diagnostics without swallowing faults."""
import re

from step0 import CLASSES

TIME = re.compile(r'^\[\s*(\d+\.\d+)\]\s*(.*)$')
HID = 'hid_samsung: Unknown symbol hid_is_usb (err -2)'
KILLED_D = re.compile(r"Pid:(\d+), Tid:(\d+), comm: (.+?)\[(\d+)\] exec_start\[([\d.]+)\] received SIGKILL in 'D' state")
FRAME = re.compile(r"\[<[0-9a-f]+>\].*")
STACK = re.compile(r"(?:r\d+:[0-9a-f].*|Exception stack.*)")


def classify(text):
    parsed = []
    for line in text.splitlines():
        match = TIME.match(line.strip())
        if match:
            parsed.append((match[1],match[2].rstrip(),line))
    accepted = set()
    hid, kills = [], []
    for i,(uptime,message,raw) in enumerate(parsed):
        if message == HID:
            hid.append({'uptime_s':uptime,'lines':[raw]})
            accepted.add(i)
        match = KILLED_D.fullmatch(message)
        if not match:
            continue
        pid, tid, process, _, exec_start = match.groups()
        event = {'uptime_s':uptime,'process':process,'pid':int(pid),'tid':int(tid),
                 'exec_start_s':exec_start,'frames':[],'lines':[raw]}
        kills.append(event)
        if i+1>=len(parsed) or parsed[i+1][1]!='Call trace:':
            continue
        trace_time, _, trace_raw = parsed[i+1]
        accepted.add(i+1)
        event['trace_uptime_s'] = trace_time
        event['lines'].append(trace_raw)
        for _, frame, frame_raw in parsed[i+2:]:
            if FRAME.fullmatch(frame):
                event['frames'].append(frame_raw)
                event['lines'].append(frame_raw)
            elif not STACK.fullmatch(frame):
                break
            if len(event['frames']) == 8:
                break
    classes = {kind:[] for kind in CLASSES}
    for i,(_,message,raw) in enumerate(parsed):
        if i not in accepted:
            for kind,pattern in CLASSES.items():
                if re.search(pattern,message,0 if kind=='1' else re.I):
                    classes[kind].append(raw)
    return {'first_s':parsed[0][0] if parsed else None,
            'last_s':parsed[-1][0] if parsed else None,
            'hid':hid,'d_sigkill':kills,'other':classes}
