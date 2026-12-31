"""E, F and G. Module loaded on the workstation, never installed on the board."""
import difflib
import hashlib
from pathlib import Path
import re
import time

from collect import DEFAULT, FAILED, KIT, RESTART, SDB, TEMP, USB, local, root, routes, sh

YOUTUBE = 'com.samsung.tv.cobalt-yt'
VIDEO = 'LXb3EKWsInQ'
PLAYER = r"""dlogutil -d -v threadtime -t 12000 2>/dev/null |
grep -Ei '(player|vdec|videodec|decoder|cobalt|gstreamer|gst-).*(resolution|video.?size|width|height|3840|2160|1920x1080|playing|playback)' |
grep -Eiv 'sdbd|https?://|token|cookie|authorization|account|secure_log' | cut -c1-350 | tail -80"""
COMMANDS = {'coremark': './coremark', 'dhry': 'echo 100000000 | ./dhry',
            'whet': './whet 200000', 'micro': './micro'}


def benchmarks(b):
    hashes = {line.split()[1]: line.split()[0] for line in
              (KIT/'build.txt').read_text().splitlines() if re.match('^[a-f0-9]{64} ', line)}
    b.log('E staging')
    for name in COMMANDS:
        path = Path('.0015/bin')/name
        if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[name]:
            raise ValueError('host executable '+name)
        dst = TEMP+'/'+name
        local(SDB+['push', str(path), dst])
        if b.capture('E-sha-'+name, 'sha256sum '+dst).split()[0] != hashes[name]:
            raise ValueError('device executable '+name)
        sh('chmod 700 '+dst)
    for name, command in COMMANDS.items():
        for i in range(1, 6 if name == 'micro' else 4):
            b.state()
            if b.pinned:
                b.check_network(name+str(i))
            label = 'E-'+name+str(i)
            data = b.capture(label, 'cd '+TEMP+' && '+command, 180)
            if 'Operation not permitted' in data:
                b.capture('E-denials', "dmesg | grep -F '/tmp/lite0015/' | tail -20")
                raise RuntimeError('executable rejected, stop benchmark attempts')
            required = {'coremark':'Correct operation validated', 'dhry':'Dhrystones per Second:',
                        'whet':'Double Precision Whetstones:', 'micro':'read_MB_per_s='}
            if required[name] not in data or 'ERROR!' in data:
                b.issue(label+' validation')
            b.log(label+' complete')
    sh('cd '+TEMP+' && rm -f coremark dhry whet micro cache.test smaps.gz && cd /tmp && rmdir '+TEMP)
    b.owned = False
    b.log('E complete')


def youtube(b):
    b.online('F')
    if DEFAULT not in routes():
        raise RuntimeError('F requires original route')
    b.log('F online')
    b.capture('F-dlog-before', PLAYER)
    prior = b.capture('F-before', 'ps -e -o pid,comm | grep -Ei "cobalt|youtube" || true')
    launched = False
    try:
        if prior.strip():
            b.issue('YouTube may already be running, no automatic launch')
        else:
            root(False)
            try:
                reply = b.capture('F-launch', 'app_launcher -s '+YOUTUBE, 40)
                launched = 'successfully launched pid' in reply
                if not launched:
                    b.issue('launcher success unverified')
            finally:
                root(True)
        b.log('F launcher returned')
        t0 = b.state()[1]
        if b.args.youtube == 'remote':
            b.log('Waiting up to 5 min for operator start marker '+VIDEO)
            marker = b.out/'video.start'
            deadline = time.monotonic()+300
            while not marker.exists() and time.monotonic() < deadline:
                time.sleep(.25)
            if marker.exists():
                video, boot, up = marker.read_text().split()
                if video != VIDEO or boot != b.boot or not t0 <= float(up) <= b.state()[1]:
                    raise ValueError('video marker')
                t0 = float(up)
            else:
                b.issue('no operator marker')
                if not b.args.dryrun:
                    return
                t0 = b.state()[1]
        else:
            b.issue('timing rehearsal only, no confirmed video or 2160p')
        b.save('F-start', f'{b.args.youtube} {VIDEO} reference_uptime={t0}\n')
        b.wait(t0+12)
        b.capture('F-running', 'ps -e -o pid,comm | grep -Ei "cobalt|youtube" || true')
        b.capture('F-dlog-12', PLAYER)
        for seconds in (60,120,180):
            label = 'F'+str(seconds)
            b.drop(t0+seconds, label)
            b.memory(label, seconds == 60)
            b.capture(label+'-dlog', PLAYER)
        if b.args.youtube == 'remote':
            b.issue('pending manual dlog check for continuous 2160p content')
    finally:
        if launched:
            root(False)
            try:
                b.capture('F-terminate', 'app_launcher -t '+YOUTUBE, 40)
            finally:
                root(True)
        if launched:
            time.sleep(3)
        b.capture('F-after', 'ps -e -o pid,comm | grep -Ei "cobalt|youtube" || true')
        if launched and (b.out/'F-after.txt').read_text().strip():
            b.issue('check Cobalt exit')
        b.log('F complete')


