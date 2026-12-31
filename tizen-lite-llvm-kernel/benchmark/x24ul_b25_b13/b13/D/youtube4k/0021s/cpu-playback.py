"""Collect v7.16 pre-drop CPU counters plus the v7.9 4K memory samples."""

import argparse
import csv
import json
from pathlib import Path
import re
import sys
import time

sys.path.insert(0,'.0021k')
import board
import collect
import sample
from capture import now
from hdmi_baseline import drive
from tv_state import SOURCE_READ, is_hdmi1

CPU = r"""
set -e
test "$(id -u)" = 0
printf 'BOOT|'; cat /proc/sys/kernel/random/boot_id
printf 'UP|'; cut -d ' ' -f1 /proc/uptime
printf 'HZ|'; getconf CLK_TCK
grep -E '^cpu[0-3]? ' /proc/stat
printf 'LOAD|'; cat /proc/loadavg
echo PROC_STAT
cat /proc/[0-9]*/stat 2>/dev/null || true
for p in $(ps -e -o pid,comm | awk 'tolower($2) ~ /cobalt/ {print $1}'); do
  printf 'THREADS|%s\n' "$p"
  cat /proc/$p/task/*/stat 2>/dev/null || true
done
printf 'END_UP|'; cut -d ' ' -f1 /proc/uptime
"""
DROP = r"""
set -e
printf 'DROP_BEGIN|'; cut -d ' ' -f1 /proc/uptime
echo 3 > /proc/sys/vm/drop_caches
printf 'DROP_END|'; cut -d ' ' -f1 /proc/uptime
"""
MEMORY = sample.MEMORY.replace('echo 3 > /proc/sys/vm/drop_caches',DROP.strip().removeprefix('set -e\n'))
STAT = re.compile(r'^(\d+) \((.*)\) (\S+ .*)$')
CPUS = ('cpu','cpu0','cpu1','cpu2','cpu3')


def configure(image):
    paths=Path('.0021u')
    board.WORK=paths
    board.helpers.capture.WORK=paths
    if image!='D':
        sys.path.append('.0021q')
        from phase import WORK,use_image
        record=json.loads((WORK/image/'step0/result.json').read_text())
        use_image(image,record['build'])
    return paths


def process(line):
    match=STAT.fullmatch(line)
    if not match:
        raise ValueError('Malformed process or task stat row')
    pid,name,rest=match.groups()
    fields=rest.split()
    return (int(pid),int(fields[19])),(name,int(fields[11])+int(fields[12]))


def parse(raw):
    meta={}
    cpus={}
    proc={}
    threads={}
    current=None
    for line in raw.splitlines():
        if line == 'PROC_STAT':
            current=proc
        elif line.startswith('THREADS|'):
            current=threads.setdefault(int(line.split('|',1)[1]),{})
        elif '|' in line and not STAT.match(line):
            key,value=line.split('|',1)
            meta[key]=value
        elif line.startswith('cpu ') or re.match(r'^cpu[0-3] ',line):
            name,*values=line.split()
            cpus[name]=tuple(int(x) for x in values[:8])
        elif current is not None:
            key,value=process(line)
            current[key]=value
    if not {'BOOT','UP','HZ','LOAD','END_UP'}<=meta.keys() or set(cpus)!=set(CPUS) or not proc:
        raise ValueError('CPU receipt is missing clock, CPU rows, load or process data')
    return dict(boot=meta['BOOT'],up=float(meta['UP']),end=float(meta['END_UP']),
                hz=int(meta['HZ']),load=meta['LOAD'],cpu=cpus,proc=proc,threads=threads)


def cpu_read(r,label):
    cmd=CPU.strip()
    packet=('(\n'+cmd+'\n) 2>&1; r=$?; echo; echo STATUS=$r').encode()
    if collect.shell_request(packet) is None:
        raise ValueError('CPU read does not fit the inline SDB transport')
    collect.SDB=r.sdb
    start=now()
    raw=collect.sh(cmd,12)
    receipt=parse(raw)
    if receipt['boot']!=r.boot:
        raise RuntimeError('CPU receipt crossed boot boundary')
    r.record(label,start,cmd,0,raw,str(receipt['up']),r.boot,0)
    return receipt


def drop_time(raw):
    stamps=[float(re.search(rf'(?m)^DROP_{tag}\|([\d.]+)$',raw)[1]) for tag in ('BEGIN','END')]
    if stamps[1]<stamps[0]:
        raise ValueError('Cache-drop clock reversed')
    return dict(drop_begin_s=stamps[0],drop_end_s=stamps[1],drop_time_s=round(stamps[1]-stamps[0],3))


def busy(first,last):
    widths=[b-a for a,b in zip(first,last)]
    if any(width<0 for width in widths) or not sum(widths):
        raise ValueError('CPU counters restarted or elapsed ticks missing')
    return (sum(widths)-widths[3]-widths[4])*100/sum(widths)


def interval(first,last):
    delta_s=last['up']-first['up']
    hz=last['hz']
    if delta_s<=0 or first['boot']!=last['boot'] or first['hz']!=hz or hz<=0:
        raise ValueError('The CPU clock or boot changed')
    rates=[]
    cobalt=0.0
    active_cobalt=False
    for key,(name,ticks) in last['proc'].items():
        previous=first['proc'].get(key)
        if previous is None:
            if key[1]/hz<first['up']:
                continue
            prior_ticks=0
        else:
            prior_ticks=previous[1]
        if ticks<prior_ticks:
            continue
        rate=(ticks-prior_ticks)*100/(delta_s*hz)
        rates.append(dict(pid=key[0],comm=name,one_core_pct=rate))
        if 'cobalt' in name.lower():
            active_cobalt=True
            cobalt+=rate
    rates.sort(key=lambda item:(-item['one_core_pct'],item['pid']))
    return dict(duration_s=delta_s,**{cpu:busy(first['cpu'][cpu],last['cpu'][cpu]) for cpu in CPUS},
                cobalt_one_core_pct=cobalt if active_cobalt else None,top5=rates[:5])


