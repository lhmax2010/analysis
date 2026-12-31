"""Run one authorized boot from the analysis checkout. Read PROTOCOL.md first."""
import argparse
import base64
import gzip
import hashlib
from pathlib import Path
import re
import subprocess as sp
import tempfile
import time

SERIAL = '192.168.108.26:26101'
SDB = ['sdb', '-s', SERIAL]
DEFAULT = 'default via 192.168.108.1 dev eth0'
TEMP = '/tmp/lite0015'
KIT = Path(__file__).resolve().parent
USB = r"""grep ' /opt/media/USBDriveA1 ' /proc/mounts >/dev/null &&
find /opt/media/USBDriveA1 -maxdepth 1 -type f \( -iname '*core*' -o -iname '*exception*' -o -iname '*dump*' -o -iname '*crash*' \) -exec stat -c '%Y %s %n' {} +"""
ROLLUP = r"""awk 'BEGIN {
 for (i=1;i<ARGC;i++) {
  p=ARGV[i]; c=p"/comm"; r=p"/smaps_rollup"
  if ((getline name < c)<=0) {close(c);continue}
  close(c); a=b=d=e="-"
  while ((getline < r)>0) {
   if ($1=="Pss:") a=$2
   if ($1=="Pss_File:") b=$2
   if ($1=="Pss_Anon:") d=$2
   if ($1=="Swap:") e=$2
  }
  close(r); print p"|"name"|"a"|"b"|"d"|"e
 }
 exit
}' /proc/[0-9]*"""
MEM = 'cat /proc/meminfo; cat /proc/swaps; cat /sys/block/zram0/mm_stat'
ID = 'cat /proc/sys/kernel/random/boot_id /proc/uptime /etc/tizen-release'
RESTART = "systemctl show '*.service' -p Id -p NRestarts --no-pager"
FAILED = 'systemctl --failed --no-pager --no-legend'


def local(argv, timeout=20):
    p = sp.run(argv, stdout=sp.PIPE, stderr=sp.STDOUT, timeout=timeout)
    text = p.stdout.decode(errors='replace').replace('\r', '')
    if p.returncode:
        raise RuntimeError((argv[:3], text[:240]))
    return text


SHELL_LIMIT_BYTES = 900
SHELL_REPLY = ' | gzip -1 | base64 -w 0'
PUSH_DIR = '/root/lite0015-sdb.'


def shell_request(payload):
    """Choose an inline request only if it fits the SDB service budget."""
    enc = base64.b64encode(payload).decode('ascii')
    plain = 'printf %s '+enc+' | base64 -d | sh'+SHELL_REPLY
    if len(plain.encode()) <= SHELL_LIMIT_BYTES:
        return plain
    enc = base64.b64encode(gzip.compress(payload, mtime=0)).decode('ascii')
    packed = 'printf %s '+enc+' | base64 -d | gzip -dc | sh'+SHELL_REPLY
    return packed if len(packed.encode()) <= SHELL_LIMIT_BYTES else None


def push_shell(payload, timeout):
    """Run the original stdin script from a private, per-call kit directory."""
    target = sh('umask 077; mktemp -d '+PUSH_DIR+'XXXXXXXX', timeout).strip()
    if not re.fullmatch(re.escape(PUSH_DIR)+r'[A-Za-z0-9]{8}', target):
        raise RuntimeError('Unexpected SDB script staging directory')
    remote = target+'/request.sh'
    try:
        with tempfile.TemporaryDirectory(prefix='.lite0015-sdb-', dir=Path.cwd()) as work:
            script = Path(work)/'request.sh'
            script.write_bytes(payload)
            local(SDB+['push', str(script), remote], timeout)
            return local(SDB+['shell', 'sh < '+remote+SHELL_REPLY], timeout)
    finally:
        sh('rm -f -- '+remote+' && rmdir -- '+target, timeout)


def sh(cmd, timeout=20):
    payload = ('(\n'+cmd+'\n) 2>&1; r=$?; echo; echo STATUS=$r').encode()
    request = shell_request(payload)
    reply = push_shell(payload, timeout) if request is None else local(SDB+['shell', request], timeout)
    try:
        decoded = gzip.decompress(base64.b64decode(reply.strip(), validate=True)).decode(errors='replace')
    except Exception as error:
        raise RuntimeError((cmd[:60], reply[:120])) from error
    body, sep, rc = decoded.rpartition('\nSTATUS=')
    if not sep or rc.strip() != '0':
        raise RuntimeError((cmd[:80], decoded[-360:]))
    return body


