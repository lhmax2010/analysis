"""Update 11 measured-boot entry point using the pinned 0015 collector."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
import json
from pathlib import Path
import re
import shlex
import struct
import subprocess
import time

import collect as c
import collect_u7 as u7
from fixed_state import Proc, p1, p2
from r1 import RAM, g
from r1e import run_bench
from tv_state import BMS_READ, SOURCE_READ, is_hdmi1, read_state

BASE_SHA256 = '227991854f3be1b284f603153359c0bff9f69e4e3a1164710bc40bb34d35e452'
KEYMAP = "enlightenment_info -keymap 2>&1 | grep -E 'XF86DiscretHDMI1|XF86DiscretSourceTV'"
DEVICES = ('for d in /sys/class/input/event*; do '
           'echo "$d" "$(cat "$d/device/name")" KEY=$(cat "$d/device/capabilities/key"); done')
SIM_DIR = '/zone/securezone/rootfs/usr/apps/sim'


def system_ram(text):
    return sorted(re.findall(r'(?m)^\s*([0-9a-f]+-[0-9a-f]+)\s*:\s*System RAM\s*$', text))


def check_system_ram(run, reference):
    read = (gzip.decompress(reference.read_bytes()).decode() if reference.suffix == '.gz'
            else reference.read_text())
    expected = system_ram(read)
    actual = system_ram((run.out / 'A-iomem.txt').read_text())
    passed = bool(expected and expected == actual)
    run.save('A-System-RAM', f'expected={",".join(expected)}\nactual={",".join(actual)}\n'
             f'reference={reference}\nresult={"PASS" if passed else "FAIL"}\n')
    if not passed:
        raise RuntimeError('System RAM gate failed')


def check_sim_sections(run):
    receipt = probe(run, 'A-sim-runtime', f"""set -e
id -u
awk '$1=="sim" {{print; found=1}} END {{exit !found}}' /proc/modules
ls -a /sys/module/sim/sections 2>&1 || true
for f in {SIM_DIR}/sim_*.ko; do
    if test -r "$f"; then printf 'SIM_FILE|%s\\n' "$f"; fi
done
""")
    paths = re.findall(r'(?m)^SIM_FILE\|(' + SIM_DIR + r'/sim_(?:debug|perf|release)\.ko)$', receipt)
    if not paths:
        raise RuntimeError('sim exidx gate unverified: no readable module payload')
    if 'sim_perf.ko' not in {Path(path).name for path in paths}:
        raise RuntimeError('sim exidx gate unverified: PERF payload unreadable')
    for remote in paths:
        name = Path(remote).stem
        path = run.out / (name + '.ko')
        command = c.SDB + ['pull', remote, str(path)]
        try:
            run.save('A-' + name + '-transfer', '$ ' + shlex.join(command) + '\n' + c.local(command, 15))
            table = subprocess.run(['readelf', '-SW', str(path)], check=True,
                                   capture_output=True, text=True, timeout=5).stdout
            run.save('A-' + name + '-sections', table)
            run.save('A-' + name + '-sha256', hashlib.sha256(path.read_bytes()).hexdigest() + '\n')
        finally:
            path.unlink(missing_ok=True)
        if re.search(r'(?m)^\s*\[\s*\d+\]\s+\.ARM\.exidx(?:\.|\s)', table):
            raise RuntimeError(f'sim exidx gate failed: {name} has .ARM.exidx')
        if 'section headers' not in table:
            raise RuntimeError(f'sim exidx gate unverified: {name} section table unavailable')
    if re.search(r'(?m)^\.ARM\.exidx(?:\.|$)', receipt):
        raise RuntimeError('sim exidx gate failed: loaded sim exposes .ARM.exidx')
    run.state()
    run.save('A-sim-verdict', 'PASS: no .ARM.exidx in readable SIM payloads including sim_perf.ko.\n')


def hdmi_plan(keymap, devices):
    keys = re.findall(r'(?m)^\s*(\d+)\s+XF86DiscretHDMI1\s', keymap)
    if len(keys) != 1:
        raise ValueError('HDMI1 key is missing or ambiguous')
    xkey = int(keys[0])
    code = xkey - 8
    if not 0 < code <= 0x2ff:
        raise ValueError('HDMI1 evdev code is outside the key range')
    index, bit = divmod(code, 32)
    mask = 1 << bit
    supported, checks = [], []
    for line in devices.splitlines():
        match = re.fullmatch(r'/sys/class/input/(event\d+)\s*(.*?)\s+KEY=([0-9a-fA-F ]+)', line.strip())
        if not match:
            continue
        event, name, bitmap = match.groups()
        words = [int(word, 16) for word in reversed(bitmap.split())]
        if any(word > 0xffffffff for word in words):
            raise ValueError('Input capability bitmap is not in 32-bit words')
        word = words[index] if index < len(words) else 0
        yes = bool(word & mask)
        if yes:
            supported.append((event, name))
        checks.append(f'{event} {name} word[{index}]=0x{word:08x} mask=0x{mask:08x} supported={yes}')
    infrared = [row for row in supported if re.search(r'rc device|infrared|\bir\b', row[1], re.I)]
    candidates = infrared or supported
    if len(candidates) != 1:
        raise ValueError('Unable to choose a unique compatible remote device')
    event, name = candidates[0]
    receipt = [f'X keycode={xkey}; evdev={code}; device=/dev/input/{event}; name={name}', *checks]
    return code, event, name, '\n'.join(receipt) + '\n'


def event_bytes(code, value):
    # Two time words, EV_KEY, code, value, then a zeroed EV_SYN.
    raw = struct.pack('<IIHHi', 0, 0, 1, code, value) + bytes(16)
    return ''.join('\\' + format(byte, '03o') for byte in raw)


def hdmi_command(boot, code, event, name):
    node = '/dev/input/' + event
    return f"""set -e
