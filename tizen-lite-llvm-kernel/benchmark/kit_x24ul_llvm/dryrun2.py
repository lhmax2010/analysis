"""0015b only. Invoke once after reviewing DRYRUN2-20261222.3/TEST.md."""
from argparse import Namespace
from pathlib import Path
import subprocess as sp
import time
from collect import Boot, FAILED, RESTART, SERIAL, USB, sh, local, root
from update2 import Isolation, MODE, MEMORY, JOURNAL, MANAGER, UNITS, PING, timing, properties
from finish import PLAYER, YOUTUBE, check

BUILD = 'T-KSU2EJAKUC-0101-PERF-202612220925'


def reboot(b):
    old, _, before = b.state()
    b.save('before',before)
    if 'Int32: 1' not in sh(MODE):
        raise ValueError('unexpected SDK mode')
    root(True)
    b.capture('before-usb',USB)
    b.log('one reboot '+old)
    try:
        sh('/usr/sbin/reboot',3)
    except (RuntimeError,sp.TimeoutExpired):
        b.log('reboot transport closed or timed out')
    deadline = time.monotonic()+160
    while time.monotonic() < deadline:
        time.sleep(1)
        try:
            local(['sdb','connect',SERIAL],3)
            bid,up,data = b.state()
            if bid != old:
                break
        except (RuntimeError,sp.TimeoutExpired):
            continue
    else:
        raise TimeoutError('new boot not observed')
    b.boot = bid
    b.save('A-id',data)
    b.log(f'new boot {bid} uptime={up}')
    if sh('id -u').strip() != '0':
        root(True)
    b.capture('A-earliest',MEMORY)
    b.capture('A-iomem','id -u; cat /proc/iomem')
    b.capture('A-journal',JOURNAL)
    b.capture('A-mode',MODE)
    b.capture('A-net','/sbin/ip -4 route; /sbin/ip -6 route show default')
    b.capture('A-outside-before',PING)


def deep_link(b):
    manifest = '/usr/share/packages/com.samsung.tv.cobalt.xml'
    b.capture('F-manifest', "sed -n '/<ui-application appid=\"com.samsung.tv.cobalt-yt\"/,/<\\/ui-application>/p' "+manifest+
              " | grep -Ei 'ui-application|app-control|uri|operation|scheme|launch|youtube|payload' | head -30")
    b.capture('F-before-dlog',PLAYER)
    if b.capture('F-before','ps -e -o pid,comm | grep -Ei "cobalt|youtube" || true').strip():
        b.issue('preexisting Cobalt process')
        return
    launched = False
    try:
        root(False)
        try:
            data = b.capture('F-launch','app_launcher -s '+YOUTUBE+' PAYLOAD "#play?v=LXb3EKWsInQ"',40)
            launched = 'successfully launched pid' in data
        finally:
            root(True)
        t = b.state()[1]
        b.log('F PAYLOAD returned '+str(t))
        for seconds in (3,10,20,35,55,75):
            b.wait(t+seconds)
            b.capture('F-player-'+str(seconds),PLAYER)
            b.capture('F-process-'+str(seconds),'cat /proc/uptime; ps -e -o pid,comm | grep -Ei "cobalt|youtube" || true')
    finally:
        if launched:
            root(False)
            try:
                b.capture('F-terminate','app_launcher -t '+YOUTUBE,40)
            finally:
                root(True)
            time.sleep(4)
        b.capture('F-after','ps -e -o pid,comm | grep -Ei "cobalt|youtube" || true')


def run(b):
    reboot(b)
    fw = Isolation(b)
    try:
        supported = fw.apply('A-fw')
        b.capture('A-kernel','cat /proc/version /proc/sys/kernel/tainted; grep tztv_tuner /proc/modules || true')
        b.capture('A-usb',USB)
        b.capture('A-failed',FAILED)
        b.versions('A')
        b.capture('A-restarts',RESTART,70)
        b.log('A complete')
        for target in (60,90,120,150,180,210):
            if b.state()[1] < target:
                b.wait(target)
            data = b.capture('D-manager',MANAGER)
            if int(properties(data).get('FinishTimestampMonotonic','0')) > 0:
                break
        b.log('D manager collected')
        b.capture('D-units',UNITS,120)
        b.capture('D-list','systemctl list-units --all --plain --no-pager --no-legend | awk \'{print $1}\'',60)
        try:
            b.log(b.save('D-summary',timing(b.out,b.out)).strip())
        except Exception as exc:
            b.issue('unit parse '+str(exc))
        if supported:
            fw.record('end')
    finally:
        if fw.added:
            fw.restore()
    b.capture('F-outside',PING)
    deep_link(b)
    try:
        if supported:
            fw.apply('G-fw')
        check(b)
        b.capture('G-mode',MODE)
    finally:
        if fw.added:
            fw.restore()
    b.capture('G-net','/sbin/ip -4 route; /sbin/ip -6 route show default')
    b.save('G-id',b.state()[2])


if __name__ == '__main__':
    b = Boot(Namespace(build=BUILD, out='.0015b/boot',dryrun=True))
    b.state()
    try:
        run(b)
    finally:
        b.cleanup()
