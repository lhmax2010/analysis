"""Verify old and new Netflix transport on the idle .13 without a reboot."""
from datetime import datetime
from pathlib import Path
import base64
import hashlib
import json
import re
import shlex
import sys
import tempfile

import collect
from fixed_state import EXE_SCAN, NETFLIX_EXE, NETFLIX_READ, Executables, netflix_presence

SERIAL = '192.168.108.13:26101'
BUILD = 'T-X24ULJAKUC-0101-PERF-202612310523'
OUT = Path('.0021g/board-validation')
OUT.mkdir(exist_ok=False)
BASE = collect.local
AUDIT = OUT/'commands.jsonl'
collect.SDB = ['sdb','-s',SERIAL]
collect.SERIAL = SERIAL


def trace(argv, timeout=20):
    record = {'start':datetime.now().astimezone().isoformat(timespec='milliseconds'),
              'argv':argv, 'timeout_s':timeout}
    try:
        output = BASE(argv,timeout)
        # Avoid duplicating gzip/base64 snapshots in the command audit.
        record['return']='ok'
        record['stdout_sha256']=hashlib.sha256(output.encode()).hexdigest()
        return output
    except Exception as exc:
        record['return']=repr(exc)
        raise
    finally:
        record['end']=datetime.now().astimezone().isoformat(timespec='milliseconds')
        with AUDIT.open('a') as stream:
            stream.write(json.dumps(record,ensure_ascii=False)+'\n')


collect.local = trace


class Receipt:
    def __init__(self, boot):
        self.boot = boot

    def save(self, name, value):
        (OUT/(name+'.txt')).write_text(value)
        return value


def identity(label):
    raw = collect.sh('id -u; '+collect.ID+'; cat /proc/version')
    lines=raw.splitlines()
    assert lines[0]=='0' and 'BUILD_ID='+BUILD in lines
    assert 'abuild@A1506LMG' in raw and '15:59:41 UTC 2026' in raw
    peers=collect.sh("netstat -nt | grep ':26101 '")
    established=[line for line in peers.splitlines() if 'ESTABLISHED' in line]
    assert len(established)==1 and re.search(r'192\.168\.107\.10:\d+\s+ESTABLISHED',established[0])
    (OUT/(label+'.txt')).write_text(raw+'\n'+peers)
    return lines[1]


def fields(raw):
    exe=Executables(raw)
    assert exe.captured
    return {'boot':next(line for line in raw.splitlines() if line.startswith('BOOT|')),
            'clk_tck':next(line for line in raw.splitlines() if line.startswith('HZ|')),
            'netflix_paths':sorted([pid, start, path] for (pid,start),path in exe.paths.items() if path==NETFLIX_EXE)}


def main():
    collect.local(['sdb','connect',SERIAL],12)
    boot=identity('before')
    cmd=NETFLIX_READ+EXE_SCAN+'\nscan_executables presence\n'
    payload=('(\n'+cmd+'\n) 2>&1; r=$?; echo; echo STATUS=$r').encode()
    legacy='printf %s '+base64.b64encode(payload).decode('ascii')+' | base64 -d | sh'+collect.SHELL_REPLY
    decoded=base64.b64decode(legacy.split()[2],validate=True)
    assert decoded==payload
    (OUT/'netflix-presence-decoded.sh').write_bytes(decoded)
    old_error=None
    try:
        collect.local(collect.SDB+['shell',legacy],25)
    except RuntimeError as exc:
        old_error=str(exc)
        assert 'service name too long' in old_error
    assert old_error is not None
    netflix_presence(Receipt(boot),'new')
    new=(OUT/'new-netflix-app-raw.txt').read_text()
    local_sha=hashlib.sha256(decoded).hexdigest()
    target=collect.sh('umask 077; mktemp -d '+collect.PUSH_DIR+'XXXXXXXX').strip()
    assert re.fullmatch(re.escape(collect.PUSH_DIR)+r'[A-Za-z0-9]{8}',target)
    remote=target+'/decoded.sh'
    try:
        with tempfile.TemporaryDirectory(prefix='.verify-',dir=OUT) as work:
            path=Path(work)/'decoded.sh'
            path.write_bytes(decoded)
            collect.local(collect.SDB+['push',str(path),remote],25)
        remote_sha=collect.sh('sha256sum '+shlex.quote(remote)).split()[0]
        assert remote_sha==local_sha
        control=collect.sh('sh < '+shlex.quote(remote),25)
    finally:
        collect.sh('rm -f -- '+shlex.quote(remote)+' && rmdir -- '+shlex.quote(target))
    (OUT/'independent-decoded-raw.txt').write_text(control)
    assert fields(new)==fields(control), (fields(new),fields(control))
    inline_cmd='printf %s '+('x'*1600)
    inline_payload=('(\n'+inline_cmd+'\n) 2>&1; r=$?; echo; echo STATUS=$r').encode()
    request=collect.shell_request(inline_payload)
    assert request and ' | gzip -dc | ' in request
    assert collect.sh(inline_cmd)=='x'*1600
    remaining=collect.sh('for path in '+collect.PUSH_DIR+'*; do test ! -e "$path" || printf "%s\\n" "$path"; done')
    assert not remaining.strip(),remaining
    assert identity('after')==boot
    summary={'serial':SERIAL,'boot_id':boot,'old_error':old_error,'old_request_bytes':len(legacy.encode()),
             'new_route':'push','decoded_shell_bytes':len(decoded),'decoded_sha256':local_sha,
             'independent_board_sha256':remote_sha,'matching_fields':fields(new),
             'clock_and_transient_exe_errors':'sampled separately and allowed to differ',
             'inline_request_bytes':len(request.encode()),'inline_output_bytes':1600,
             'temporary_directories_remaining':[],'result':'PASS'}
    (OUT/'result.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(summary,ensure_ascii=False),flush=True)


if __name__=='__main__':
    main()
