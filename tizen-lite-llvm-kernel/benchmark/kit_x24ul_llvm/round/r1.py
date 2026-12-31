
"""0015 round 1. Run one warm boot per process from the workstation."""
import argparse
import csv
import difflib
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess as sp
import sys
import time

import collect as c
from collect import sh, local, Boot, ID, USB, FAILED, RESTART, ROLLUP
from update2 import (
    Isolation, IP4, IP6, DROP, DROP6, PING, MEMORY, JOURNAL, MODE, MANAGER, UNITS,
    accept_counter_pattern, allow_rule, timing, workstation_address,
)
from finish import counters

TARGET='/root/lite0015'
DEV='Int32: 1'
RAM=807608
FROZEN='coremark dhry whet micro'.split()


def signed_boot(b):
    b.state()
    if sh('id -u').strip() != '0':
        raise RuntimeError('SDB UID is not 0. Owner must enable root mode for this boot.')

def restore_root(b,label):
    expected=b.state()[0]
    cmd=c.SDB+['root','on']
    receipt='$ '+' '.join(cmd)+'\n'
    try:
        out=sp.run(cmd,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,timeout=20)
        receipt+=out.stdout.replace('\r','')+f'\ncommand_exit={out.returncode}\n'
    except Exception as err:
        b.save(label,receipt+str(err)+'\n')
        raise RuntimeError('standard SDB root command failed') from err
    b.save(label,receipt)
    if out.returncode:
        raise RuntimeError('standard SDB root command returned '+str(out.returncode))
    uid=None
    until=time.monotonic()+20
    while time.monotonic()<until:
        try:
            checked=b.state()[0]
            if checked!=expected:
                raise ValueError('boot changed while checking restored SDB root')
            uid=sh('id -u',5).strip()
            if uid=='0':
                break
        except (RuntimeError,sp.TimeoutExpired):
            try:
                local(['sdb','connect',c.SERIAL],4)
            except (RuntimeError,sp.TimeoutExpired):
                pass
        time.sleep(.6)
    b.save(label,receipt+f'boot_id={expected}\nresulting_uid={uid}\n')
    if uid!='0':
        raise RuntimeError('standard SDB root command did not restore UID 0')
    b.log(f'{label} verified UID 0; command output {out.stdout.strip()!r}')


def peer_pattern(board, workstation):
    return re.compile(rf'192\.168\.108\.{board}:26101\s+{re.escape(workstation)}:\d+\s+ESTABLISHED')


class OutputIsolation(Isolation):
    def apply(self,label):
        self.label=label
        self.tools=[IP4]
        if sh('test ! -x /sbin/ip6tables || echo yes').strip():
            self.tools.append(IP6)
        board=self.b.args.board
        workstation=workstation_address(self.b)
        try:
            self.before=self.chains()
            self.record('before')
            if any('--sport 26101' in s or '-o eth0 -j DROP' in s or '! -d 192.168.108.0/24' in s for s in self.before.values()):
                raise RuntimeError('matching rule preexists')
            peer=sh("netstat -nt | grep ':26101 ' || true")
            self.b.save(label+'-peer',peer)
            if not peer_pattern(board, workstation).search(peer):
                raise RuntimeError('SDB peer is not the expected workstation')
            self.insert(IP4,1,allow_rule(workstation))
            self.b.state()
            proof=self.record('guard')
            if not accept_counter_pattern(workstation).search(proof):
                raise RuntimeError('no matched packet in the SDB exception')
            self.insert(IP4,2,DROP)
            if IP6 in self.tools:
                self.insert(IP6,1,DROP6)
            self.b.state()
            self.record('isolated')
            ping=self.b.capture(label+'-outside',PING)
            after=self.record('after-ping')
            if 'ping_rc=0' in ping or not re.search(r'(?m)^\s*2\s+[1-9]\d*\s+\d+\s+DROP\s+all.*!192\.168\.108\.0/24',after):
                raise RuntimeError('outside block could not be proved')
            self.enabled=True
        except Exception as exc:
            self.b.issue('eth0 isolation unavailable '+str(exc))
            self.restore()
        return self.enabled

