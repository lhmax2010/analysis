import gzip
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, '.0021b')
from capture import ANSI, Recorder, PLANS

from collect_u11 import DEVICES, KEYMAP, hdmi_plan
from r1 import PIPELINE, has_pipeline_abort

BASE = Path('tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13')
KNOWN = {'app2sd-server', 'kzram', 'security-emdaemon', 'ses-usb-installer@sda1',
         'svc_db_backup', 'bootmode-graphical', 'media-analytics-service'}
USB = r"""
for d in /sys/bus/usb/devices/*; do
  test -r "$d/idVendor" && test -r "$d/idProduct" || continue
  printf 'USB|%s' "${d##*/}"
  for f in idVendor idProduct bDeviceClass busnum devpath manufacturer product; do
    printf '|'
    if test -r "$d/$f"; then tr -d '\n' < "$d/$f"; fi
  done
  printf '\n'
done
"""
CLASSES = {
    '1': r'WARNING:|BUG:|\bOops\b|Unable to handle|Kernel panic|Call trace',
    '2': r'Unknown symbol|disagrees about version|module verification failed|invalid module format|version magic',
    '3': r'kmemleak|soft lockup|hung task|rcu.*stall',
}


def collect(board):
    image = PLANS[board][0]
    r = Recorder(board, '0021e-step0-' + board)
    gates = []
    record = {'board': board, 'image': image, 'gates': gates}
    try:
        assert r.local('connect', ['sdb', 'connect', r.serial])[0] == 0, 'SDB connect failed'
        record['initial_uid'] = r.peers('peer-before')
        r.identify()
        if record['initial_uid'] != '0':
            assert r.local('root-on', r.sdb + ['root', 'on'])[0] == 0, 'SDB root failed'
        record['uid'] = r.peers('peer-after-root')
        assert record['uid'] == '0', 'SDB did not return UID 0'
        root_rc, root, _, _ = r.one('root-directory', 'ls -A /root')
        assert root_rc == 0, 'Unreadable /root'
        r.one('root-processes', "ps -ww -eo pid,uid,etimes,args | grep -E '(/root/[^ ]|/root$)'")
        assert 'lite0015' not in root.splitlines(), '/root/lite0015 already exists'
        commands = {
            'machine': "cat /proc/version /proc/uptime /etc/tizen-release; uname -v; grep -E '^(MemTotal|Hardware|Revision)' /proc/meminfo /proc/cpuinfo; grep 'System RAM' /proc/iomem; cat /proc/device-tree/model 2>/dev/null; printf '\\n'",
            'pnp': "ls -l --time-style=full-iso /home/owner/share/pnp_done && stat -c '%n|mtime=%y|ctime=%z' /home/owner/share/pnp_done",
            'app-boot-manager': 'systemctl show app-boot-manager.service -p ActiveState,SubState,MainPID,Type,Result,ExecMainPID,ExecMainCode,ExecMainStatus,NRestarts',
            'failed': 'SYSTEMD_COLORS=0 systemctl --failed --all --no-pager --no-legend',
            'modlist': 'lsmod', 'sound-cards': 'cat /proc/asound/cards',
            'home-process': "ps -ww -eo pid,etimes,args | grep -E '[n]ative-home|[n]ative_home'",
            'focus': 'aul_window get_focused_pid', 'topvwins': 'enlightenment_info -topvwins',
            'pipeline': PIPELINE,
            'benchmark-tools': "command -v vd_memps; for p in /usr/bin/irq_storm /usr/lib/bpf/irq_storm.bpf.o; do if test -e \"$p\"; then echo \"PRESENT $p\"; else echo \"ABSENT $p\"; fi; done; systemctl show bpftool.service -p LoadState,FragmentPath; ls -ld /etc/debug; ls -l /etc/debug",
            'usb': USB,
            'firewall': 'echo IPv4; /sbin/iptables -S OUTPUT; echo IPv6; /sbin/ip6tables -S OUTPUT',
            'keymap': KEYMAP, 'input-devices': DEVICES,
        }
        samples = {name: r.one(name, command, 35) for name, command in commands.items()}
        focus = re.search(r'result:\s*([1-9]\d*)\s*$', samples['focus'][1], re.M)
        if focus:
            pid = int(focus[1])
            record['focus'] = r.one('focus-cmdline', f"tr '\\000' ' ' < /proc/{pid}/cmdline; printf '\\n'")[1].strip()
        else:
            record['focus'] = None
        dmesg = r.one('dmesg-raw', 'dmesg', 35)
        assert dmesg[0] == 0, 'dmesg failed'
        dmesg_plain = ANSI.sub('', dmesg[1])
        for label, pattern in {**CLASSES, 'utopia': r'utopia|utpa2k|UtopiaOpen'}.items():
            lines = [line for line in dmesg_plain.splitlines() if re.search(pattern, line, 0 if label == '1' else re.I)]
            (r.out / ('dmesg-' + label + '.txt')).write_text(''.join(line+'\n' for line in lines))
            record['dmesg_' + label] = len(lines)
        raw = r.out / 'dmesg-raw.txt'
        with raw.with_suffix('.txt.gz').open('wb') as handle:
            with gzip.GzipFile(fileobj=handle, mode='wb', mtime=0) as compressed:
                compressed.write(raw.read_bytes())
        raw.unlink()
        r.peers('peer-final')
        record['boot_id'] = r.boot
        record['uptime_s'] = r.last_uptime

        for name in ('machine', 'pnp', 'app-boot-manager', 'modlist', 'sound-cards', 'home-process', 'topvwins', 'usb', 'firewall'):
            if samples[name][0] != 0:
                gates.append(f'{name} command returned {samples[name][0]}')
        settings = ANSI.sub('', samples['topvwins'][1]).splitlines()
        if not {'Buffer flush: on', 'Deiconify Approve: auto on'} <= set(line.strip() for line in settings):
            gates.append('Window manager setting differs or unavailable')
        marker = samples['pnp'][1]
        record['pnp'] = next((x for x in marker.splitlines() if '|mtime=' in x), None)
        app = dict(x.split('=', 1) for x in samples['app-boot-manager'][1].splitlines() if '=' in x)
        record['app_boot_manager'] = app
        if not record['pnp'] or app.get('SubState') not in {'exited', 'dead'} or app.get('ExecMainStatus') != '0' or app.get('ExecMainCode') != '1' or app.get('Result') != 'success':
            gates.append('OOBE completion not verified')
        usb = [line.split('|')[1:] for line in samples['usb'][1].splitlines() if line.startswith('USB|')]
        record['usb'] = usb
        record['logitech'] = any(vendor.lower() == '046d' or 'logitech' in (vendor_name + ' ' + product_name).lower()
                                 for path, vendor, pid, cls, bus, depth, vendor_name, product_name in usb
                                 if depth != '0')
        if not usb or any(cls.lower() == '09' and depth != '0' for path, vendor, pid, cls, bus, depth, vn, pn in usb):
            gates.append('External USB hub present, or USB inventory missing')
        if not re.search(r'(?m)^utpa2k\s', samples['modlist'][1]):
            gates.append('utpa2k not loaded')
        if not re.search(r'(?m)^\s*\d+\s+\[', samples['sound-cards'][1]):
            gates.append('No sound cards reported')
        record['home'] = [line for line in samples['home-process'][1].splitlines() if re.search(r'^\s*\d+\s+\d+\s+\S*native-home(?:[ /]|$)', line)]
        if not record['home']:
            gates.append('native-home process missing')
        record['failed'] = sorted(re.findall(r'(?m)^\s*(?:●\s+)?(\S+\.(?:service|mount|socket|target))\s+loaded\s+failed\b', ANSI.sub('', samples['failed'][1])))
        record['extra_failed'] = sorted(unit for unit in record['failed'] if unit.rsplit('.', 1)[0] not in KNOWN)
        if samples['failed'][0] != 0:
            gates.append('Failed-unit inventory unavailable')
        pipeline = samples['pipeline'][1]
        if re.search(r'(?m)^NRestarts=0\s*$', pipeline) is None or has_pipeline_abort(pipeline):
            gates.append('PipelineTV restart or abort gate, or no restart receipt')
        record['dpm'] = re.findall(r'(?m)^-A OUTPUT.*DPM-.*$', samples['firewall'][1])
        bench = samples['benchmark-tools'][1]
        if not re.search(r'(?m)^/\S*/vd_memps$', bench) or bench.startswith('PRESENT ') or '\nPRESENT ' in bench or 'LoadState=not-found' not in bench:
            gates.append('vd_memps or irq_storm/bpftool inventory does not match the guide')
        if record['dmesg_1'] or record['dmesg_2']:
            gates.append('Class 1 or class 2 kernel messages')
        key, event, name, plan = hdmi_plan(samples['keymap'][1], samples['input-devices'][1])
        (r.out / 'hdmi1-baseline.txt').write_text(plan)
        record['remote'] = [key, event, name]
        if key != 363 or not re.search(r'rc device|infrared|\bir\b', name, re.I):
            gates.append('HDMI1 remote identity not verified')
    except Exception as e:
        gates.append(str(e))
    finally:
        (r.out / 'result.json').write_text(json.dumps(record, indent=2, ensure_ascii=False)+'\n')
        print(json.dumps(record, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    collect(sys.argv[1])
