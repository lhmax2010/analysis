#!/usr/bin/env python3
"""Operator-assisted YouTube UI, with automated playback timing and samples."""
import argparse
from datetime import datetime, timezone
import fcntl
import gzip
import json
from pathlib import Path
import re
import subprocess
import sys
import time

from board import APP, Board, DEEP_LINK, KEYS, SOURCE_READ, USB, VIDEO_ID, is_hdmi1, save_json

STATE = Path.home()/'.local/state/x24ul-youtube'
SCRIPT = Path(__file__).with_name('sample.sh').read_text()
DELAY = 240.0
SAMPLES = tuple(range(30, 301, 30))


def read_json(path):
    return json.loads(path.read_text())


def prepare(board, output):
    output.mkdir(parents=True)
    pre = output/'prepare'
    pre.mkdir()
    (pre/'connection.txt').write_text(board.connect())
    init = board.status()
    save_json(pre/'before.json', init)
    if init['uid']:
        (pre/'root-on.txt').write_text(board.root())
    board.check_boot(init['boot_id'])
    (pre/'peer.txt').write_text(board.peer())
    usb = board.shell(USB)
    (pre/'usb-before.txt').write_text(usb)
    try:
        subprocess.run(board.sdb+['shell', '/usr/sbin/reboot'], capture_output=True, timeout=8)
    except subprocess.TimeoutExpired:
        # A disconnected transport can outlive the reboot command. Verify a new boot below.
        pass
    end = time.monotonic()+150
    while time.monotonic() < end:
        try:
            board.connect()
            after = board.status()
        except (RuntimeError, subprocess.SubprocessError):
            time.sleep(3)
            continue
        if after['boot_id'] == init['boot_id']:
            time.sleep(3)
            continue
        break
    else:
        raise RuntimeError('New boot was not observed on this serial')
    if any(init[key] != after[key] for key in ('build_id','version')):
        raise RuntimeError('Image identity changed at reboot')
    if after['uid']:
        (pre/'root-after-reboot.txt').write_text(board.root())
    boot = after['boot_id']
    board.check_boot(boot)
    (pre/'peer-after-reboot.txt').write_text(board.peer())
    board.kernel(pre, 'early', whole=True)
    while (remaining := 600-board.check_boot(boot)['uptime_s']) > 0:
        time.sleep(min(remaining, 25))
    board.health(pre, usb)
    save_json(pre/'ready.json', dict(board.check_boot(boot), serial=board.serial,
                                clock_ticks=int(board.shell('getconf CLK_TCK').strip())))
    print(f'Health passed. Run directory {output}', flush=True)


def sample(board, run, boot, seconds):
    raw = board.shell(f'set -e\ntest "$(cat /proc/sys/kernel/random/boot_id)" = {boot}\n'+SCRIPT, 20)
    (run/f'T{seconds:03d}-sample.txt.gz').write_bytes(gzip.compress(raw.encode(), mtime=0))
    if not raw.startswith(f'BOOT\n{boot}\n'):
        raise RuntimeError('Sample boot ID changed')
    names = ('CPU_TIME','DROP_START','DROP_END','END')
    times = [float(re.search(rf'(?m)^{name}\n(\d+(?:\.\d+)?)', raw)[1]) for name in names]
    if times != sorted(times) or not re.search(r'(?m)^MemAvailable:\s+\d+ kB$', raw):
        raise RuntimeError('Sample clocks or memory malformed')
    if not re.search(r'(?m)^\s*TOTAL:.*\n\s*[0-9,]+\s+[0-9,]+\s+[0-9,]+\s+[0-9,]+', raw):
        raise RuntimeError('vd_memps TOTAL PSS missing')
    if seconds and not re.search(r'(?m)^Pss:\s+\d+ kB$', raw):
        raise RuntimeError('Cobalt smaps_rollup PSS missing')
    start, drop_start, drop_end, end = times
    print(f'T{seconds:03d} CPU={start:.2f} drop={drop_end-drop_start:.2f}s end={end:.2f}', flush=True)
    return dict(cpu_uptime_s=start, drop_start_uptime_s=drop_start,
                drop_end_uptime_s=drop_end, end_uptime_s=end)