test "$(id -u)" = 0
test "$(getconf LONG_BIT)" = 32
test "$(cat /proc/sys/kernel/random/boot_id)" = {shlex.quote(boot)}
test "$(cat /sys/class/input/{event}/device/name)" = {shlex.quote(name)}
test -c {node}
read up idle </proc/uptime
printf 'INJECTION_UPTIME|%s\\n' "$up"
awk -v up="$up" 'BEGIN {{exit !(up >= 0 && up < 200)}}'
printf '{event_bytes(code, 1)}' > {node}
sleep 0.2
printf '{event_bytes(code, 0)}' > {node}
printf 'HDMI1_PRESS_RELEASE|done\\n'"""


def probe(run, name, command, timeout=12):
    run.save(name + '-command', '$ ' + shlex.join(c.SDB + ['shell', command]) + '\n')
    result = c.sh(command, timeout)
    run.save(name, result)
    return result


def bms_rate(first, last, boot):
    if any(f'BOOT|{boot}' not in raw.splitlines() for raw in (first, last)):
        raise ValueError('A CPU probe changed boot')
    secs = [float(re.search(r'(?m)^UPTIME\|([\d.]+)', raw)[1]) for raw in (first, last)]
    hz = [int(re.search(r'(?m)^HZ\|(\d+)', raw)[1]) for raw in (first, last)]
    if secs[1] - secs[0] < 9.8 or hz[0] != hz[1] or hz[1] < 1:
        raise ValueError('A CPU probe clocks are inconsistent')
    before, after = [{(p.pid, p.start): p.ticks for p in
                      (Proc.parse(line[5:]) for line in raw.splitlines() if line.startswith('STAT|'))}
                     for raw in (first, last)]
    if before.keys() == after.keys() and all(after[p] >= before[p] for p in before):
        delta = sum(after[p] - before[p] for p in before)
        value = f'{100 * delta / hz[1] / (secs[1] - secs[0]):.3f}%'
        if not before:
            value += ' (absent at endpoints)'
    else:
        value = 'unverified (PID or counter changed)'
    return f't0={secs[0]:.2f} t1={secs[1]:.2f}\nbms-service={value}\n'


def select_hdmi1(run):
    km = probe(run, 'A-HDMI1-keymap', KEYMAP)
    dev = probe(run, 'A-HDMI1-devices', DEVICES)
    code, event, name, plan = hdmi_plan(km, dev)
    run.save('A-HDMI1-bitmap', plan)
    # Reserve the attempt before sending bytes. A failed transport is never replayed.
    with (run.out/'A-HDMI1-once.txt').open('x') as marker:
        marker.write(run.boot + '\n')
    result = probe(run, 'A-HDMI1-injection', hdmi_command(run.boot, code, event, name))
    m = re.search(r'(?m)^INJECTION_UPTIME\|([\d.]+)$', result)
    if not m or not 0 <= float(m[1]) < 200 or 'HDMI1_PRESS_RELEASE|done' not in result.splitlines():
        raise RuntimeError('HDMI1 press/release is unverified or late')
    run.log(f'HDMI1 press and release at uptime {m[1]} s on /dev/input/{event}')
    run.save('A-HDMI1-waits', '$ sleep 15\n$ sleep 10  # between A bms-service reads\n')
    time.sleep(15)
    started = time.monotonic()
    first = probe(run, 'A-bms-t0', BMS_READ, 8)
    read_state(run, 'A')
    time.sleep(max(0, 10 - (time.monotonic() - started)))
    last = probe(run, 'A-bms-t1', BMS_READ, 8)
    run.save('A-bms', bms_rate(first, last, run.boot))
    verification = probe(run, 'A-HDMI1-before-C', SOURCE_READ + '\n')
    _, uptime, _ = run.state()
    run.save('A-HDMI1-before-C-clock', f'boot_id={run.boot}\nuptime_s={uptime:.2f}\n')
    if not is_hdmi1(verification) or uptime >= 233:
        raise RuntimeError('HDMI1 was not verified before C at uptime 233 s')


def measure(run):
    run.reboot()
    if run.args.r3_iomem:
        check_system_ram(run, run.args.r3_iomem)
    if run.args.check_sim:
        check_sim_sections(run)
    run.identity()
    first_p1 = p1(run, 'A', enforce=False, require_fault_free=False, journal=True)
    select_hdmi1(run)
    with ThreadPoolExecutor(max_workers=1) as pool:
        run.memory_cpu = pool.submit(p2, run, 'B', 540, read_state, False)
        try:
            run.idle()
        finally:
            run.memory_cpu.cancel()
    second_p1 = p1(run, 'E', enforce=False, require_fault_free=False)
    second_p2 = p2(run, 'E', observe_tv=read_state, enforce=False)
    first_p2 = run.memory_cpu.result()
    rates = [first_p2[1], second_p2[1]]
    bms_ok = all(rate is not None and rate <= 10 for rate in rates)
    status = 'PASS: no bms-service CPU above 10% observed' if bms_ok else 'INVALID: bms-service above 10% or unverified'
    run.save('R3-stream-gate', status + '\n' + f'B={rates[0]} E={rates[1]}\n')
    if not all((first_p1, second_p1, first_p2[0], second_p2[0], bms_ok)):
        g(run)
        raise RuntimeError('P1 or P2 failed; E skipped')
    if run.state()[1] + 600 >= 2700:
        raise RuntimeError('insufficient time to finish E by uptime 45 min')
    run_bench(run)
    if (run.out/'E-stop.txt').exists():
        raise RuntimeError('E stopped; see the benchmark and security receipts')
    if run.state()[1] >= 2700:
        raise RuntimeError('A–E exceeded 45 min')
    g(run)
    if any(not u7.review_only(run, issue) for issue in run.issues):
        raise RuntimeError('G or collector checks flagged this boot; see issues.txt')
    run.save('F-status', 'No attended playback confirmation on this boot.\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--serial', required=True)
    ap.add_argument('--expected-build', required=True)
    ap.add_argument('--expected-memtotal', type=int, choices=(RAM, 807924), default=RAM)
    ap.add_argument('--r3-iomem', type=Path, help='Same-board R3 iomem receipt for the first new-image boot')
    ap.add_argument('--check-sim', action='store_true', help='Read the module section tables in the first .25 PERF boot')
    ap.add_argument('--output-dir', type=Path, default=Path('.r3/u11'))
    ap.add_argument('--bin-dir', type=Path, default=Path('.0015/bin'))
    args = ap.parse_args()
    if args.check_sim and (args.serial != '192.168.108.25:26101' or args.expected_memtotal != 807924):
        ap.error('--check-sim is authorized only for the .25 LLVM PERF boot')
    actual_sha = hashlib.sha256(Path(u7.__file__).read_bytes()).hexdigest()
    if actual_sha != BASE_SHA256:
        raise RuntimeError('The base collector SHA-256 does not match Update 11')
    u7.connect(args)
    folder = args.output_dir / args.serial.replace(':', '_') / args.build
    folder.mkdir(parents=True, exist_ok=True)
    attempts = sorted(folder.glob('attempt-*'))
    if len(attempts) >= 5 or sum((p/'completed.txt').exists() for p in attempts) >= 3:
        raise RuntimeError('Stop: reached five attempts or three valid timed boots for this image')
    counts = folder/'counts.json'
    count_text = json.dumps(u7.COUNTS, sort_keys=True) + '\n'
    if counts.exists() and counts.read_text() != count_text:
        raise RuntimeError('Unexpected fixed count receipt')
    counts.write_text(count_text)
    args.counts = str(counts)
    args.out = str(folder / f'attempt-{len(attempts)+1:02d}')
    args.image = args.build
    args.group = str(folder)
    args.peers = [args.board]
    args.tuner_hash = ()
    args.ready_userguide = False
    args.ready_hdmi1 = True
    run = u7.FixedStateRun(args)
    run.save('before-operator', 'Update 11 authorizes one HDMI1 press/release at the end of A on this measured boot.\n')
    run.save('before-collector', f'collect_u7.py SHA-256 {actual_sha}\n')
    try:
        measure(run)
    except Exception as error:
        run.issue(str(error))
        raise
    finally:
        if run.boot:
            run.cleanup()
    if not all(u7.review_only(run, issue) for issue in run.issues):
        raise RuntimeError('postflight or cleanup flagged the boot')
    run.save('completed', 'Update 11 A–E and G valid. HDMI1 verified before C.\n')


if __name__ == '__main__':
    main()
