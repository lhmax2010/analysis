"""Start each approved measured boot only after the previous one has a verdict."""
from datetime import datetime
import json
from pathlib import Path
import re
import subprocess
import sys
import time

from workflow import helpers

WORK=Path('.0021g')
PRIOR=Path('.0021f')
BOOT_START='authorized reboot'


def lines(path):
    return path.read_text().splitlines() if path.is_file() else []


def packages(path, names):
    result={}
    for label in ('system','user'):
        for line in lines(path/f'{label}.txt'):
            values=line.split('|')
            if len(values)==4 and values[0] in names:
                result[values[0]]={'version':values[1],'installed_time':values[3]}
    return result


def previous_boot(attempt):
    return next((line.split()[0] for line in lines(attempt/'G-postflight.txt')
                 if re.fullmatch(r'[0-9a-f-]{36}',line.strip())),None)


def get_update_timing(attempt, board, boot):
    r = helpers.Recorder(board,f'update-{board}-{attempt.name}',boot)
    r.peers('peer')
    helpers.installers(r,0)
    signal=(r.out/'installer-this-boot.txt').read_text()
    log=lines(attempt/'timeline.log')
    drop=[float(line.split()[0]) for line in log if '/sbin/iptables -I OUTPUT 2 ' in line]
    reconnect=[(float(line.split()[0]),float(match[1])) for line in log
               if (match:=re.search(r' reconnected at ([0-9.]+) s ',line))]
    if len(drop)!=1 or len(reconnect)!=1:
        return {'decision':'unverified','log':str(r.out)}
    isolation=drop[0]-reconnect[0][0]+reconnect[0][1]
    for level in ('system','user','rpm'):
        if any(line.strip() for line in lines(attempt/f'G-diff-{level}.txt')):
            break
    changed_pkgs=set()
    for level in ('system','user'):
        a={line.split('|')[0]:line.split('|')[1:] for line in lines(attempt/f'A-{level}.txt')}
        g={line.split('|')[0]:line.split('|')[1:] for line in lines(attempt/f'G-{level}.txt')}
        changed_pkgs|={name for name in a.keys()|g.keys() if a.get(name)!=g.get(name)}
    ends={}
    for event in signal.splitlines():
        fields=event.split('|')
        if len(fields)==7 and fields[3] in changed_pkgs and fields[6]=='SUCCESS':
            ends[fields[3]]=float(fields[0])
    trace={'isolation_est_s':round(isolation,2),'changed_apps':sorted(changed_pkgs),
           'success_uptime_s':ends,'log':str(r.out)}
    if changed_pkgs and changed_pkgs<=ends.keys() and all(ends[pkg]>isolation+2 for pkg in changed_pkgs):
        trace['decision']='post-isolation'
    else:
        trace['decision']='PM-review'
    return trace