def baseline(board, output, boot):
    run = output/'run-01'
    run.mkdir()
    before = board.shell(SOURCE_READ)
    (run/'source-before.txt').write_text(before)
    hdmi = board.press(run, boot, ['hdmi'])
    deadline = time.monotonic()+15
    while not is_hdmi1(source := board.shell(SOURCE_READ)):
        if time.monotonic() >= deadline:
            raise RuntimeError('HDMI1 could not be verified')
        time.sleep(.4)
    confirmed = board.check_boot(boot)['uptime_s']
    (run/'source-confirmed.txt').write_text(source)
    board.wait_until(confirmed+60)
    source = board.shell(SOURCE_READ)
    (run/'source-T0.txt').write_text(source)
    if not is_hdmi1(source):
        raise RuntimeError('Source left HDMI1 before T0')
    usb = (output/'prepare/usb-before.txt').read_text()
    if sorted(board.shell(USB).splitlines()) != sorted(usb.splitlines()):
        raise RuntimeError('USB inventory changed before T0')
    t0 = sample(board, run, boot, 0)
    save_json(run/'baseline.json', dict(boot_id=boot, hdmi_key_uptime_s=hdmi,
                                      hdmi_confirmed_uptime_s=confirmed, planned_t0_to_playback_s=DELAY, sample=t0))
    receipt = board.shell(DEEP_LINK)
    (run/'deep-link.txt').write_text(receipt)
    if 'successfully launched' not in receipt:
        raise RuntimeError('Deep link was not acknowledged')
    print(f'Seek-confirm the target video at board uptime {t0["cpu_uptime_s"]+DELAY:.2f} s', flush=True)


def playback(board, run, boot):
    timing_path = run/'playback-timing.json'
    if timing_path.exists():
        raise RuntimeError('Playback was already started in this run')
    t0 = read_json(run/'baseline.json')['sample']['cpu_uptime_s']
    planned = t0+DELAY
    if board.check_boot(boot)['uptime_s'] > planned-3.0:
        raise RuntimeError('Missed fixed start. Keep this run as a trial and prepare a fresh run.')
    board.wait_until(planned-3.0)
    begin = board.press(run, boot, ['ok'], target=planned)
    timing = dict(play_command_uptime_s=begin, t0_to_play_command_s=round(begin-t0, 3),
                  time_utc=datetime.now(timezone.utc).isoformat(), samples=[])
    save_json(timing_path, timing)
    for seconds in SAMPLES:
        board.wait_until(begin+seconds)
        data = sample(board, run, boot, seconds)
        timing['samples'].append(dict(target_s=seconds, **data))
        save_json(timing_path, timing)
        if seconds == 300:
            board.press(run, boot, ['down'])
            time.sleep(.65)
            timing['pause_uptime_s'] = board.press(run, boot, ['ok'])
            save_json(timing_path, timing)
        board.kernel(run, f'T{seconds:03d}')
    print('Sampling finished. Verify the Pause state and open Stats for nerds.', flush=True)


def cleanup_screens(run):
    journal = run/'temporary-screens.txt'
    if not journal.is_file():
        return
    for line in journal.read_text().splitlines():
        path = Path(line)
        if path.name == 'screen.png' and path.parent.name.startswith('x24ul-youtube-'):
            path.unlink(missing_ok=True)
            if path.parent.exists():
                path.parent.rmdir()
    journal.unlink()


def exit_app(board, run, boot):
    board.check_boot(boot)
    (run/'exit-command.txt').write_text(board.shell(f'app_launcher -t {APP}'))
    deadline = time.monotonic()+35
    while time.monotonic() < deadline:
        raw = board.shell(SOURCE_READ + '\naul_window get_focused_pid; ps -e -o pid,comm')
        rows = raw.splitlines()
        players = [line for line in rows if re.search(r'(?i)^\s*\d+\s+cobalt', line)]
        home = [line for line in rows if re.search(r'(?i)^\s*\d+\s+\S*native-home', line)]
        focus = re.search(r'(?m)result:\s*([1-9]\d*)$', raw)
        focused_home = focus and any(line.split()[0] == focus[1] for line in home)
        if not players and (is_hdmi1(raw) or focused_home):
            proof = '\n'.join(line for line in rows if 'SOURCE' in line or 'focused_pid' in line or 'result:' in line)
            (run/'post-exit.txt').write_text(proof+'\n'+'\n'.join(home)+'\n')
            board.check_boot(boot)
            return
        time.sleep(1)
    raise RuntimeError('Cobalt still running or return to HDMI1/Home unverified')


