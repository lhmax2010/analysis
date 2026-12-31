"""Resume D after the clock exclusion; start a new A no-drive cohort."""
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import subprocess
import sys

sys.path.extend(('.0021g','.0021h'))
from workflow import helpers
from v76_rules import export
source=spec_from_file_location('cohort_v76','.0021h/cohort.py')
v76=module_from_spec(source)
source.loader.exec_module(v76)

WORK=Path('.0021i')


def seed(board):
    old=json.loads(Path(f'.0021h/cohort-{board}.json').read_text())
    assert old['attempts'][-1]['attempt']==3
    boot=old['attempts'][-1]['boot_id']
    if board=='13':
        rows=old['attempts']
        assert rows[1]['valid'] and not rows[-1]['valid'] and not rows[-1]['media_failure']
        rows[-1].update(counted=False,decision='exclude: first P2 sample at 541.51 s (PM v7.7)')
        return old['settle_cssp'],rows,boot,4,Path('.r3/u11')
    return old['settle_cssp'],[],boot,1,Path('.r3/u11/0021i-no-usb')


def baseline_dir(board):
    return (helpers.BASE/'b25/USB-BASELINE-v7.7' if board=='25'
            else helpers.BASE/'b13/D/step0/reconnected')


def run(board):
    cssp,rows,boot,first,out_dir=seed(board)
    valid=sum(row['valid'] for row in rows)
    counted=sum(row['counted'] for row in rows)
    media_total=sum(bool(row.get('media_failure')) for row in rows)
    _,_,_,suffix=helpers.PLANS[board]
    build='T-X24ULJAKUC-0101-PERF-'+suffix
    serial=f'192.168.108.{board}:26101'
    src=out_dir/serial.replace(':','_')/build
    helpers.capture.WORK=WORK
    result='STOP: interrupted'
    try:
        prior=helpers.Recorder(board,f'pre-{board}',boot)
        if prior.peers('peer')!='0':
            raise RuntimeError('Initial same-boot identity/UID gate')
        prior.identify()
        expected=(baseline_dir(board)/'usb.txt').read_text()
        if sorted(helpers.get(prior,'usb',helpers.USB).splitlines())!=sorted(expected.splitlines()):
            raise RuntimeError('Pre-reboot USB inventory differs from the v7.7 baseline')
        for n in range(first,9):
            if counted>=5 or valid>=3:
                break
            target=src/f'attempt-{n:02d}'
            if target.exists():
                raise RuntimeError(f'Attempt directory already exists: {target}')
            print(f'.{board} attempt {n:02d} starting',flush=True)
            log=WORK/f'measure-{board}-attempt-{n:02d}.log'
            command=[sys.executable,'-B','-u',str(WORK/'measure.py'),'--serial',serial,
                     '--expected-build',build,'--workstation','192.168.107.10',
                     '--tolerate-output-jumps','DPM-ALLOW,DPM-DENY','--max-attempts','8','--p2-exempt','netflix-app',
                     '--p2-start-slack','3.5','--output-dir',str(out_dir)]
            with log.open('w') as stream:
                rc=subprocess.run(command,stdout=stream,stderr=subprocess.STDOUT).returncode
            row=v76.capture_row(target,n,rc,log)
            verdict=v76.decide(target,row,cssp)
            cpu_file=target/'G-v77-media-cpu.json'
            cpu=json.loads(cpu_file.read_text()) if cpu_file.is_file() else {}
            row['media_cpu']=cpu
            if row.get('media_failure') or any(val.get('confirmed_above_10') for val in cpu.values()):
                row['media_failure']=True
                row['valid']=False
                row['counted']=row['physical']
                verdict='STOP: v7.7 media-server exceeded 10% of one core'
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
            result='completed' if valid>=3 else 'counted-boot cap reached'
    except Exception as exc:
        result=f'STOP: {exc}'
        raise
    finally:
        export(WORK/f'cohort-{board}.json',dict(result=result,serial=serial,build=build,output_dir=str(out_dir),
              settle_cssp=cssp,attempts=rows,valid=valid,counted=counted,media_failures=media_total))


if __name__=='__main__':
    run(sys.argv[1])