def counters(text):
    result = {}
    for block in text.strip().split('\n\n'):
        fields = dict(x.split('=', 1) for x in block.splitlines() if '=' in x)
        if 'NRestarts' in fields and 'Id' in fields:
            result[fields['Id']] = int(fields['NRestarts'])
    return result


def check(b):
    b.state()
    b.capture('G-usb', USB)
    b.capture('G-failed', FAILED)
    b.capture('G-restarts', RESTART, 60)
    b.capture('G-modules', 'lsmod')
    b.capture('G-kernel', 'cat /proc/sys/kernel/tainted /proc/uptime; dmesg | grep -Ei "out of memory:|killed process|kernel panic|BUG:|Oops:|WARNING: CPU:" | tail -30')
    b.versions('G')

    def rows(name):
        return sorted(x.rstrip() for x in (b.out/(name+'.txt')).read_text().splitlines())

    for kind in ('usb','system','user','rpm','failed'):
        src = 'before-usb' if kind == 'usb' else 'A-'+kind
        if any(line.startswith('ERROR ') for key in (src,'G-'+kind) for line in rows(key)):
            b.issue(kind+' comparison unavailable')
            b.save('G-diff-'+kind, 'Unavailable, see raw capture status.\n')
            continue
        changes = list(difflib.unified_diff(rows(src), rows('G-'+kind), src, 'G-'+kind, n=0, lineterm=''))
        b.save('G-diff-'+kind, '\n'.join(changes))
        if changes:
            b.issue(kind+' changed')
    counts = {}
    for phase in ['A','G']:
        counts[phase] = counters((b.out/(phase+'-restarts.txt')).read_text())
        if not counts[phase]:
            b.issue(phase+' restart counters absent')
    restarts = [f"{unit} {counts['A'].get(unit,0)} {counts['G'].get(unit,0)}"
                for unit in sorted(set(counts['A']) | set(counts['G']))
                if counts['A'].get(unit,0) or counts['G'].get(unit,0)]
    b.save('G-nonzero', '\n'.join(restarts))
    if restarts:
        b.issue('service restarts')
    if rows('G-failed'):
        b.issue('failed units need review')
    if not any(x.startswith('tztv_tuner_atsc ') for x in rows('G-modules')):
        b.issue('tuner absent G')
    b.log('G complete')


def finish(b):
    # PM Update 2. Do not stage or run unsigned benchmarks.
    b.log('E held pending approved signing route')
    if b.owned:
        sh('rmdir '+TEMP)
        b.owned = False
    try:
        youtube(b)
    finally:
        try:
            b.offline('G')
        except Exception as error:
            b.issue('G network '+str(error)[:180])
        check(b)
