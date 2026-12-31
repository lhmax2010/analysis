"""Collect T0 and the 30–300 s v7.9 playback samples without app actions."""
import csv
import json
from pathlib import Path
import re
import sys
import time

from board import case, helpers, network, save, usb_baseline
from capture import now
from render import vd_totals
from tv_state import SOURCE_READ, is_hdmi1

MEMORY = r"""
set -e
echo 3 > /proc/sys/vm/drop_caches
printf 'MEM_UPTIME|'; cat /proc/uptime
echo VD_MEMPS_TOTAL
vd_memps | awk '/^[[:space:]]*TOTAL:/ {print; if (getline>0) print}'
echo MEMINFO
%s
echo TOP
top -b -n 1 | head -n 15
"""
APP = "ps -e -o pid,comm | awk 'tolower($2) ~ /cobalt|youtube/ {print $1, $2}'"
COLUMNS=('target_s','elapsed_host_s','uptime_s','vd_total_pss_kib','memavailable_kib','cobalt_pss_kib','cobalt_pids','status')

DECODE_KERNEL = r"""
dmesg | grep -Ei 'SOC_VDEC|v4l2|SOC_DRM_VIDEO|AV1|VP9' |
grep -Ei 'InHRes|cur_frame|key.frame|resolut|width|height|source.change|video.info' |
grep -Eiv 'https?://|token|cookie|authorization|account|secure_log' | tail -85
true
"""
DECODE_DLOG = r"""
dlogutil -d -b main -v threadtime -t 11000 '*:V' 2>/dev/null |
grep -Ei '(cobalt|vdec|decoder|videodec|player).*(resolut|video.size|width|height|3840|2160|2560|1440)' |
grep -Eiv 'https?://|token|cookie|authorization|account|secure_log' | cut -c1-340 | tail -40
true
"""


def parse_memory(raw):
    clock=re.search(r'(?m)^MEM_UPTIME\|([\d.]+)',raw)
    available=re.search(r'(?m)^MemAvailable:\s+(\d+) kB$',raw)
    top=raw.partition('\nTOP\n')[2].splitlines()
    if not clock or not available or len(top)<15:
        raise ValueError('Samples missing kernel clock, MemAvailable or 15 top lines')
    return float(clock[1]),int(vd_totals(raw)['PSS']),int(available[1])


def cobalt(r,label):
    app=helpers.get(r,label+'-youtube-processes',APP)
    pids=[]
    total=0
    absent=[]
    for line in app.splitlines():
        m=re.fullmatch(r'(\d+)\s+(\S+)',line.strip())
        if not m or 'cobalt' not in m[2].lower():
            continue
        pid=m[1]
        raw=helpers.get(r,label+'-cobalt-'+pid,
                        f"cat /proc/{pid}/comm; readlink /proc/{pid}/exe; cat /proc/{pid}/smaps_rollup")
        pss=re.search(r'(?m)^Pss:\s+(\d+) kB$',raw)
        if not pss or not raw.splitlines() or 'cobalt' not in raw.splitlines()[0].lower():
            absent.append(pid)
        else:
            pids.append(pid)
            total+=int(pss[1])
    return (total if pids and not absent else None),pids


def t0(board,n):
    folder=case(board,n)
    boot=json.loads((folder/'ready.json').read_text())['boot_id']
    r=helpers.Recorder(board,folder.name+'/baseline',boot)
    if r.peers('peer')!='0':
        raise RuntimeError('T0 root or SDB peer changed')
    helpers.usb_check(r,usb_baseline(board))
    network(r,'T0-network')
    hdmi=json.loads((folder/'hdmi-ready.json').read_text())
    source=helpers.get(r,'T0-source',SOURCE_READ)
    if hdmi['boot_id']!=boot or not is_hdmi1(source):
        raise RuntimeError('T0 HDMI1 confirmation missing or source changed')
    raw=helpers.get(r,'T0-memory',MEMORY%'cat /proc/meminfo',12)
    up,total,avail=parse_memory(raw)
    if up<600:
        raise RuntimeError('Baseline before 600 seconds')
    data=dict(boot_id=boot,uptime_s=up,vd_total_pss_kib=total,memavailable_kib=avail,
              workstation_time=now(),status='T0 captured')
    save(folder/'baseline.json',data)
    print(json.dumps(data,ensure_ascii=False),flush=True)


def capture(board,n):
    # Start on receipt of the operator's playback confirmation.
    anchor=time.monotonic()
    anchor_at=now()
    folder=case(board,n)
    boot=json.loads((folder/'baseline.json').read_text())['boot_id']
    r=helpers.Recorder(board,folder.name+'/playback',boot)
    rows=[]
    try:
        rc, uid, _, uptime = r.one('playback-anchor','id -u',5)
        if rc!=0 or uid.strip()!='0':
            raise RuntimeError('Playback UID or boot could not be verified')
        save(folder/'playback-anchor.json',dict(boot_id=boot,workstation_time=anchor_at,
             board_uptime_s=float(uptime),anchor_reply='operator confirmation'))
        seen=[]
        with (folder/'samples.csv').open('w',newline='') as output:
            records=csv.DictWriter(output,fieldnames=COLUMNS,lineterminator='\n')
            records.writeheader()
            for target in range(30,301,30):
                time.sleep(max(0,anchor+target-time.monotonic()))
                label=f'T{target:03d}'
                elapsed=time.monotonic()-anchor
                raw=helpers.get(r,label+'-memory',MEMORY%"grep '^MemAvailable:' /proc/meminfo",12)
                up,total,avail=parse_memory(raw)
                pss,pid=cobalt(r,label)
                row=dict(target_s=target,elapsed_host_s=round(elapsed,3),uptime_s=up,vd_total_pss_kib=total,
                         memavailable_kib=avail,cobalt_pss_kib=pss,cobalt_pids=' '.join(pid),
                         status='complete' if pss is not None else 'Cobalt PSS unverified')
                records.writerow(row)
                output.flush()
                rows.append(row)
                helpers.get(r,label+'-decoder-kernel',DECODE_KERNEL,8)
                if target in (30,150,300):
                    dlog=r.one(label+'-decoder-dlog',DECODE_DLOG,10)
                    if dlog[0]!=0:
                        (folder/'playback'/(label+'-dlog-unavailable.txt')).write_text(str(dlog[0])+'\n')
                if pid:
                    seen.append(pid)
                print(f'.{board} run {n}: {target}s {row["status"]}',flush=True)
        save(folder/'playback-result.json',dict(status='complete',samples=len(rows),
              cobalt_samples=sum(row['cobalt_pss_kib'] is not None for row in rows),
              cobalt_pid_sets=seen,finished_at=now()))
    except Exception as exc:
        save(folder/'playback-result.json',dict(status='STOP',samples=len(rows),exception=str(exc),finished_at=now()))
        raise


if __name__=='__main__':
    actions={'baseline':t0,'playback':capture}
    actions[sys.argv[1]](sys.argv[2],int(sys.argv[3]))
