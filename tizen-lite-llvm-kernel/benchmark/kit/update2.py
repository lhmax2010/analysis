"""0015b one-boot helpers for the .26 workstation. TEST.md documents undo."""
import csv
import re
from pathlib import Path
from collect import sh

MANAGER = ('systemctl show -p FirmwareTimestampMonotonic,LoaderTimestampMonotonic,'
           'KernelTimestamp,InitRDTimestampMonotonic,UserspaceTimestampMonotonic,FinishTimestampMonotonic')
UNITS = ("systemctl show --all --no-pager -p Id,ActivatingEnterTimestampMonotonic,"
         "InactiveExitTimestampMonotonic,ActiveEnterTimestampMonotonic,ActiveState '*'")
MODE = 'buxton2ctl get system db/sdk/develop/mode'
IP4 = '/sbin/iptables'
IP6 = '/sbin/ip6tables'
ALLOW = '-o eth0 -d 192.168.107.10/32 -p tcp --sport 26101 -j ACCEPT'
DROP = '! -d 192.168.108.0/24 -o eth0 -j DROP'
DROP6 = '-o eth0 -j DROP'
PING = 'ping -c 2 -W 1 1.1.1.1; echo ping_rc=$?'
PEER = "grep -i ':65F5 ' /proc/net/tcp6 | awk '$4==\"01\" {print $2,$3}'"
MEMORY = "cat /proc/uptime; dmesg | grep -m1 'Memory:' || echo Memory_line_absent; dmesg | sed -n '1p'"
JOURNAL = "journalctl -k -b --no-pager 2>&1 | grep -Ei 'Memory:|no journal|no entries|denied' | head -10"


def properties(text):
    return dict(x.split('=',1) for x in text.splitlines() if '=' in x)


def timing(src, dst):
    src, dst = Path(src), Path(dst)
    props = properties((src/'D-manager.txt').read_text())
    units = {}
    for block in (src/'D-units.txt').read_text().strip().split('\n\n'):
        info = properties(block)
        if 'Id' in info:
            units[info['Id']] = info
    if not units:
        raise ValueError('empty unit collection')
    listed = set((src/'D-list.txt').read_text().splitlines())
    if listed != set(units):
        raise ValueError('unit collection and list disagree')
    n = sum('ActivatingEnterTimestampMonotonic' in row for row in units.values())
    key = 'InactiveExitTimestampMonotonic'
    if not all(key in row and 'ActiveEnterTimestampMonotonic' in row for row in units.values()):
        raise ValueError('incomplete properties')
    ranking = []
    for unit, row in units.items():
        start, end = int(row[key]), int(row['ActiveEnterTimestampMonotonic'])
        if end >= start > 0:
            ranking.append((end-start,unit,start,end,row['ActiveState']))
    with (dst/'D-top30.csv').open('w',newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['elapsed_us','unit',key,'ActiveEnterTimestampMonotonic','snapshot_state'])
        w.writerows(sorted(ranking,key=lambda x:(-x[0],x[1]))[:30])
    user = int(props['UserspaceTimestampMonotonic'])
    finish = int(props['FinishTimestampMonotonic'])
    if not 0 < user < finish:
        raise ValueError('incomplete boot')
    return (f'units={len(units)} requested_start_present={n} intervals={len(ranking)}\n'
            f'pre_userspace_us={user} userspace_us={finish-user} finish_us={finish}\n')


class Isolation:
    """Require an observed SDB reply before a DROP. No route changes."""
    def __init__(self, b):
        self.b = b
        self.added = []
        self.before = {}
        self.enabled = False
        self.label = ''

    def chains(self):
        return {tool:sh(tool+' -S OUTPUT') for tool in self.tools}

    def record(self, suffix):
        parts = []
        for tool in self.tools:
            parts.append(tool+'\n'+sh(tool+' -S OUTPUT; '+tool+' -nvxL OUTPUT --line-numbers'))
        return self.b.save(self.label+'-'+suffix,'\n'.join(parts))

    def insert(self, tool, idx, rule):
        cmd = tool+' -I OUTPUT '+str(idx)+' '+rule
        sh(cmd)
        self.added.append((tool,rule))
        self.b.log(cmd)

    def apply(self, label):
        self.label = label
        self.tools = [IP4]
        if sh('if test -x /sbin/ip6tables; then echo yes; fi').strip():
            self.tools.append(IP6)
        try:
            peer = sh(PEER)
            self.b.save(label+'-peer',peer)
            if not re.search(r'1A6CA8C0:65F5\s+\S*0A6BA8C0:',peer,re.I):
                raise ValueError('unexpected SDB peer')
            self.before = self.chains()
            self.record('before')
            if any(re.search(r'192\.168\.107\.10|--sport 26101|-o eth0 .*?-j DROP',s)
                   for s in self.before.values()):
                raise ValueError('pre-existing matching rule')
            self.insert(IP4,1,ALLOW)
            self.b.state()
            proof = self.record('guard')
            if not re.search(r'(?m)^\s*1\s+[1-9]\d*\s+\d+\s+ACCEPT\s+tcp.*192\.168\.107\.10.*spt:26101',proof):
                raise ValueError('no SDB reply counter')
            self.insert(IP4,2,DROP)
            if IP6 in self.tools:
                self.insert(IP6,1,DROP6)
            self.b.state()
            self.record('isolated')
            ping = self.b.capture(label+'-outside',PING)
            after = self.record('after-ping')
            if 'sendto: Operation not permitted' not in ping or not re.search(
                    r'(?m)^\s*2\s+[1-9]\d*\s+\d+\s+DROP\s+all.*!192\.168\.108\.0/24',after):
                raise ValueError('outside block unverified')
            self.b.log(label+' SDB still responds, uptime '+str(self.b.state()[1]))
            self.enabled = True
        except Exception as exc:
            self.b.issue(label+' isolation unavailable '+str(exc)[:240])
            self.restore()
        return self.enabled

    def restore(self):
        errors = []
        while self.added:
            tool, rule = self.added[-1]
            cmd = tool+' -D OUTPUT '+rule
            try:
                sh(cmd)
                self.b.log(cmd)
                self.added.pop()
            except Exception as exc:
                errors.append(str(exc))
                break
        self.enabled = False
        if errors:
            raise RuntimeError('check rollback '+str(errors))
        if self.before:
            self.record('restored')
            if self.chains() != self.before:
                self.b.issue(self.label+' OUTPUT changed, inspect rules')
        self.b.state()
