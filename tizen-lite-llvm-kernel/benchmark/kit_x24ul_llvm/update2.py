"""0015b one-boot helpers for the .26 workstation. TEST.md documents undo."""
import csv
import difflib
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
DEFAULT_WORKSTATION = '192.168.107.10'
DPM_CHAINS = ('DPM-ALLOW', 'DPM-DENY')
DPM_CHANGE = 'OUTPUT changed only by DPM jumps'


def allow_rule(workstation):
    return f'-o eth0 -d {workstation}/32 -p tcp --sport 26101 -j ACCEPT'


ALLOW = allow_rule(DEFAULT_WORKSTATION)
DROP = '! -d 192.168.108.0/24 -o eth0 -j DROP'
DROP6 = '-o eth0 -j DROP'
PING = 'ping -c 2 -W 1 1.1.1.1; echo ping_rc=$?'
PEER = "grep -i ':65F5 ' /proc/net/tcp6 | awk '$4==\"01\" {print $2,$3}'"
MEMORY = "cat /proc/uptime; dmesg | grep -m1 'Memory:' || echo Memory_line_absent; dmesg | sed -n '1p'"
JOURNAL = "journalctl -k -b --no-pager 2>&1 | grep -Ei 'Memory:|no journal|no entries|denied' | head -10"


def workstation_address(boot):
    return str(getattr(getattr(boot, 'args', None), 'workstation', DEFAULT_WORKSTATION))


def preexisting_rule_pattern(workstation):
    return re.compile(rf'{re.escape(workstation)}(?![0-9])|--sport 26101|-o eth0 .*?-j DROP')


def accept_counter_pattern(workstation):
    return re.compile(rf'(?m)^\s*1\s+[1-9]\d*\s+\d+\s+ACCEPT\s+tcp.*{re.escape(workstation)}(?![0-9]).*spt:26101')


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
    def __init__(self, b, tolerate_output_jumps=()):
        self.b = b
        self.added = []
        self.before = {}
        self.enabled = False
        self.label = ''
        self.tolerated_jumps = {f'-A OUTPUT -j {name}' for name in tolerate_output_jumps}

    def chains(self):
        output = {tool:sh(tool+' -S OUTPUT') for tool in self.tools}
        if self.tolerated_jumps and self.added:
            try:
                return {tool: self.validate_active(tool, snapshot) for tool, snapshot in output.items()}
            except ValueError as exc:
                self.b.issue(str(exc))
                raise
        return output

    def without_dpm(self, snapshot):
        return '\n'.join(line for line in snapshot.splitlines() if line not in self.tolerated_jumps)

    def validate_active(self, tool, snapshot):
        baseline = self.without_dpm(self.before[tool]).splitlines()
        rules = []
        for owner, rule in self.added:
            if owner == tool:
                if rule == allow_rule(workstation_address(self.b)):
                    ip = workstation_address(self.b)
                    rule = f'-d {ip}/32 -o eth0 -p tcp -m tcp --sport 26101 -j ACCEPT'
                rules.append('-A OUTPUT ' + rule)
        lines = snapshot.splitlines()
        if any(line in self.tolerated_jumps for line in lines[1:1 + len(rules)]):
            raise ValueError(f'{tool} DPM jump precedes or splits collector OUTPUT rules')
        normalized = self.without_dpm(snapshot)
        if normalized.splitlines() != baseline[:1] + rules + baseline[1:]:
            raise ValueError(f'{tool} unexpected active OUTPUT rules')
        return normalized

    def audit_dpm(self, suffix):
        parts = []
        for tool in (IP4, IP6):
            for name in DPM_CHAINS:
                cmd = f'{tool} -S {name}'
                parts.append(f'$ {cmd}\n' + sh(
                    f'if test -x {tool}; then {cmd} || true; else echo {tool} unavailable; fi'
                ))
        self.b.save(self.label+'-'+suffix+'-dpm-chains', '\n'.join(parts))

    def record(self, suffix):
        parts = []
        snapshots = {}
        for tool in self.tools:
            snapshot = sh(tool+' -S OUTPUT; '+tool+' -nvxL OUTPUT --line-numbers')
            snapshots[tool] = snapshot.partition('\nChain OUTPUT')[0].rstrip('\n')
            parts.append(tool+'\n'+snapshot)
        receipt = self.b.save(self.label+'-'+suffix,'\n'.join(parts))
        if self.tolerated_jumps:
            if suffix in ('guard', 'restored'):
                self.audit_dpm(suffix)
            if self.added:
                for tool, snapshot in snapshots.items():
                    self.validate_active(tool, snapshot)
        return receipt

    def insert(self, tool, idx, rule):
        cmd = tool+' -I OUTPUT '+str(idx)+' '+rule
        sh(cmd)
        self.added.append((tool,rule))
        self.b.log(cmd)

    def apply(self, label):
        self.label = label
        workstation = workstation_address(self.b)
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
            if any(preexisting_rule_pattern(workstation).search(s)
                   for s in self.before.values()):
                raise ValueError('pre-existing matching rule')
            self.insert(IP4,1,allow_rule(workstation))
            self.b.state()
            proof = self.record('guard')
            if not accept_counter_pattern(workstation).search(proof):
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
        if self.tolerated_jumps and self.added:
            try:
                self.record('pre-restore')
            except Exception as exc:
                self.b.issue(f'{self.label} pre-restore OUTPUT check failed: {exc}')
            self.b.state()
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
            after = self.chains()
            if after != self.before:
                if self.tolerated_jumps and all(
                    self.without_dpm(after[tool]) == self.without_dpm(self.before[tool])
                    for tool in self.before
                ):
                    diff = []
                    for tool in self.before:
                        diff.extend(difflib.unified_diff(
                            self.before[tool].splitlines(), after[tool].splitlines(),
                            f'before {tool}', f'restored {tool}', lineterm=''
                        ))
                    if diff:
                        self.b.save(self.label+'-restored-dpm', '\n'.join(diff)+'\n')
                        self.b.issue(DPM_CHANGE)
                    else:
                        self.b.issue(self.label+' OUTPUT changed, inspect rules')
                else:
                    self.b.issue(self.label+' OUTPUT changed, inspect rules')
        self.b.state()