class Run(Boot):
    def offline(self, label):
        jumps=getattr(self.args,'tolerate_output_jumps',None)
        self.firewall=OutputIsolation(self,jumps.split(',') if jumps else ())
        self.pinned=self.firewall.apply(label+'-fw')
        if self.pinned:
            self.expected_chains=self.firewall.chains()
        elif jumps:
            raise RuntimeError('OUTPUT isolation refused')

    def versions(self,label):
        for k,s in [('system',''),('user','user/5001/')]:
            self.capture(label+'-'+k,'sqlite3 -readonly /opt/dbspace/'+s+
                         ".pkgmgr_parser.db 'select package,package_version,package_update,installed_time from package_info order by package'",35)
        self.capture(label+'-rpm',r"/usr/bin/rpm -qa --qf '%{NAME}|%{EPOCH}|%{VERSION}|%{RELEASE}|%{ARCH}|%{INSTALLTIME}\n'",65)

    def reboot(self):
        old,_,before=self.state()
        self.save('before',before)
        if sh('id -u').strip()!='0':
            restore_root(self,'A-root-prior-attempt')
        signed_boot(self)
        self.capture('before-usb',SAFE_USB)
        self.capture('before-dumps',DUMPS)
        self.log('authorized reboot '+old)
        try:
            sh('/usr/sbin/reboot',5)
        except Exception as err:
            self.log('reboot transport '+str(err)[:130])
        deadline=time.monotonic()+180
        restart_at=time.monotonic()+65 if os.environ.get("R2_RECOVER_HOST_SERVER") == "1" else None
        delay=1
        while time.monotonic()<deadline:
            time.sleep(delay)
            try:
                bid,up,identity=self.state()
                if bid==old:
                    continue
                self.boot=bid
                break
            except (RuntimeError,sp.TimeoutExpired):
                if restart_at is not None and time.monotonic() >= restart_at:
                    restart_at = None
                    listing = local(['sdb', 'devices'], 5)
                    serials = {line.split()[0] for line in listing.splitlines() if ':26101' in line}
                    expected = {'192.168.108.25:26101', '192.168.108.26:26101'}
                    if serials - expected or any('\tdevice' in line and ':26101' not in line for line in listing.splitlines()):
                        raise RuntimeError('refusing shared SDB server restart with another target attached')
                    receipt = '$ sdb devices\n' + listing
                    for command in (['sdb', 'kill-server'], ['sdb', 'start-server', '--only-detect-tizen']):
                        receipt += '$ ' + ' '.join(command) + '\n' + local(command, 8)
                    self.save('A-host-server-recovery',receipt)
                    self.log('host SDB server recovered while waiting for target')
                try:
                    local(['sdb','connect',c.SERIAL],4)
                except (RuntimeError,sp.TimeoutExpired):
                    pass
                delay=2
        else:
            raise RuntimeError('no new boot within 180 s')
        self.save('A-id',identity)
        self.log(f'reconnected at {up:.2f} s {bid}')
        restore_root(self,'A-root')
        signed_boot(self)
        self.capture('A-early-kernel',MEMORY)
        self.capture('A-journal',JOURNAL)
        self.capture('A-iomem',"cat /proc/iomem | grep -Ei 'System RAM|Kernel code|Kernel data|Kernel rodata|reserved'")
        mode=self.capture('A-settings','id -u; '+MODE)
        if DEV not in mode:
            raise RuntimeError('unexpected developer mode')
        self.capture('A-net-before','/sbin/ip -4 route; /sbin/ip -6 route show default')
        self.offline('A')
        Path(self.args.group,f'net-{self.args.board}').write_text('isolated\n' if self.pinned else 'online\n')
        # A fixed mixed-isolation gate protects comparisons without changing routes.
        deadline=time.monotonic()+95
        while not all(Path(self.args.group,f'net-{n}').exists() for n in self.args.peers):
            if time.monotonic()>=deadline or self.state()[1]>200:
                self.issue('other board isolation status unavailable')
                break
            time.sleep(1)
        protocols={p.read_text().strip() for n in self.args.peers if (p:=Path(self.args.group,f'net-{n}')).exists()}
        if len(protocols)>1:
            if self.pinned:
                self.online('mixed fallback')
            self.issue('mixed filter availability; both boards use online fallback')
        final=self.capture('A-net-final','/sbin/ip -4 route; /sbin/ip -6 route show default; /sbin/iptables -S OUTPUT; /sbin/ip6tables -S OUTPUT; true')
        if self.pinned and self.firewall.tolerated_jumps:
            rows=re.findall(r'(?m)^-[PA] OUTPUT .+$',final)
            snapshots=re.split(r'\n(?=-P OUTPUT )','\n'.join(rows))
            if len(snapshots)!=len(self.firewall.tools):
                raise ValueError('A-net-final OUTPUT snapshots missing')
            for tool,snapshot in zip(self.firewall.tools,snapshots):
                self.firewall.validate_active(tool,snapshot)

    def identity(self):
        self.capture('A-kernel',r"""cat /proc/version /proc/sys/kernel/tainted
grep '^MemTotal:' /proc/meminfo
getconf CLK_TCK
od -An -w8 -tu4 /proc/self/auxv | awk '$1==17'
true""")
        detail=self.capture('A-board',r"""tr ' ' '\n' </proc/cmdline | grep -E '^(dtsversion|bdinfo|model)='
for p in /proc/device-tree/model /proc/device-tree/compatible /sys/block/mmcblk0/device/name /sys/class/drm/card0-LVDS-1/{status,modes}; do if test -r "$p"; then printf '%s: ' "$p"; tr '\000' ' ' <"$p"; echo; fi; done
sha256sum /sys/block/mmcblk0/device/cid
for p in /proc/device-tree/serial-number /sys/devices/soc0/serial_number; do if test -r "$p"; then sha256sum "$p"; else echo "serial absent $p"; fi; done
grep '^MemTotal:' /proc/meminfo
true""")
        self.validate_board(detail)
        self.versions('A')
        self.wait(95)
        self.capture('A-failed',FAILED)
        self.capture('A-restarts',RESTART,65)
        mods=self.capture('A-modules','lsmod')
        front=self.capture('A-frontends','test -c /dev/dvb/adapter0/frontend0 && ls -ln /dev/dvb/adapter0/frontend0 || echo NO_FRONTEND')
        tuner=self.capture('A-tuner',r"""/usr/bin/rpm -q --qf '%{NAME} %{VERSION}-%{RELEASE} %{VCS}\n' tztv-tuner-perf tztv-kernel-perf
for f in /lib/modules/linux/kernel/tztv_tuner*.ko; do sha256sum "$f"; /sbin/modinfo -F vermagic "$f"; done
true""")
        self.capture('A-usb',SAFE_USB)
        self.capture('A-dumps',DUMPS)
        pipeline=self.capture('A-tv',PIPELINE)
        self.validate_tuner(mods, front, tuner, pipeline)
        self.log('A tuner passed at %.2f s'%self.state()[1])

    def validate_board(self, detail):
        if 'kantsu2e' not in detail.lower() or f'{RAM} kB' not in detail:
            raise RuntimeError('Board model or MemTotal changed')

    def validate_tuner(self, mods, front, tuner, pipeline):
        if (any(not re.search(r'(?m)^'+name+r'\s',mods) for name in ('tztv_tuner_drv_atsc','tztv_tuner_atsc'))
                or '/dev/dvb/adapter0/frontend0' not in front
                or 'NRestarts=0' not in pipeline or 'ActiveState=active' not in pipeline
                or has_pipeline_abort(pipeline) or '#14425620' not in tuner):
            raise RuntimeError('Tuner/TVS prerequisite failed')
        for digest in self.args.tuner_hash:
            if digest not in tuner:
                raise RuntimeError('Tuner digest differs from preflight section check')

    def open_dir(self):
        signed_boot(self)
        sh(f'test ! -e {TARGET} && test ! -L {TARGET} && mkdir -m 700 {TARGET}')
        self.owned=True

    def snapshot(self,label,want_vd=None):
        verb=' -v' if want_vd=='verbose' else ''
        key='verbose' if want_vd=='verbose' else 'vd'
        if want_vd:
            self.capture(label+'-'+key,'vd_memps'+verb,45)
        self.capture(label+'-mem',MEM_WITH_ZRAM)

    def idle(self, *, after_b_sample=None, after_full_write=None):
        for sec in sorted([*range(233,594,30),360]):
            label='C'+str(sec)
            self.drop(sec,label)
            if sec==360:
                self.capture(label+'-verbose','vd_memps -v',40)
                self.capture(label+'-ps','ps -e -o pid,comm')
            else:
                self.capture(label+'-mem',MEM_WITH_ZRAM)
                self.capture(label+'-pss',ROLLUP,40)
        self.log('C rollups complete')
        self.open_dir()
        for sec in range(600,841,60):
            label='B'+str(sec)
            self.drop(sec,label)
            self.snapshot(label,'default')
            self.capture(label+'-vm','cat /proc/sys/kernel/random/boot_id /proc/uptime; head -3 /proc/vmallocinfo')
            verbose_slot=None
            if sec==600:
                self.full(after_write=after_full_write)
                self.capture('B-modules','lsmod')
                self.capture('B-vmalloc','cat /proc/vmallocinfo',70)
                self.capture('B-slab','cat /proc/slabinfo')
                # Separate drop for the verbose invocation.
                verbose_slot=max(620,int(self.state()[1])+6)
            if after_b_sample:
                after_b_sample(label)
            if verbose_slot is not None:
                self.drop(verbose_slot,'B'+str(verbose_slot))
                self.snapshot('B'+str(verbose_slot),'verbose')
        self.log('B complete')
        self.capture('D-manager',MANAGER)
        self.capture('D-units',UNITS,120)
        self.capture('D-list',"systemctl list-units --all --plain --no-pager --no-legend | awk '{print $1}'",65)
        try:
            self.save('D-summary',timing(self.out,self.out))
        except Exception as error:
            # Dynamic transient unit sets can differ between the two commands.
            props=dict(x.split('=',1) for x in (self.out/'D-manager.txt').read_text().splitlines() if '=' in x)
            user,finish=int(props['UserspaceTimestampMonotonic']),int(props['FinishTimestampMonotonic'])
            if not 0<user<finish:
                raise
            self.issue('D unit ranking incomplete '+str(error))
            self.save('D-summary',f'pre_userspace_us={user} userspace_us={finish-user} finish_us={finish}\n')
        self.log('D complete')

    def full(self, *, after_write=None):
        target=TARGET+'/smaps.gz'
        file=self.out/'C600-smaps.gz'
        self.capture('C600-full-start','cat /proc/uptime')
        try:
            sh(r"""(for p in /proc/[0-9]*; do echo "$p"; cat "$p/smaps"; done) 2>/dev/null | gzip -1 > """+target,45)
            dig=sh('sha256sum '+target).split()[0]
            local(c.SDB+['pull',target,str(file)],45)
            if hashlib.sha256(file.read_bytes()).hexdigest()!=dig:
                raise RuntimeError('full smaps digest')
            if after_write is not None:
                after_write()
            data=gzip.decompress(file.read_bytes())
            self.save('C600-info',f'local-only full-smaps sha256={dig}; bytes={len(data)}; Pss_rows={data.count(b"Pss:")}\n')
        finally:
            sh('rm -f -- '+target)
        self.capture('C600-full-end','cat /proc/uptime')

    def cleanup(self):
        try:
            if self.owned:
                signed_boot(self)
                sh(f'test -d {TARGET} && test ! -L {TARGET} && cd {TARGET} && '
                   'rm -f -- coremark dhry whet micro cache.test smaps.gz && cd /root && rmdir '+TARGET)
                self.owned=False
                self.save('G-dir-cleanup','/root/lite0015 absent after rmdir\n')
        finally:
            self.online('exit')
            self.capture('G-postflight',ID+'; id -u; '+MODE)
            self.save('issues','\n'.join(self.issues)+'\n')

