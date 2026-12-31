"""Resume the reviewed D/A cohorts under v7.6 without changing the kit."""
from pathlib import Path
import re
import subprocess
import sys
from types import SimpleNamespace

sys.path.append('.0021g')
from workflow import helpers
import collect_u7 as u7
from v76_rules import CATALOG, export, p2_failures, read
import json

WORK=Path('.0021h')
DPM='OUTPUT changed only by DPM jumps'
SKIPPED='P1 or P2 failed; E skipped'
G_GATE='G or collector checks flagged this boot; see issues.txt'


def saved_status(board):
    prior=json.loads(Path(f'.0021g/cohort-{board}.json').read_text())
    first, second=prior['attempts']
    assert (first['attempt'],second['attempt'])==(1,2)
    assert not first['counted'] and second['counted'] and second['boot_id']
    if board=='13':
        assert all(second['P'][key]=='PASS' for key in ('A-P1','E-P1','B-P2','E-P2'))
        second.update(valid=True,decision='valid: PM v7.6 catalog-only adjudication')
    else:
        assert second['P']['B-P2']=='FAIL'
        second.update(media_failure=True,decision='invalid counted: media-server P2 (PM v7.6)')
    return prior['settle_cssp'],[first,second]


def first_line(path):
    return next(iter(read(path).splitlines()), 'missing')


def capture_row(attempt, n, rc, log):
    timeline=read(attempt/'timeline.log')
    row={'attempt':n,'physical':'authorized reboot ' in timeline,'counted':'authorized reboot ' in timeline,
         'valid':False,'collector_exit':rc,'boot_id':first_line(attempt/'G-postflight.txt'),
         'P':{key:first_line(attempt/f'{key}.txt') for key in ('A-P1','E-P1','B-P2','E-P2','R3-stream-gate')},
         'issues':read(attempt/'issues.txt').splitlines(),
         'last_output':read(log).splitlines()[-1] if read(log).strip() else 'no collector output'}
    row['packages']={}
    for phase in ('A','G'):
        found={}
        for group in ('system','user'):
            for line in read(attempt/f'{phase}-{group}.txt').splitlines():
                parts=line.split('|')
                if len(parts)==4 and parts[0] in ('com.samsung.tv.CSSP','com.samsung.tv.CSAccount'):
                    found[parts[0]]={'version':parts[1],'installed_time':parts[3]}
        row['packages'][phase]=found
    if not re.fullmatch(r'[0-9a-f-]{36}',row['boot_id']):
        row['boot_id']=None
    return row


def decide(attempt,row,cssp):
    p=row['P']
    catalog_path=attempt/'G-v76-catalog.json'
    rules=json.loads(read(catalog_path)) if catalog_path.is_file() else {}
    row['catalog']=rules.get('catalog')
    media=p2_failures(attempt)
    row['media_failure']=bool(media['media'])
    row['media']=media['media']
    if not row['physical']:
        return 'no physical measurement boot'
    completed=(attempt/'completed.txt').is_file()
    same=all(data.get('com.samsung.tv.CSSP',{}).get('version')==cssp for data in row['packages'].values())
    fixed=SimpleNamespace(args=SimpleNamespace(ready_hdmi1=True,ready_userguide=False),out=attempt)
    blockers=[issue for issue in row['issues'] if issue not in [*rules.get('allowed_issues',[]),DPM]
              and not u7.review_only(fixed,issue)]
    if completed and row['collector_exit']==0 and row['boot_id'] and same and not blockers:
        row['valid']=True
        return 'valid'
    p1_ok=all(p[key]=='PASS' for key in ('A-P1','E-P1'))
    p2_ok=all(p[key]=='PASS' for key in ('B-P2','E-P2'))
    stream_ok=p['R3-stream-gate'].startswith('PASS')
    if (row['boot_id'] and same and stream_ok and p1_ok and media['media_class_only']
        and SKIPPED in blockers and set(blockers)<={SKIPPED}):
        return 'invalid counted: media-server P2'
    if (row['boot_id'] and same and stream_ok and p2_ok and any(p[k]=='FAIL' for k in ('A-P1','E-P1'))
        and SKIPPED in blockers and set(blockers)<={SKIPPED}):
        return 'invalid counted: P1'
    if row['boot_id'] and same and p1_ok and p2_ok and stream_ok and rules.get('isolation_est_s') is not None:
        changes=set(rules['changes'].get('system',[]))|set(rules['changes'].get('user',[]))
        if rules['catalog']['matched']:
            changes.discard(CATALOG)
        allowed={G_GATE,'system changed during boot or measurement','user changed during boot or measurement'}
        if changes and set(blockers)<=allowed and not rules['changes'].get('rpm'):
            ends={event['package']:event['uptime_s'] for event in rules['events'] if event['result']=='SUCCESS'}
            if all(ends.get(pkg,-1)>rules['isolation_est_s']+2 for pkg in changes):
                row['counted']=False
                return 'exclude: app installation completed after isolation'
    return 'STOP: '+(' / '.join(blockers) or row['last_output'])


def main(board):
    cssp,rows=saved_status(board)
    valid=sum(row['valid'] for row in rows)
    counted=sum(row['counted'] for row in rows)
    media_total=sum(bool(row.get('media_failure')) for row in rows)
    _,_,_,suffix=helpers.PLANS[board]
    build='T-X24ULJAKUC-0101-PERF-'+suffix
    serial=f'192.168.108.{board}:26101'
    src=Path('.r3/u11')/serial.replace(':','_')/build
    helpers.capture.WORK=WORK
    result='STOP: interrupted'
    try:
        prior=helpers.Recorder(board,f'pre-{board}',rows[-1]['boot_id'])
        if prior.peers('peer')!='0':
            raise RuntimeError('Initial same-boot identity/UID gate')
        prior.identify()
        for n in range(3,9):
            if counted>=5 or valid>=3 or media_total>=3:
                break
            target=src/f'attempt-{n:02d}'
            if target.exists():
                raise RuntimeError(f'Attempt directory already exists: {target}')
            print(f'.{board} attempt {n:02d} starting',flush=True)
            log=WORK/f'measure-{board}-attempt-{n:02d}.log'
            command=[sys.executable,'-B','-u',str(WORK/'measure.py'),'--serial',serial,
                     '--expected-build',build,'--workstation','192.168.107.10',
                     '--tolerate-output-jumps','DPM-ALLOW,DPM-DENY','--max-attempts','8','--p2-exempt','netflix-app']
            with log.open('w') as stream:
                rc=subprocess.run(command,stdout=stream,stderr=subprocess.STDOUT).returncode
            row=capture_row(target,n,rc,log)
            verdict=decide(target,row,cssp)
            row['decision']=verdict
            rows.append(row)
            valid+=int(row['valid'])
            counted+=int(row['counted'])
            media_total+=int(row.get('media_failure',False))
            print(json.dumps(row,ensure_ascii=False),flush=True)
            export(WORK/f'cohort-{board}-progress.json',dict(attempts=rows,valid=valid,counted=counted,media_failures=media_total))
            if verdict.startswith('STOP') or not row['physical']:
                result=verdict
                break
        else:
            result='physical-boot cap reached'
        if result=='STOP: interrupted':
            result=('STOP: three media-server P2 failures' if media_total>=3 else
                    'completed' if valid>=3 else 'counted-boot cap reached')
    except Exception as exc:
        result=f'STOP: {exc}'
        raise
    finally:
        export(WORK/f'cohort-{board}.json',dict(result=result,settle_cssp=cssp,attempts=rows,
                                             valid=valid,counted=counted,media_failures=media_total))


if __name__=='__main__':
    main(sys.argv[1])
