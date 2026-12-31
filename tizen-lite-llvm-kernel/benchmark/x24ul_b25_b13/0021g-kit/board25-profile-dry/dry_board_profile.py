"""Read the live .25 identity and compare the original and selected gates."""
import json
from pathlib import Path
import re
from types import SimpleNamespace

import collect
import collect_u7
import x24ul_board_profile

serial=x24ul_board_profile.SERIAL
out=Path('.0021g/profile-dry-25')
out.mkdir(exist_ok=False)
collect.SERIAL=serial
collect.SDB=['sdb','-s',serial]
calls=[]

def sh(label, command):
    raw=collect.sh(command)
    calls.append({'command':command,'output_file':label+'.txt'})
    (out/(label+'.txt')).write_text(raw)
    return raw

collect.local(['sdb','connect',serial],12)
before=sh('identity','id -u; '+collect.ID+'; cat /proc/version')
assert before.splitlines()[0]=='0'
assert 'BUILD_ID=T-X24ULJAKUC-0101-PERF-202612310518' in before
assert 'abuild@A1503LMG' in before and '15:50:49 UTC 2026' in before
boot=before.splitlines()[1]
peers=sh('peer',"netstat -nt | grep ':26101 '")
assert len([line for line in peers.splitlines() if 'ESTABLISHED' in line])==1
assert re.search(r'192\.168\.107\.10:\d+\s+ESTABLISHED',peers)
detail=sh('A-board',"""tr ' ' '\n' </proc/cmdline | grep -E '^(dtsversion|bdinfo|model)='
for p in /proc/device-tree/model /proc/device-tree/compatible; do
  printf '%s: ' "$p"; tr '\000' ' ' < "$p"; echo
done
grep '^MemTotal:' /proc/meminfo""")
assert re.search(r'(?mi)^dtsversion=[^\n]*_x24ul_',detail)
assert 'mediatek,mt5873' in detail
r=collect_u7.FixedStateRun.__new__(collect_u7.FixedStateRun)
r.args=SimpleNamespace(serial=serial,board='25')
try:
    r.validate_board(detail)
except RuntimeError as error:
    original_error=str(error)
else:
    raise AssertionError('Expected unwrapped .25 to enter the inherited guard')
assert original_error=='Board model or MemTotal changed'
d=collect_u7.FixedStateRun.__new__(collect_u7.FixedStateRun)
d.args=SimpleNamespace(serial='192.168.108.13:26101',board='13')
d.validate_board(detail)
x24ul_board_profile.install(collect_u7)
r.validate_board(detail)
r.validate_board(re.sub(r'MemTotal:\s+\d+ kB','MemTotal: 123456 kB',detail))
try:
    r.validate_board(re.sub(r'^MemTotal:.*$','',detail,flags=re.M))
except RuntimeError as error:
    assert str(error)=='platform MemTotal unavailable'
else:
    raise AssertionError('unreadable MemTotal accepted')
assert r.kantsu2e==d.kantsu2e==False
after=sh('identity-after',collect.ID)
assert after.splitlines()[0]==boot
(out/'commands.json').write_text(json.dumps(calls,ensure_ascii=False,indent=2)+'\n')
(out/'result.json').write_text(json.dumps({
    'serial':serial,'boot_id':boot,'model':'X24UL / MT5873',
    'memtotal':re.search(r'^MemTotal:.*$',detail,re.M)[0],
    'unwrapped_25':original_error,'wrapped_25':'PASS: same X24UL branch as .13',
    'fixture_different_memtotal':'PASS','fixture_missing_memtotal':'FAIL as expected',
    'board_rebooted':False},indent=2)+'\n')
print((out/'result.json').read_text(),end='')