MEM_WITH_ZRAM="cat /proc/meminfo /proc/swaps; test ! -r /sys/block/zram0/mm_stat || cat /sys/block/zram0/mm_stat"
SAFE_USB=r"""if grep -q ' /opt/media/USBDriveA1 ' /proc/mounts; then
find /opt/media/USBDriveA1 -maxdepth 1 -type f \( -iname '*core*' -o -iname '*exception*' -o -iname '*dump*' -o -iname '*crash*' \) -exec stat -c '%Y %s %n' {} +
else echo USB_not_mounted; fi"""
DUMPS=r"""if test -d /opt/share/crash/report; then find /opt/share/crash/report -maxdepth 1 -type f -name '*.cs' -exec stat -c '%Y %s %n' {} +; else echo report_dir_absent; fi"""
PIPELINE=r"""systemctl show aaa_tvs_deamon.service -p MainPID,NRestarts,ActiveState
dmesg | grep -Ei 'PipelineTV.*(SIGABRT|abort|coredump)|SIG.*PipelineTV|DVB: registering.*frontend' | cut -c1-250 | tail -30
dlogutil -d -v threadtime -b main --start-from=0 --end-to=75 '*:V' 2>/dev/null | grep -Ei 'tuner_number\[|tuner count|PipelineTV.*(abort|SIG)' | cut -c1-250 | tail -20
true"""
def has_pipeline_abort(data):
    return bool(re.search(r'(?i)PipelineTV.*(?:abort|signal|coredump)|SIG.*PipelineTV',data))