def record_stats(run, args):
    timing = read_json(run/'playback-timing.json')
    if len(timing['samples']) != len(SAMPLES) or not timing.get('pause_uptime_s'):
        raise RuntimeError('T300 and the post-sample pause must finish first')
    if args.video_id != VIDEO_ID or not 0 <= args.dropped <= args.frames or args.frames <= 0:
        raise ValueError('Wrong video or invalid frame counts')
    if not re.fullmatch(r'\d+x\d+(?:@\d+(?:\.\d+)?)?', args.current):
        raise ValueError('Current must look like 3840x2160@60')
    if not re.fullmatch(r'[0-5]:[0-5][0-9]', args.position):
        raise ValueError('Position must be the player timestamp, for example 5:02')
    resolutions = {}
    for seconds in SAMPLES:
        text = (run/f'T{seconds:03d}-decoder.txt').read_text()
        matches = re.findall(r'Resolution:(\d+x\d+)', text)
        resolutions[f'T{seconds:03d}'] = matches[-1] if matches else None
    save_json(run/'stats.json', dict(video_id=args.video_id, current=args.current, dropped_frames=args.dropped,
                                    total_frames=args.frames, paused_position=args.position,
                                    last_decoder_resolution_by_sample=resolutions))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--serial', required=True)
    sub = parser.add_subparsers(dest='action', required=True)
    for action in ('status','prepare','baseline','playback','screen','clean-screens','exit','report'):
        sub.add_parser(action)
    keys = sub.add_parser('key')
    keys.add_argument('keys', nargs='+', choices=tuple(KEYS))
    stats = sub.add_parser('record-stats')
    stats.add_argument('--video-id', required=True)
    stats.add_argument('--current', required=True)
    stats.add_argument('--dropped', required=True, type=int)
    stats.add_argument('--frames', required=True, type=int)
    stats.add_argument('--position', required=True)
    args = parser.parse_args()
    board = Board(args.serial)
    if args.action == 'status':
        board.connect()
        print(json.dumps(board.status(), indent=2))
        return
    folder = STATE/board.serial.replace(':','_')
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    with (folder/'lock').open('a') as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError('Another YouTube operation is active on this serial') from None
        latest = folder/'latest'
        if args.action == 'prepare':
            suffix = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S.%fZ')
            output = folder/suffix
            latest.write_text(suffix+'\n')
            prepare(board, output)
            return
        output = folder/latest.read_text().strip()
        run = output/'run-01'
        if args.action == 'clean-screens':
            cleanup_screens(run)
            return
        ready = read_json(output/'prepare/ready.json')
        if args.action == 'report':
            from report import render
            render(output, ready['build_id'], ready['clock_ticks'], ready['serial'])
            print(output/'REPORT.md')
            return
        boot = ready['boot_id']
        if args.action == 'baseline':
            baseline(board, output, boot)
            return
        if not (run/'baseline.json').exists() or (run/'post-exit.txt').exists():
            raise RuntimeError('UI operations require an active YouTube run')
        if args.action == 'key':
            board.press(run, boot, args.keys)
        elif args.action == 'screen':
            print(board.screenshot(run, boot))
        elif args.action == 'playback':
            playback(board, run, boot)
        elif args.action == 'record-stats':
            record_stats(run, args)
        elif args.action == 'exit':
            try:
                exit_app(board, run, boot)
            finally:
                cleanup_screens(run)
        print(f'Run directory {output}')


if __name__ == '__main__':
    try:
        main()
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
        sys.exit(str(error))