def root(enabled):
    local(SDB+['root', 'on' if enabled else 'off'])
    if sh('id -u').strip() != ('0' if enabled else '5001'):
        raise RuntimeError('SDB UID mismatch')


def routes():
    return sorted(x.strip() for x in sh('/sbin/ip -4 route show table main').splitlines())


class Boot:
    def __init__(self, args):
        self.args = args
        self.out = Path(args.out)
        self.out.mkdir(parents=True)
        self.start = time.monotonic()
        self.pinned = self.owned = False
        self.boot = ''
        self.firewall = None
        self.isolation_supported = None
        self.issues = []

    def log(self, text):
        line = f'{time.monotonic()-self.start:.2f} {text}'
        print(line, flush=True)
        with (self.out/'timeline.log').open('a') as f:
            print(line, file=f)

    def issue(self, text):
        self.issues.append(text)
        self.log('INVALID '+text)

    def save(self, name, data):
        (self.out/(name+'.txt')).write_text(data)
        return data

    def capture(self, name, cmd, timeout=25):
        try:
            return self.save(name, sh(cmd, timeout))
        except Exception as err:
            self.issue(name+' '+str(err)[:220])
            return self.save(name, 'ERROR '+str(err)+'\n')

    def state(self):
        data = sh(ID, 5)
        bid, up = data.splitlines()[:2]
        if not re.fullmatch('[0-9a-f-]{36}', bid) or 'BUILD_ID='+self.args.build not in data.splitlines():
            raise ValueError(data)
        if self.boot and self.boot != bid:
            raise ValueError('boot changed')
        return bid, float(up.split()[0]), data

    def offline(self, label):
        from update2 import Isolation
        if self.isolation_supported is False:
            return
        self.firewall = Isolation(self)
        self.pinned = self.firewall.apply(label+'-fw')
        self.isolation_supported = self.pinned
        if self.pinned:
            self.expected_chains = self.firewall.chains()

    def check_network(self, label):
        if self.pinned and self.firewall.chains() != self.expected_chains:
            self.issue('OUTPUT changed '+label)
            raise RuntimeError('isolation needs review')

    def online(self, label):
        if self.firewall and self.firewall.added:
            self.firewall.restore()
        self.pinned = False

    def versions(self, prefix):
        for name, sub in [('system',''), ('user','user/5001/')]:
            self.capture(prefix+'-'+name, 'sqlite3 -readonly /opt/dbspace/'+sub+
                         ".pkgmgr_parser.db 'select package,package_version,package_update,installed_time from package_info order by package'")
        self.capture(prefix+'-rpm', r"rpm -qa --qf '%{NAME}|%{EPOCH}|%{VERSION}|%{RELEASE}|%{ARCH}|%{INSTALLTIME}\n'", 60)

    def begin(self):
        old, _, before = self.state()
        self.save('before', before)
        root(True)
        self.capture('before-usb', USB)
        self.log('TEST reboot '+old)
        try:
            sh('/usr/sbin/reboot', 8)
        except Exception as err:
            self.log('reboot transport '+str(err)[:100])
        deadline = time.monotonic()+170
        while time.monotonic() < deadline:
            time.sleep(2)
            try:
                local(['sdb','connect',SERIAL], 5)
                bid, up, data = self.state()
                if bid != old:
                    break
            except (RuntimeError, sp.TimeoutExpired):
                continue
        else:
            raise TimeoutError('reconnect')
        self.boot = bid
        self.save('A-id', data)
        self.log(f'A {bid} up={up}')
        if sh('id -u').strip() != '0':
            root(True)
        from update2 import MEMORY, JOURNAL, MODE
        self.capture('A-earliest', MEMORY)
        self.capture('A-iomem', 'id -u; cat /proc/iomem')
        self.capture('A-journal', JOURNAL)
        if 'Int32: 1' not in self.capture('A-mode', MODE):
            raise RuntimeError('SDK developer-mode mismatch')
        self.offline('A')
        self.identity()

    def identity(self):
        self.capture('A-kernel', "cat /proc/version /proc/sys/kernel/tainted; dmesg | grep -m1 'Memory:' || echo RING_LINE_MISSING; getconf CLK_TCK; od -An -w8 -tu4 /proc/self/auxv | awk '$1==17'")
        self.capture('A-failed', FAILED)
        self.capture('A-frontends', 'ls /dev/dvb/adapter*/frontend* || echo NO_FRONTEND')
        mods = self.capture('A-modules', 'lsmod')
        self.capture('A-usb', USB)
        self.capture('A-restarts', RESTART, 60)
        self.versions('A')
        if not re.search(r'(?m)^tztv_tuner_atsc\s', mods):
            self.issue('tztv_tuner_atsc missing at A')
            if not self.args.dryrun:
                raise RuntimeError('tuner prerequisite')
        self.log('A complete')

    def wait(self, target):
        while True:
            try:
                up = self.state()[1]
            except (RuntimeError, sp.TimeoutExpired):
                local(['sdb','connect',SERIAL], 5)
                up = self.state()[1]
            delay = target-up
            if delay < .03:
                return up
            time.sleep(min(15, delay))
            if self.pinned and delay > 7:
                self.check_network(str(up))

    def drop(self, target, label):
        self.wait(target-5)
        data = sh('cat /proc/uptime; echo 3 > /proc/sys/vm/drop_caches && sleep 5 && cat /proc/uptime')
        start, end = [float(x.split()[0]) for x in data.splitlines()]
        self.save(label+'-clock', data)
        self.log(f'{label} target={target:.2f} drop={start} sample={end}')
        if abs(end-target) > 1 or end-start < 4.95:
            self.issue(label+' timing')

    def memory(self, label, verbose):
        self.capture(label+'-mem', MEM)
        self.capture(label+'-vd', 'vd_memps')
        if label.startswith('B'):
            self.capture(label+'-vm', 'cat /proc/sys/kernel/random/boot_id /proc/uptime; head -3 /proc/vmallocinfo')
        if verbose:
            self.capture(label+'-verbose', 'vd_memps -v')

    def idle(self):
        for t in sorted([*range(233,594,30),360]):
            label = 'C'+str(t)
            self.drop(t, label)
            if t == 360:
                self.capture('C360-verbose', 'vd_memps -v')
                self.capture('C360-ps', 'ps -e -o pid,comm')
            else:
                self.capture(label+'-mem', MEM)
                self.capture(label+'-pss', ROLLUP)
        sh('mkdir -m 700 '+TEMP)
        self.owned = True
        for t in range(600,841,60):
            label = 'B'+str(t)
            self.drop(t, label)
            self.memory(label, t == 600)
            if t == 600:
                self.full()
                self.capture('B-modules', 'lsmod')
                self.capture('B-vmalloc', "grep -Ei 'module|\\[[^]]+\\]' /proc/vmallocinfo")
                self.capture('B-slab', 'cat /proc/slabinfo')
        self.log('B complete')
        from update2 import MANAGER, UNITS, timing
        self.capture('D-manager', MANAGER)
        self.capture('D-units', UNITS, 120)
        self.capture('D-list', "systemctl list-units --all --plain --no-pager --no-legend | awk '{print $1}'", 60)
        self.save('D-summary', timing(self.out, self.out))
        self.log('D complete')

    def full(self):
        path = TEMP+'/smaps.gz'
        f = self.out/'C600-smaps.gz'
        try:
            sh('(for p in /proc/[0-9]*; do echo "$p"; cat "$p/smaps"; done) 2>/dev/null | gzip -1 > '+path, 45)
            digest = sh('sha256sum '+path).split()[0]
            local(SDB+['pull', path, str(f)], 45)
            if hashlib.sha256(f.read_bytes()).hexdigest() != digest:
                raise ValueError('smaps hash')
            raw = gzip.decompress(f.read_bytes())
            self.save('C600-info', f'{digest} {f.name}\nbytes={len(raw)} Pss_rows={raw.count(b"Pss:")}\n')
            self.log('C600 pulled '+digest)
        except Exception as err:
            self.issue('full smaps '+str(err)[:160])
        finally:
            sh('rm -f '+path)

    def cleanup(self):
        try:
            if sh('id -u').strip() != '0':
                root(True)
            self.online('exit')
            if self.owned and self.state()[0] == self.boot:
                sh('cd '+TEMP+' && rm -f coremark dhry whet micro cache.test smaps.gz && cd /tmp && rmdir '+TEMP)
                self.owned = False
        finally:
            root(False)
            self.log('cleanup UID 5001')
            self.save('issues', '\n'.join(self.issues)+'\n')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--build', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--dryrun', action='store_true')
    p.add_argument('--youtube', choices=['remote','rehearse'], required=True)
    args = p.parse_args()
    if not args.dryrun and args.youtube != 'remote':
        p.error('real runs require operator playback')
    b = Boot(args)
    b.state()
    try:
        b.begin()
        b.idle()
        from finish import finish
        finish(b)
    finally:
        b.cleanup()
