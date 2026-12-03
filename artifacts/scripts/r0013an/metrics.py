"""Analyze PM's L1, L2 and playback criteria from saved boot evidence."""
import argparse
from collections import Counter
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
from statistics import median, quantiles

def ensure(ok, message):
    if not ok:raise ValueError(message)

def time_of(line):
    return Decimal(re.search(r':\s+(\d+\.\d+)\s+[A-Z]/',line)[1])

def hashfile(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def launches(lines,pid):
    return ([l for l in lines if 'app_launcher:' in l and 'Request cmd(0:APP_START): appid(org.tizen.tv-viewer)' in l],
            [l for l in lines if 'tv-viewer:' in l and 'ui_app_resume' in l and re.search(r'\(P\s*'+pid+r',',l)])

def l2(path):
    lines=path.read_text().splitlines()
    old=re.fullmatch(r'OLD (\d+)',lines[0])[1]
    pid=re.search(r'successfully launched pid = (\d+)', '\n'.join(lines))[1]
    ensure(pid!=old,'previous process reused')
    term=[i for i,l in enumerate(lines) if 'Request cmd(133:APP_TERMINATE): appid(org.tizen.tv-viewer)' in l]
    ensure(term and any('Terminate appId: org.tizen.tv-viewer' in l for l in lines),'missing graceful termination')
    # A rolling log can also contain the prior trial. Rebase on this termination.
    block=lines[term[-1]:]
    pre=[l for l in block if '[PROC_PRELAUNCH] org.tizen.tv-viewer|' in l]
    sig=[l for l in block if '[APP_LAUNCH_REQUEST_SIGNAL] '+pid+'|org.tizen.tv-viewer|' in l]
    starts,resumes=launches(block,pid)
    ensure(all(len(x)==1 for x in (pre,sig,starts,resumes)),'event multiplicity')
    end=time_of(resumes[0]); start=time_of(starts[0])
    ensure(time_of(block[0])<time_of(pre[0])<=time_of(sig[0])<start<end, 'incorrect event order')
    gone=any(l.strip()=='PRELAUNCH_PID' for l in lines) or any(f'pid({old}), status(0)' in l for l in block)
    ensure(gone,'old PID exit unproved')
    return dict(old_pid=old,new_pid=pid,start=str(start),resume=str(end),seconds=float(end-start),sha256=hashfile(path))

def l1(folder):
    p=folder/'l1-launch.txt'; lines=p.read_text().splitlines()
    before=lines[lines.index('PRIOR')+1:lines.index('CALL')]
    out=dict(boot=folder.name,evidence=str(p.name),sha256=hashfile(p),prior=before)
    pid=re.search(r'successfully launched pid = (\d+)',p.read_text())
    existing=[l.strip() for l in before if re.fullmatch(r'\s*\d+\s*',l)]
    if existing or any('result: running' in l for l in before):
        return dict(out,verdict='EXCLUDED_EXISTING_PROCESS')
    if any('PROC_PRELAUNCH' in l and 'org.tizen.tv-viewer' in l for l in lines):return dict(out,verdict='EXCLUDED_PRELAUNCH')
    if not pid:return dict(out,verdict='MISSING_LAUNCH_PID')
    starts,resumes=launches(lines,pid[1])
    if len(starts)!=1 or len(resumes)!=1:return dict(out,verdict='CLOCK_EVENTS_INCOMPLETE')
    # A filter with no hits cannot certify a since-boot negative when the log ring wrapped.
    evidence=folder/'l1-log-coverage.txt'
    if not evidence.is_file() or 'SINCE_BOOT_COMPLETE' not in evidence.read_text():return dict(out,verdict='SINCE_BOOT_COVERAGE_UNPROVED')
    ensure(time_of(starts[0])<time_of(resumes[0]),'launch timing')
    return dict(out,verdict='QUALIFIED',seconds=float(time_of(resumes[0])-time_of(starts[0])))

def playback(folder):
    decoder=(folder/'an-play-decoder.txt').read_text().splitlines()
    eos=(folder/'an-play-eos.txt').read_text().splitlines()
    start,=[l for l in decoder if 'DvdeCodecStart' in l and 'END: STREAMON' in l]
    finish,=[l for l in eos if 'intercepted EOS event on the sinkpad of video sink' in l]
    begin,end=map(time_of,(start,finish))
    pids=[re.search(r'\(P\s*(\d+),',l)[1] for l in (start,finish)]
    ensure(pids[0]==pids[1],'different media processes')
    home=(folder/'an-play-home.txt').read_text()
    ensure('TA_native-home' in home,'Home focus unverified')
    raw=(folder/'an-play-cpu.txt').read_text()
    points=[(Decimal(t),list(map(int,counts.split()))[:8]) for t,counts in
            re.findall(re.escape(folder.name)+r'\s+(\d+\.\d+) [\d.]+\s+cpu\s+([\d ]+)',raw)]
    ensure(len(points)>=61 and all(len(v)==8 for _,v in points),'missing CPU counters')
    # Use complete interior intervals only. One sample-period of slack at each marker
    # also avoids mixing the two boot-relative clock readings at subsecond precision.
    complete=[(t,c) for t,c in points if begin+10<=t<=end-10]
    gaps=[float(t2-t1) for (t1,_),(t2,_) in zip(complete,complete[1:])]
    ensure(gaps and min(gaps)>=8 and max(gaps)<=12,'irregular CPU cadence')
    diffs=[b-a for a,b in zip(complete[0][1],complete[-1][1])]
    ensure(all(x>=0 for x in diffs) and sum(diffs)>0,'CPU counter continuity')
    return dict(boot=folder.name,media_pid=pids[0],streamon=str(begin),video_sink_eos=str(end),elapsed_s=float(end-begin),
                functional='PASS' if 567<=end-begin<=693 else 'REVIEW_DURATION',drops='unavailable',
                cpu_busy_pct=100*(sum(diffs)-diffs[3]-diffs[4])/sum(diffs),cpu_jiffy_deltas=diffs,
                cpu_uptime=[str(complete[0][0]),str(complete[-1][0])],intervals=len(gaps),raw_samples=len(points),
                interval_range_s=[min(gaps),max(gaps)],home=home.strip().splitlines()[-1])

def run(root,qb):
    folder=root/qb
    relaunch={}
    for p in folder.glob('*/0013am/app-[1-9].txt'):
        relaunch[int(p.stem.split('-')[-1])]=l2(p)
    result={'L1':[l1(p.parent) for p in sorted(folder.glob('*/l1-launch.txt'),key=lambda p:p.stat().st_mtime)],
            'L2':relaunch}
    if all(i in relaunch for i in range(1,6)):
        first=[relaunch[i]['seconds'] for i in range(1,6)]
        q=quantiles(first,n=4,method='inclusive')
        result['L2_first_five']={'n':5,'median':median(first),'IQR':q[2]-q[0]}
    result['play']=[playback(p.parent) for p in folder.glob('*/an-play-home.txt')]
    return result
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('root',type=Path);parser.add_argument('qb')
    args=parser.parse_args()
    print(json.dumps(run(args.root,args.qb),indent=2))