def measure(b):
    from r1e import run_bench
    b.reboot()
    b.identity()
    b.idle()
    if os.environ.get('R2_PREFLIGHT_PACKAGE_CHECK') == '1':
        b.versions('E-baseline')
        for kind in ('system', 'user', 'rpm'):
            before = (b.out / ('A-' + kind + '.txt')).read_text()
            current = (b.out / ('E-baseline-' + kind + '.txt')).read_text()
            if before.startswith('ERROR ') or current.startswith('ERROR '):
                raise RuntimeError('Package inventory unavailable before benchmarks: ' + kind)
            if sorted(before.splitlines()) != sorted(current.splitlines()):
                delta = difflib.unified_diff(
                    sorted(before.splitlines()), sorted(current.splitlines()),
                    'A-' + kind, 'E-baseline-' + kind, n=0, lineterm=''
                )
                b.save('E-baseline-diff-' + kind, '\n'.join(delta) + '\n')
                raise RuntimeError('Package inventory changed before benchmarks: ' + kind)
    run_bench(b)
    b.log('F_PENDING remote playback with user; continuing G')
    b.save('F-status','Pending coordinated remote playback. No YouTube measurement in this capture.\n')
    g(b)

def g(b):
    b.state()
    network_ok=True
    try:
        b.check_network('G')
    except Exception:
        network_ok=False
    b.capture('G-tv',PIPELINE)
    b.capture('G-failed',FAILED)
    b.capture('G-restarts',RESTART,65)
    b.capture('G-modules','lsmod')
    b.capture('G-usb',SAFE_USB)
    b.capture('G-dumps',DUMPS)
    b.capture('G-kernel','cat /proc/sys/kernel/tainted /proc/uptime; dmesg | grep -Ei "out of memory:|killed process|kernel panic|BUG:|Oops:|WARNING: CPU:" | tail -35; true')
    b.versions('G')
    def rows(label):
        path=b.out/(label+'.txt')
        if not path.exists():
            return []
        lines = path.read_text().splitlines()
        if label.endswith('-failed'):
            return sorted(' '.join(line.split()) for line in lines if line.strip())
        return sorted(line.rstrip() for line in lines)
    for kind in ('usb','dumps','system','user','rpm','failed'):
        start=('before-' if kind in ('usb','dumps') else 'A-')+kind
        a,z=rows(start),rows('G-'+kind)
        if any(x.startswith('ERROR ') for x in a+z):
            b.issue(kind+' comparison unavailable')
            continue
        diff=list(difflib.unified_diff(a,z,start,'G-'+kind,n=0,lineterm=''))
        b.save('G-diff-'+kind,'\n'.join(diff)+'\n')
        if kind != 'failed' and diff:
            b.issue(kind+' changed during boot or measurement')
    if rows('G-failed')!=rows('A-failed'):
        b.issue('failed unit list changed')
    a,z=[counters((b.out/(label+'-restarts.txt')).read_text()) for label in ('A','G')]
    r=[(name,a.get(name,0),z.get(name,0)) for name in sorted(set(a)|set(z)) if a.get(name,0) or z.get(name,0)]
    b.save('G-nonzero','unit A G\n'+'\n'.join(' '.join(map(str,row)) for row in r)+'\n')
    if not a or not z:
        b.issue('restart sample unavailable')
    if any(y>x for _,x,y in r):
        b.issue('service restart counters increased; review G-nonzero')
    post=(b.out/'G-tv.txt').read_text()
    if 'NRestarts=0' not in post or has_pipeline_abort(post):
        b.issue('PipelineTV/TVS gate failed G')
    if network_ok and b.pinned:
        b.firewall.record('G')
    b.log('G complete')

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--board',required=True,choices=['25','26'])
    ap.add_argument('--build',required=True)
    ap.add_argument('--image',required=True)
    ap.add_argument('--out',required=True)
    ap.add_argument('--group',required=True)
    ap.add_argument('--peers',nargs='+',default=['25','26'])
    ap.add_argument('--tuner-hash',nargs=2,required=True)
    ap.add_argument('--counts',default='.r2/counts.json')
    args=ap.parse_args()
    c.SERIAL='192.168.108.'+args.board+':26101'
    c.SDB=['sdb','-s',c.SERIAL]
    b=Run(args)
    try:
        measure(b)
        b.save('completed','A C B D E G capture complete. F pending.\n')
    except Exception as error:
        b.issue(str(error))
        raise
    finally:
        if b.boot:
            b.cleanup()
if __name__=='__main__':
    main()