def baseline():
    run=board.case('13',1)
    boot=json.loads((run/'ready.json').read_text())['boot_id']
    r=board.helpers.Recorder('13',run.name+'/baseline',boot)
    if r.peers('peer')!='0':
        raise RuntimeError('T0 root or SDB peer changed')
    board.helpers.usb_check(r,board.usb_baseline('13'))
    board.network(r,'T0-network')
    hdmi=json.loads((run/'hdmi-ready.json').read_text())
    source=board.helpers.get(r,'T0-source',SOURCE_READ)
    if hdmi['boot_id']!=boot or not is_hdmi1(source):
        raise RuntimeError('T0 HDMI1 confirmation missing or source changed')
    cpu=cpu_read(r,'T000-cpu')
    raw=board.helpers.get(r,'T0-memory',MEMORY%'cat /proc/meminfo',15)
    up,total,available=sample.parse_memory(raw)
    drop=drop_time(raw)
    if not (600<=cpu['up']<=cpu['end']<=drop['drop_begin_s']<=drop['drop_end_s']<=up):
        raise RuntimeError('T0 CPU and cache-drop receipts out of order')
    data=dict(boot_id=boot,uptime_s=up,vd_total_pss_kib=total,memavailable_kib=available,
              workstation_time=now(),cpu_uptime_s=cpu['up'],**drop)
    board.save(run/'baseline.json',data)
    print(json.dumps(data),flush=True)


def capture(reply,target_gap):
    anchor=time.monotonic()
    anchor_at=now()
    run=board.case('13',1)
    t0=json.loads((run/'baseline.json').read_text())
    r=board.helpers.Recorder('13',run.name+'/playback',t0['boot_id'])
    rows=[]
    results=[]
    try:
        first=cpu_read(r,'P000-cpu')
        clocks=drop_time(board.helpers.get(r,'P000-drop',DROP,10))
        if first['end']>clocks['drop_begin_s']:
            raise RuntimeError('Playback-start CPU receipt extends into drop_caches')
        board.save(run/'playback-anchor.json',dict(boot_id=r.boot,workstation_time=anchor_at,
                   board_uptime_s=first['up'],anchor_reply=reply,t0_gap_s=first['up']-t0['uptime_s'],
                   target_t0_gap_s=target_gap,
                   **clocks))
        with (run/'samples.csv').open('w',newline='') as file:
            writer=csv.DictWriter(file,fieldnames=sample.COLUMNS,lineterminator='\n')
            writer.writeheader()
            for target in range(30,301,30):
                time.sleep(max(0,anchor+target-time.monotonic()))
                label=f'T{target:03d}'
                elapsed=time.monotonic()-anchor
                current=cpu_read(r,label+'-cpu')
                raw=board.helpers.get(r,label+'-memory',MEMORY%"grep '^MemAvailable:' /proc/meminfo",15)
                up,total,avail=sample.parse_memory(raw)
                this_drop=drop_time(raw)
                if not first['end']<=clocks['drop_begin_s']<=clocks['drop_end_s']<=current['up']<=current['end']<=this_drop['drop_begin_s']:
                    raise RuntimeError('CPU sampling and cache-drop receipts out of order')
                window=dict(target_s=target,first_s=first['up'],last_s=current['up'],**clocks,
                            **interval(first,current))
                results.append(window)
                board.save(run/'cpu-windows.json',results)
                pss,pid=sample.cobalt(r,label)
                row=dict(target_s=target,elapsed_host_s=round(elapsed,3),uptime_s=up,
                         vd_total_pss_kib=total,memavailable_kib=avail,cobalt_pss_kib=pss,
                         cobalt_pids=' '.join(pid),status='complete' if pss is not None else 'Cobalt PSS unverified')
                writer.writerow(row)
                file.flush()
                rows.append(row)
                first,clocks=current,this_drop
                board.helpers.get(r,label+'-decoder-kernel',sample.DECODE_KERNEL,8)
                if target in (30,150,300):
                    r.one(label+'-decoder-dlog',sample.DECODE_DLOG,10)
                print(f'.13 {target}s {row["status"]} CPU {window["cpu"]:.2f}%',flush=True)
        board.save(run/'playback-result.json',dict(status='complete',samples=len(rows),
                   cobalt_samples=sum(row['cobalt_pss_kib'] is not None for row in rows),
                   cpu_samples=len(results),final_drop=this_drop,finished_at=now()))
    except Exception as exc:
        board.save(run/'playback-result.json',dict(status='STOP',samples=len(rows),exception=str(exc),finished_at=now()))
        raise


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('image',choices=('D','O2'))
    cli.add_argument('action',choices=('baseline','playback'))
    cli.add_argument('--reply',default='用户确认已开始播放')
    cli.add_argument('--target-gap-s',type=int,default=300)
    opts=cli.parse_args()
    configure(opts.image)
    if opts.action=='baseline':
        drive('13',1)
        baseline()
    else:
        capture(opts.reply,opts.target_gap_s)
