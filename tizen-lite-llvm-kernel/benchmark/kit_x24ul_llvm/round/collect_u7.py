"""One Update 7 attempt or one attended playback capture on the current boot."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import ipaddress
import json
from pathlib import Path
import re
import subprocess
import sys

import collect as c
from fixed_state import Proc, p1, p2
from r1 import Run, DEV, g, has_pipeline_abort
from r1e import run_bench
from tv_state import SOURCE_READ, is_hdmi1, measure_a, read_state

COUNTS = {'coremark': 56000, 'dhry': 33190000, 'whet': 144300}
REVIEW = {'failed unit list changed', 'service restart counters increased; review G-nonzero'}


def review_only(run, issue):
    if issue in REVIEW:
        return True
    timing = re.fullmatch(r'([CB])(\d+) timing', issue)
    if not (run.args.ready_userguide or getattr(run.args, "ready_hdmi1", False)) or not timing:
        return False
    phase, label = timing[1], timing[0].split()[0]
    clock = run.out / (label + '-clock.txt')
    if not clock.is_file():
        return False
    try:
        before, after = (float(line.split()[0]) for line in clock.read_text().splitlines())
    except (IndexError, ValueError):
        return False
    start, end = (233, 594) if phase == 'C' else (600, 900)
    return start <= after <= end and after - before >= 4.95


class FixedStateRun(Run):
    def validate_board(self, detail):
        # Keep the established KantSU2e hardware gate. X24UL has its own board profile.
        self.kantsu2e = 'kantsu2e' in detail.lower()
        if self.args.board in ('25', '26'):
            super().validate_board(detail)
        elif not re.search(r'MemTotal:\s+[1-9]\d* kB', detail):
            raise RuntimeError('platform MemTotal unavailable')

    def validate_tuner(self, mods, front, tuner, pipeline):
        if any(data.startswith('ERROR ') for data in (mods, front, tuner, pipeline)):
            raise RuntimeError('A tuner or service status could not be sampled')
        if self.kantsu2e:
            super().validate_tuner(mods, front, tuner, pipeline)
        elif has_pipeline_abort(pipeline):
            raise RuntimeError('PipelineTV abort on the current boot')

    def snapshot(self, label, want_vd=None):
        if label == 'B600':
            self.memory_cpu.result()
        super().snapshot(label, want_vd)


def measure(run):
    run.reboot()
    run.identity()
    r3 = run.args.ready_userguide or run.args.ready_hdmi1
    if r3:
        measure_a(run, Proc.parse)
    first_p1 = p1(run, 'A', enforce=not r3)
    observer = read_state if r3 else None
    with ThreadPoolExecutor(max_workers=1) as pool:
        run.memory_cpu = pool.submit(p2, run, 'B', 540, observer, not r3)
        try:
            run.idle()
        finally:
            # Cancel if still queued. On transport loss, wait for the read-only probe to exit.
            run.memory_cpu.cancel()
    second_p1 = p1(run, 'E', enforce=not r3)
    second_p2 = p2(run, 'E', observe_tv=observer, enforce=not r3)
    if r3:
        first_p2 = run.memory_cpu.result()
        rates = [first_p2[1], second_p2[1]]
        high = any(rate is not None and rate > 10 for rate in rates)
        if high:
            outcome = 'STOP' if run.args.first_r3_gate else 'INVALID'
            status = outcome + ': bms-service exceeded 10% of one core'
        elif None in rates:
            outcome = 'HOLD' if run.args.first_r3_gate else 'INVALID'
            status = outcome + ': bms-service CPU is unverified'
        else:
            status = 'PASS: no bms-service CPU above 10% observed'
        run.save('R3-stream-gate', status + '\n' + f'B={rates[0]} E={rates[1]}\n')
        if high or None in rates or not all((first_p1, second_p1, first_p2[0], second_p2[0])):
            g(run)
            if high or None in rates:
                raise RuntimeError(status)
            raise RuntimeError('P1 or P2 failed; E skipped')
    # Never begin a suite that could extend past A–E's 45-minute deadline.
    if run.state()[1] + 600 >= 2700:
        raise RuntimeError('insufficient time to finish E by uptime 45 min')
    run_bench(run)
    if (run.out/'E-stop.txt').exists():
        raise RuntimeError('E stopped; see the benchmark and security receipts')
    if run.state()[1] >= 2700:
        raise RuntimeError('A–E exceeded 45 min')
    g(run)
    if any(not review_only(run, issue) for issue in run.issues):
        raise RuntimeError('G or collector checks flagged this boot; see issues.txt')
    run.save('F-status', 'Pending operator playback confirmation on this boot.\n')
    run.log('F pending: cue LXb3EKWsInQ and wait for operator playback confirmation')


def connect(args):
    address, sep, port = args.serial.partition(':')
    address = ipaddress.IPv4Address(address)
    if not sep or port != '26101' or address not in ipaddress.ip_network('192.168.108.0/24'):
        raise ValueError('Use the board IPv4 SDB serial on the reviewed TV lab subnet, port 26101')
    args.board = str(address).split('.')[-1]
    c.SERIAL = args.serial
    c.SDB = ['sdb', '-s', c.SERIAL]
    c.local(['sdb', 'connect', c.SERIAL], 15)
    raw = c.sh(c.ID)
    matches = re.findall(r'(?m)^BUILD_ID=(\S+)$', raw)
    if len(matches) != 1:
        raise RuntimeError('BUILD_ID could not be pinned')
    build = matches[0]
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*', build):
        raise RuntimeError('Unexpected BUILD_ID format')
    if args.expected_build is not None and args.expected_build != build:
        raise RuntimeError(f'Expected {args.expected_build}, found {build}')
    args.build = build
    mode = c.sh('buxton2ctl get system db/sdk/develop/mode').strip()
    if mode not in {DEV, '[system] db/sdk/develop/mode = ' + DEV}:
        raise RuntimeError('Board is not in the expected SDK developer mode')
    return raw.splitlines()[0], float(raw.splitlines()[1].split()[0])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--serial', required=True)
    stage = parser.add_mutually_exclusive_group(required=True)
    stage.add_argument('--ready-no-signal', action='store_true', help='Owner confirmed OOBE and matching no-signal input')
    stage.add_argument('--ready-userguide', action='store_true', help='Owner opened UserGuide before R3 and left source unchanged')
    stage.add_argument('--ready-hdmi1', action='store_true', help='HDMI1 passed the approved unmeasured persistence check')
    stage.add_argument('--playing', action='store_true', help='Owner confirmed playback at 2160p on the current boot')
    parser.add_argument('--output-dir', type=Path, default=Path('.r2/u7'))
    parser.add_argument('--bin-dir', type=Path, default=Path('.0015/bin'))
    parser.add_argument('--expected-build', help='Require this BUILD_ID before issuing a reboot')
    args = parser.parse_args()
    boot, uptime = connect(args)
    folder = args.output_dir / args.serial.replace(':', '_') / args.build
    args.tuner_hash = ()
    args.image = args.build
    args.peers = [args.board]
    args.group = str(folder)
    if args.playing:
        if uptime >= 3600:
            raise RuntimeError('F skipped: playback confirmation arrived at or after uptime 60 min')
        candidates = [p for p in folder.glob('attempt-*')
                      if (p/'completed.txt').exists() and
                      (p/'A-id.txt').read_text().splitlines()[0] == boot]
        if len(candidates) != 1:
            raise RuntimeError('Current boot does not match exactly one valid timed capture')
        src = candidates[0]
        result = subprocess.run([sys.executable, '-B', str(Path(__file__).with_name('attended-f.py')),
                                 args.serial, args.build, boot, str(src/'playback'), str(src)], check=False)
        if result.returncode:
            raise RuntimeError('Attended F failed; inspect the playback receipts')
        return
    folder.mkdir(parents=True, exist_ok=True)
    attempts = sorted(folder.glob('attempt-*'))
    if len(attempts) >= 5 or sum((p/'completed.txt').exists() for p in attempts) >= 3:
        raise RuntimeError('Stop: reached five attempts or three valid timed boots for this image')
    if args.ready_hdmi1 and not is_hdmi1(c.sh(SOURCE_READ)):
        raise RuntimeError('Board is not verified on HDMI1 before reboot')
    if args.ready_userguide or args.ready_hdmi1:
        args.first_r3_gate = not any((prior/'R3-stream-gate.txt').exists() for prior in attempts)
        for prior in attempts:
            receipt = prior/'R3-stream-gate.txt'
            if receipt.exists() and receipt.read_text().startswith(('STOP', 'HOLD')):
                raise RuntimeError(f'Update 8b stream gate has stopped this board: {receipt}')
    counts = folder/'counts.json'
    count_text = json.dumps(COUNTS, sort_keys=True) + '\n'
    if counts.exists() and counts.read_text() != count_text:
        raise RuntimeError('Unexpected fixed count receipt')
    counts.write_text(count_text)
    args.counts = str(counts)
    args.out = str(folder / f'attempt-{len(attempts)+1:02d}')
    run = FixedStateRun(args)
    if args.ready_hdmi1:
        run.save('before-operator', 'HDMI1 was verified on the unmeasured warm reboot. No app or source actions during the measurement cohort.\n')
    elif args.ready_userguide:
        run.save('before-operator', 'Operator opened UserGuide before R3. Subsequent foreground state is observed without app or source actions.\n')
    else:
        run.save('before-operator', 'Operator confirmed initial setup and the unchanged no-signal input.\n')
    passed = False
    try:
        measure(run)
        passed = True
    except Exception as error:
        run.issue(str(error))
        raise
    finally:
        if run.boot:
            run.cleanup()
    if passed and all(review_only(run, issue) for issue in run.issues):
        run.save('completed', 'A, P1, C, P2, B, D, P1, P2, E and G complete. F is attended separately.\n')


if __name__ == '__main__':
    main()
