"""Attended v7.9 YouTube measurement preparation and capture."""
import gzip
import json
from pathlib import Path
import re
import sys
import time

sys.path.append('.0021g')
from workflow import helpers, sdb_context
from kernel_health import classify
from capture import ANSI, now
from r1 import PIPELINE, has_pipeline_abort

WORK=Path('.0021k')
helpers.capture.WORK=WORK


def save(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')


def case(board, n):
    image=helpers.PLANS[board][0]
    return WORK/f'{board}-{image}-run{n}'


def usb_baseline(board):
    path=(helpers.BASE/'b25/USB-BASELINE-v7.7/usb.txt' if board=='25'
          else helpers.BASE/'b13/D/step0/reconnected/usb.txt')
    return path.read_text()


def previous(board,n):
    if n>1:
        return json.loads((case(board,n-1)/'ready.json').read_text())['boot_id']
    image=helpers.PLANS[board][0]
    p=helpers.BASE/f'b{board}'/image/'0021i'/f'cohort-{board}.json'
    return json.loads(p.read_text())['attempts'][-1]['boot_id']


def checkpoint(r,label):
    raw=helpers.get(r,label+'-dmesg','dmesg',35)
    p=r.out/(label+'-dmesg.txt')
    (r.out/(label+'-dmesg.txt.gz')).write_bytes(gzip.compress(p.read_bytes(),mtime=0))
    p.unlink()
    health=classify(ANSI.sub('',raw))
    save(r.out/(label+'-compat.json'),health)
    if not health['first_s'] or any(health['other'].values()):
        raise RuntimeError(f'{label}: unexpected kernel health messages or empty dmesg')


def network(r,label):
    raw=helpers.get(r,label,"/sbin/ip -4 route; /sbin/iptables -S OUTPUT; /sbin/ip6tables -S OUTPUT")
    if re.search(r'--sport 26101|! -d 192\.168\.108\.0/24|-A OUTPUT -o eth0 -j DROP',raw):
        raise RuntimeError('Measurement isolation rule remains installed')


def health(r,label):
    r.identify()
    helpers.usb_check(r,usb_baseline(r.board))
    network(r,label+'-network')
    loaded=helpers.get(r,label+'-modules','lsmod')
    if not re.search(r'(?m)^utpa2k\s',loaded):
        raise RuntimeError('utpa2k missing')
    cards=helpers.get(r,label+'-cards','cat /proc/asound/cards')
    if not re.search(r'(?m)^\s*\d+\s+\[',cards):
        raise RuntimeError('No sound card reported')
    home=helpers.get(r,label+'-home','ps -ww -eo pid,etimes,args | grep "[n]ative-home"')
    if not home.strip():
        raise RuntimeError('native-home missing')
    pipeline=helpers.get(r,label+'-pipeline',PIPELINE)
    if 'NRestarts=0' not in pipeline.splitlines() or has_pipeline_abort(pipeline):
        raise RuntimeError('PipelineTV restart or abort')
    failed=helpers.get(r,label+'-failed','SYSTEMD_COLORS=0 systemctl --failed --no-legend --no-pager')
    gate=helpers.get(r,label+'-oobe',"""
test -e /home/owner/share/pnp_done &&
stat -c '%n|%y' /home/owner/share/pnp_done &&
systemctl show app-boot-manager.service -p SubState,Result,ExecMainCode,ExecMainStatus
""")
    fields = set(gate.splitlines())
    if not {'Result=success', 'ExecMainCode=1', 'ExecMainStatus=0'} <= fields or not (
        {'SubState=exited','SubState=dead'} & fields
    ):
        raise RuntimeError('OOBE exit unverified')
    checkpoint(r,label)
    return failed


def prepare(board,n):
    folder=case(board,n)
    folder.mkdir()
    r=helpers.Recorder(board,folder.name+'/prepare',previous(board,n))
    try:
        if r.local('connect',['sdb','connect',r.serial],12)[0]!=0 or r.peers('pre-peer')!='0':
            raise RuntimeError('Pre-reboot SDB or root unavailable')
        r.identify()
        helpers.usb_check(r,usb_baseline(board))
        network(r,'pre-network')
        old=r.boot
        r.one('warm-reboot','/usr/sbin/reboot',5)
        r.boot=None
        helpers.after_reboot(r,old)
        checkpoint(r,'early')
        seconds=float(r.last_uptime)
        time.sleep(max(0,600-seconds))
        health(r,'T0-health')
        save(folder/'ready.json',dict(board=board,run=n,boot_id=r.boot,old_boot_id=old,
                 health_uptime_s=r.last_uptime,workstation_time=now(),status='ready for baseline'))
        print(f'.{board} run {n} ready, boot {r.boot} uptime {r.last_uptime}',flush=True)
    except Exception as exc:
        save(folder/'stop.json',dict(board=board,run=n,boot_id=r.boot,exception=str(exc)))
        raise


if __name__=='__main__':
    prepare(sys.argv[1],int(sys.argv[2]))
