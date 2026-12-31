"""Render b13's v7.16 4K receipts separately from the earlier trial."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil
from statistics import fmean
import sys

from cpu_playback import CPUS, board, configure
from playback_report import FIELDS, copy_evidence, plot

CPU_FIELDS=(*CPUS,'cobalt_one_core_pct')
LABELS=('Whole system','Core 0','Core 1','Core 2','Core 3','Cobalt (% of one core)')


def load(root,name,default=None):
    path=root/name
    return json.loads(path.read_text()) if path.is_file() else default


def plot_cpu(dest,windows):
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    fig,(system,cores)=plt.subplots(2,1,figsize=(10.2,6.7),sharex=True,layout='constrained')
    xs=[row['target_s'] for row in windows]
    styles=('#116466','#A45425','#446A99','#625185','#687A48')
    for key,label,style in zip(CPUS,LABELS,styles):
        panel=system if key=='cpu' else cores
        panel.plot(xs,[row[key] for row in windows],marker='o',markersize=4,color=style,label=label)
    system.plot(xs,[row.get('cobalt_one_core_pct') for row in windows],marker='o',markersize=4,
                color='#A45425',label=LABELS[-1])
    for panel in (system,cores):
        panel.set_ylabel('CPU (%)')
        panel.set_ylim(bottom=0)
        panel.grid(axis='y',alpha=.2)
        panel.legend(frameon=False,ncols=2)
        panel.spines[['top','right']].set_visible(False)
    cores.set_xticks(range(30,301,30))
    cores.set_xlabel('End of playback window (s)')
    fig.savefig(dest/'cpu-curves.png',dpi=140)
    plt.close(fig)


def stats_txt(windows,key):
    values=[row[key] for row in windows if row.get(key) is not None]
    if len(values)!=10:
        return '未核实'
    return f'{fmean(values):.2f}% / {max(values):.2f}%'


def record(image):
    paths=configure(image)
    src=board.case('13',1)
    base=board.helpers.BASE/'b13'/image
    out=base/'youtube4k'/'0021s'
    out.mkdir(parents=True,exist_ok=True)
    clip=load(Path('.0021k'),'clip.json')
    shutil.copy2(Path('.0021k')/'clip.json',out/'clip.json')
    if (paths/'D-initial').is_dir() and image=='D':
        copy_evidence(paths/'D-initial',out/'initial')
    with (out/'cpu-playback.py').open('wb') as file:
        file.write((paths/'cpu_playback.py').read_bytes())
    for script in ('report.py','ui_ops.py'):
        if (paths/script).is_file():
            shutil.copy2(paths/script,out/script)
    for script in ('board.py','ui.py','sample.py','hdmi_baseline.py','playback_report.py','decoder.py'):
        shutil.copy2(Path('.0021k')/script,out/script)
    if src.exists():
        pictures={'.png','.jpg','.jpeg','.webp'}
        if any(path.is_file() and path.suffix.lower() in pictures for path in src.rglob('*')):
            raise RuntimeError('Remove all screen captures before copying playback evidence')
        copy_evidence(src,out/'run-01')
    baseline=load(src,'baseline.json')
    anchor=load(src,'playback-anchor.json')
    playback=load(src,'playback-result.json',{})
    operator=load(src,'operator.json',{})
    windows=load(src,'cpu-windows.json',[])
    rows=[]
    if (src/'samples.csv').is_file():
        with (src/'samples.csv').open() as file:
            rows=list(csv.DictReader(file))
    decoded=load(src,'decoder.json',{})
    if rows:
        plot(out,[(baseline,rows,operator)],f'{image} / .13')
    if windows:
        plot_cpu(out,windows)
    report=[f'# {image} / .13 · 0021s YouTube 与 CPU','','## 来源与时序','',
            f'- 同板 Kingston 0951:177f 基线，约定视频 [{clip["title"]}]({clip["url"]})。',
            '- v7.16 CPU 采样先于每一次清缓存。T0 先核实 HDMI1 并等待 60 s。'
            '整机、各核、进程和线程的完整 CPU 收据与命令保留在本次 run-01。']
    if baseline and not anchor:
        report.append(f'- T0 uptime {baseline["uptime_s"]:.2f} s；采得 vd_memps TOTAL PSS '
                      f'{baseline["vd_total_pss_kib"]:,} KiB 和 MemAvailable {baseline["memavailable_kib"]:,} KiB。'
                      f'CPU 先读于 {baseline["cpu_uptime_s"]:.2f} s，清缓存 {baseline["drop_begin_s"]:.2f}–'
                      f'{baseline["drop_end_s"]:.2f} s。没有播放起点，T0 至播放间隔未测。')
    if baseline and anchor:
        report.append(f'- T0 uptime {baseline["uptime_s"]:.2f} s；采样起点 uptime '
                      f'{anchor["board_uptime_s"]:.2f} s；目标间隔 {anchor["target_t0_gap_s"]} s，'
                      f'实测 {anchor["t0_gap_s"]:.2f} s。'
                      '用户打开并开始播放，开始时刻以用户确认和实测 uptime 为准。')
    notes=src/'ui-notes.md'
    if notes.is_file():
        report.extend(['','## 能力验证和按键收据','',notes.read_text().strip()])
    report += ['','## 解码与 Stats for nerds','',
               f'- 播放内存采样 {len(rows)}/10，CPU 窗口 {len(windows)}/10。',
               f'- 解码判定 {decoded.get("result","未核实")}；Current {operator.get("actual_resolution","未核实")}。']
    if operator.get('dropped_pct') is not None:
        report.append(f'- 丢帧 {operator["dropped_frames"]}/{operator["total_frames"]}，{operator["dropped_pct"]:.3f}%。')
    else:
        report.append('- 丢帧数、总帧数及丢帧率未核实。')
    if windows:
        report.extend(['','## CPU 窗口','',
                       '每个窗口由相邻的 CPU 累积计数差得到。P000 在用户确认开始后进行 CPU 快照和一次清缓存，'
                       '使 10 个播放窗口都包含一次清缓存。整机及每核忙碌率排除 idle 和 iowait；'
                       '进程按 PID 和 starttime 匹配，Cobalt 以单核百分比表示，可超过 100%。'
                       '只排序能计算窗口差值的进程。', '',
                       '| 指标 | 10 窗口平均 / 峰值 |','| --- | ---: |'])
        report.extend(f'| {label} | {stats_txt(windows,key)} |' for label,key in zip(LABELS,CPU_FIELDS))
        report += ['', '![CPU 窗口曲线](cpu-curves.png)','',
                   '| 窗口终点（s） | 实测时长（s） | 清缓存开始／结束 uptime（s） | 清缓存耗时（s） | CPU 前五（单核 %） |',
                   '| ---: | ---: | ---: | ---: | --- |']
        for row in windows:
            ranks='，'.join(f'{item["comm"]}（{item["pid"]}）{item["one_core_pct"]:.2f}%'
                           for item in row['top5']).replace('|','/')
            report.append(f'| {row["target_s"]} | {row["duration_s"]:.2f} | '
                          f'{row["drop_begin_s"]:.2f} / {row["drop_end_s"]:.2f} | {row["drop_time_s"]:.2f} | {ranks} |')
        if final:=playback.get('final_drop'):
            report.append(f'\nT300 CPU 快照后的最后一次清缓存为 uptime {final["drop_begin_s"]:.2f}–{final["drop_end_s"]:.2f} s，'
                          '位于最后一个 CPU 窗口之外。')
    if rows:
        report += ['','## 内存','',
                   '![播放窗口内存曲线](memory-curves.png)','',
                   '| 指标 | T0（MiB） | 播放期平均 / 峰值（MiB） |','| --- | ---: | ---: |']
        for key,title in FIELDS:
            values=[int(row[key])/1024 for row in rows if row[key]]
            initial=f'{baseline[key]/1024:.2f}' if key in baseline else '未核实'
            estimate=f'{fmean(values):.2f} / {max(values):.2f}' if len(values)==10 else '未核实'
            report.append(f'| {title} | {initial} | {estimate} |')
    (out/'REPORT.md').write_text('\n'.join(report)+'\n')
    (out/'SHA256SUMS').write_text(''.join(
        f'{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(out)}\n'
        for path in sorted(out.rglob('*')) if path.is_file() and path.name!='SHA256SUMS'))
    print(out)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('image',choices=('D','O2'))
    record(cli.parse_args().image)