def main(board, prepared_profile=False):
    image, _, _, suffix=helpers.PLANS[board]
    serial=f'192.168.108.{board}:26101'
    build='T-X24ULJAKUC-0101-PERF-'+suffix
    folder=Path('.r3/u11')/serial.replace(':','_')/build
    settle=json.loads((PRIOR/f'settle-{board}.json').read_text())
    if board=='25':
        assert [row['version_change'] for row in settle['attempts'][-2:]]==[False,False]
    else:
        assert settle['result']=='stable'
    latest=settle['attempts'][-1]
    required_cssp=latest['cssp'][0].rsplit('|',1)[1]
    boot=latest['boot']
    valid=counted=0
    early_timeout=False
    results=[]
    first=1
    if board=='13':
        saved=json.loads((PRIOR/'cohort-13.json').read_text())['attempts']
        assert len(saved)==1 and 'service name too long' in saved[0]['last_output']
        boot=saved[0]['boot_id']
        results=[dict(saved[0],counted=False,decision='exclude: v2.1 SDB request length (v7.5)')]
        first=2
    elif prepared_profile:
        saved=json.loads((WORK/'cohort-25-before-profile.json').read_text())['attempts']
        assert len(saved)==1 and saved[0]['last_output']=='RuntimeError: Board model or MemTotal changed'
        boot=saved[0]['boot_id']
        results=[dict(saved[0],counted=False,decision='exclude: inherited KantSU2e profile (owner decision)')]
        first=2
    outcome='STOP: interrupted'
    preflight=helpers.Recorder(board,f'cohort-{board}-pre'+('-profile' if prepared_profile else ''),boot)
    if preflight.peers('peer')!='0':
        raise RuntimeError('Preflight UID and peer check')
    preflight.identify()
    try:
        for n in range(first,9):
            if valid>=3 or counted>=5:
                break
            attempt=folder/f'attempt-{n:02d}'
            if attempt.exists():
                raise RuntimeError(f'{attempt} exists before this cohort')
            print(f'.{board} attempt {n:02d} starting',flush=True)
            argv=[sys.executable,'-B','-u',str(WORK/('measure_with_profile.py' if prepared_profile else 'measure.py')),'--serial',serial,
                  '--expected-build',build,'--workstation','192.168.107.10',
                  '--tolerate-output-jumps','DPM-ALLOW,DPM-DENY','--max-attempts','8','--p2-exempt','netflix-app']
            with (WORK/f'measure-{board}-attempt-{n:02d}.log').open('w') as stream:
                rc=subprocess.run(argv,stdout=stream,stderr=subprocess.STDOUT).returncode
            tail=lines(WORK/f'measure-{board}-attempt-{n:02d}.log')
            issues=lines(attempt/'issues.txt')
            timeline=lines(attempt/'timeline.log')
            stages={key:(lines(attempt/f'{key}.txt') or ['missing'])[0]
                    for key in ('A-P1','E-P1','B-P2','E-P2','R3-stream-gate')}
            package_rows={}
            for phase in ('A','G'):
                package_rows[phase]={}
                for subdir in ('system','user'):
                    for line in lines(attempt/f'{phase}-{subdir}.txt'):
                        fields=line.split('|')
                        if len(fields)==4 and fields[0] in ('com.samsung.tv.CSSP','com.samsung.tv.CSAccount'):
                            package_rows[phase][fields[0]]={'version':fields[1],'installed_time':fields[3]}
            physical=any(BOOT_START in line for line in timeline)
            row={'attempt':n,'physical':physical,'counted':physical,'valid':False,'collector_exit':rc,
                 'boot_id':previous_boot(attempt),'P':stages,'packages':package_rows,
                 'issues':issues,'last_output':tail[-1] if tail else ''}
            results.append(row)
            if row['boot_id']:
                boot=row['boot_id']
            has_completed=(attempt/'completed.txt').is_file()
            unchanged=all(phase.get('com.samsung.tv.CSSP',{}).get('version')==required_cssp
                          for phase in package_rows.values())
            if has_completed and rc==0 and physical and row['boot_id'] and unchanged:
                valid+=1
                row.update(valid=True,decision='valid')
            elif physical and (update_issues:=[issue for issue in issues if re.fullmatch(r'(system|user|rpm) changed during boot or measurement',issue)]):
                if not row['boot_id'] or any('unexpected class' in line or 'Repeated D-state SIGKILL' in line for line in tail):
                    raise RuntimeError('Cannot verify package change on the same boot or health gate failed')
                row['install_timing']=get_update_timing(attempt,board,boot)
                allowed=set(update_issues)|{'G or collector checks flagged this boot; see issues.txt',
                                            'failed unit list changed','service restart counters increased; review G-nonzero',
                                            'OUTPUT changed G'}
                if row['install_timing']['decision']=='post-isolation' and all(issue in allowed for issue in issues):
                    row.update(counted=False,decision='exclude: installation completed after isolation')
                    if not unchanged:
                        raise RuntimeError('CSSP cohort version changed')
                else:
                    raise RuntimeError('App update requires PM review')
            elif physical and any(stages[key]=='FAIL' for key in ('A-P1','E-P1')) and all(stages[key]=='PASS' for key in ('B-P2','E-P2')) and stages['R3-stream-gate'].startswith('PASS') and all(
                issue in {'P1 or P2 failed; E skipped','failed unit list changed',
                          'service restart counters increased; review G-nonzero','OUTPUT changed G'} for issue in issues
            ):
                row['decision']='counted invalid: P1 failure'
            elif physical and not early_timeout and any('TimeoutExpired' in line and 'timed out' in line for line in tail[-3:]) and (attempt/'A-HDMI1-once.txt').exists() is False and (attempt/'A-id.txt').exists():
                early_timeout=True
                row['decision']='counted invalid: first early identity timeout'
            else:
                raise RuntimeError('Collector stopped or validity gate failed: '+row['last_output'])
            counted+=int(row['counted'])
            print(json.dumps(row,ensure_ascii=False),flush=True)
        outcome=f'{valid} valid, {counted} counted, {sum(row["physical"] for row in results)} physical'
    except Exception as exc:
        outcome=f'STOP: {exc}'
        if results and 'decision' not in results[-1]:
            results[-1]['decision']=outcome
        raise
    finally:
        (WORK/f'cohort-{board}.json').write_text(json.dumps({'result':outcome,'settle_cssp':required_cssp,'attempts':results},ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':
    main(sys.argv[1], '--profile' in sys.argv[2:])
