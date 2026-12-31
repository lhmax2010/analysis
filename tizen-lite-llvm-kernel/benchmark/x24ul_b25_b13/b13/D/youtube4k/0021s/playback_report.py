"""Validate the operator's playback receipt and produce portable report curves."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import shutil
from statistics import mean
import sys

from board import case, helpers, network, save, usb_baseline, checkpoint
from capture import now
from decoder import assess

FIELDS=(('vd_total_pss_kib','vd_memps TOTAL PSS'),
        ('memavailable_kib','MemAvailable'),('cobalt_pss_kib','Cobalt PSS'))


def finish(board,n,res,drop,total,exited,response):
    folder=case(board,n)
    boot=json.loads((folder/'baseline.json').read_text())['boot_id']
    playback=json.loads((folder/'playback-result.json').read_text())
    have_counters=drop is not None and total is not None
    if have_counters and not 0<=drop<=total:
        raise ValueError('Dropped and total frames must form a valid counter')
    if (drop is None)!=(total is None) or total==0:
        raise ValueError('Both frame counters must be supplied together with a nonzero total')
    clip=json.loads((Path('.0021k')/'clip.json').read_text())
    decoder=assess(folder)
    save(folder/'decoder.json',decoder)
    complete=playback['status']=='complete' and playback['samples']==10
    decoded=decoder['result']=='verified 3840x2160'
    stats_ok=res.replace('×','x').replace(' ','')=='3840x2160' and have_counters
    status=('valid' if complete and decoded and stats_ok and exited and playback['cobalt_samples']==10
            else '解码 4K 已核实；Stats 缺失' if complete and decoded and not stats_ok
            else '未验证为 4K')
    receipt=dict(board=board,run=n,workstation_time=now(),boot_id=boot,title=clip['title'],url=clip['url'],
                 actual_resolution=res,dropped_frames=drop,total_frames=total,decoder_verdict=decoder['result'],
                 dropped_pct=100*drop/total if have_counters else None,
                 exit_confirmed=exited,operator_response=response,status=status)
    r=helpers.Recorder(board,folder.name+'/post',boot)
    try:
        if r.peers('post-peer')!='0':
            raise RuntimeError('Post-playback SDB or root changed')
        helpers.usb_check(r,usb_baseline(board))
        network(r,'post-network')
        checkpoint(r,'post')
    except Exception as exc:
        receipt.update(status='未验证为 4K', post_check=str(exc))
        save(folder/'operator.json',receipt)
        raise
    receipt['post_check']='PASS'
    save(folder/'operator.json',receipt)
    print(json.dumps(receipt,ensure_ascii=False),flush=True)


def copy_evidence(src,dst):
    dst.mkdir(exist_ok=True,parents=True)
    for p in sorted(src.rglob('*')):
        if not p.is_file():
            continue
        target=dst/p.relative_to(src)
        target.parent.mkdir(exist_ok=True,parents=True)
        if p.stat().st_size>=5_000_000:
            with (dst/'workstation-only.tsv').open('a') as stream:
                stream.write(f'{hashlib.sha256(p.read_bytes()).hexdigest()}\t{p.stat().st_size}\t{p}\n')
            continue
        if p.name in ('peer.txt','pre-peer.txt','post-peer.txt'):
            lines=p.read_text().splitlines()
            if 'Active Internet connections' in '\n'.join(lines):
                target.write_text(''.join(line+'\n' for line in lines[:3]+[x for x in lines[3:] if ':26101 ' in x]))
                continue
        if p.suffix in ('.txt','.jsonl') and p.stat().st_size>60_000:
            (target.parent/(target.name+'.gz')).write_bytes(gzip.compress(p.read_bytes(),mtime=0))
        else:
            shutil.copy2(p,target)


def plot(dst, data, label):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    colours=('#116466','#A45425')
    fig,axes=plt.subplots(len(FIELDS),1,figsize=(10.2,8),sharex=True,layout='constrained')
    fig.suptitle(f'YouTube 4K memory · {label}',fontsize=17,fontweight='bold',x=.068,ha='left')
    for ax,(field,title) in zip(axes,FIELDS):
        for i,(baseline,rows,_) in enumerate(data):
            xs=[float(row['elapsed_host_s']) for row in rows]
            ys=[float(row[field])/1024 if row[field] else float('nan') for row in rows]
            run='Run '+str(i+1)
            ax.plot(xs,ys,marker='o',markersize=4,linewidth=1.8,color=colours[i],label=run)
            if field in baseline:
                ax.scatter([0],[baseline[field]/1024],color=colours[i],marker='D',
                           linewidths=.9,facecolors='white',zorder=3)
        ax.set_title(title,loc='left',fontweight='bold',fontsize=11)
        ax.set_ylabel('MiB')
        ax.grid(axis='y',color='#DFE6EA',linewidth=.65)
        ax.spines[['top','right']].set_visible(False)
        ax.margins(y=.17)
    axes[0].legend(loc='upper right',frameon=False,ncols=2)
    axes[-1].set_xticks(range(0,301,30))
    axes[-1].set_xlabel('Seconds after playback confirmation (open diamonds: pre-playback T0)')
    axes[-1].set_xlim(-5,305)
    fig.savefig(dst/'memory-curves.png',dpi=140)
    plt.close(fig)


def render(board):
    image,host,stamp,suffix=helpers.PLANS[board]
    root=helpers.BASE/f'b{board}'/image/'youtube4k'
    root.mkdir(exist_ok=True)
    projected=[]
    for n in (1,2):
        src=case(board,n)
        if not src.exists():
            continue
        copy_evidence(src,root/f'run-{n:02d}')
        if not (src/'samples.csv').is_file():
            continue
        with (src/'samples.csv').open() as stream:
            rows=list(csv.DictReader(stream))
        baseline=json.loads((src/'baseline.json').read_text())
        operator=json.loads((src/'operator.json').read_text()) if (src/'operator.json').is_file() else {}
        projected.append((baseline,rows,operator))
    if projected:
        plot(root,projected,f'{image} / .{board}')
    for script in ('board.py','sample.py','hdmi_baseline.py','decoder.py','playback_report.py','ui.py'):
        shutil.copy2(Path('.0021k')/script,root/script)
    clip_path=Path('.0021k/clip.json')
    if clip_path.is_file():
        shutil.copy2(clip_path,root/'clip.json')
    clip=json.loads(clip_path.read_text()) if clip_path.is_file() else {}
    out=[f'# YouTube 4K · {image} / .{board}','','## 测试条件','',
         f'- BUILD_ID T-X24ULJAKUC-0101-PERF-{suffix}；x82 内核主机 {host}，编译时间 {stamp} UTC。',
         '- v7.9 的独立联网热启动和 v7.13 的每镜像一次规则，每次等 uptime 至少 600 s 后取 T0。遥控器由用户操作。T0 及每次采样都按约清缓存。'
         '每组从收到开始确认起每 30 s 采样一次，共 10 次。',
         '- 健康检查后按 v7.9 补充在 event1 注入一次 evdev 363，读回 HDMI1 再等至少 60 s 取 T0。播放由用户按 Home 后操作。',
         '- .13 使用 Kingston 0951:177f；.25 采用无 U 盘基线。此项独立于正式启动的 HDMI1 隔离网络采样。',
         '- 用户用遥控器操作的等待时间按每次实测记录。不同等待时间会影响 T0 与播放期内存的差值。']
    if clip:
        out.append(f'- 视频 [{clip["title"]}]({clip["url"]})。')
    else:
        out.append('- 视频标题和链接未验证。')
    out.extend(['','## 播放与掉帧','',
         '| 次数 | T0 uptime（s） | 采样数 | Cobalt PSS 有效点 | Current 分辨率 | 解码日志 | 丢帧 / 总帧 | 丢帧率 | 判定 |',
         '| --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- |'])
    for i,(baseline,rows,operator) in enumerate(projected,1):
        pct=f'{operator["dropped_pct"]:.3f}%' if operator.get('dropped_pct') is not None else '未验证'
        dropped=operator.get('dropped_frames')
        total=operator.get('total_frames')
        out.append(f'| [第 {i} 次](run-{i:02d}) | {baseline["uptime_s"]:.2f} | {len(rows)} | '
                   f'{sum(bool(row["cobalt_pss_kib"]) for row in rows)} | {operator.get("actual_resolution","未验证")} '
                   f'| {operator.get("decoder_verdict","未验证")} | {dropped if dropped is not None else "–"} / {total if total is not None else "–"} | {pct} | {operator.get("status","未验证")} |')
    for n in range(1,3):
        p=case(board,n)/'stop.json'
        if p.is_file():
            stop=json.loads(p.read_text())
            out.extend(['',f'- 第 {n} 次准备停止。{stop["exception"]}。[命令收据](run-{n:02d}/prepare)'])
    if projected:
        out.extend(['', '| 次数 | T0 vd_memps TOTAL PSS（MiB） | T0 MemAvailable（MiB） | T0 至播放确认（s） |',
                    '| --- | ---: | ---: | ---: |'])
        for i,(baseline,_,_) in enumerate(projected,1):
            path=case(board,i)/'playback-anchor.json'
            gap=json.loads(path.read_text())['board_uptime_s']-baseline['uptime_s']
            out.append(f'| 第 {i} 次 | {baseline["vd_total_pss_kib"]/1024:.2f} | '
                       f'{baseline["memavailable_kib"]/1024:.2f} | {gap:.2f} |')
        out.extend(['','![播放采样的内存曲线](memory-curves.png)','','## 内存峰值和平均值','',
                    '内存用 MiB。每个数对为峰值 / 10 个播放点的算术平均；T0 不计入播放平均。'
                    'Cobalt PSS 为各已识别 Cobalt 进程的 PSS 合计。','',
                    '| 次数 | vd_memps TOTAL PSS | MemAvailable | Cobalt PSS |',
                    '| --- | ---: | ---: | ---: |'])
        for i,(_,rows,_) in enumerate(projected,1):
            values=[]
            for key,_ in FIELDS:
                usable=[int(row[key])/1024 for row in rows if row[key]]
                values.append(f'{max(usable):.2f} / {mean(usable):.2f}' if len(usable)==10 else '未验证')
            out.append(f'| 第 {i} 次 | '+' | '.join(values)+' |')
    notes=case(board,1)/'ui-notes.md'
    if notes.is_file():
        out.extend(['','## 播放控制与读数','',notes.read_text().strip()])
    out.extend(['','同板后续镜像的差值等待同条件样本。',''])
    (root/'REPORT.md').write_text('\n'.join(out))
    (root/'SHA256SUMS').write_text(''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(root)}\n'
        for p in sorted(root.rglob('*')) if p.is_file() and p.name!='SHA256SUMS'))
    print(f'.{board} runs collected={len(projected)}, valid={sum(o.get("status")=="valid" for _,_,o in projected)}',flush=True)


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    commands=ap.add_subparsers(dest='cmd',required=True)
    f=commands.add_parser('finish')
    f.add_argument('board',choices=['13','25'])
    f.add_argument('run',type=int,choices=[1,2])
    f.add_argument('resolution')
    f.add_argument('dropped',type=lambda word: None if word=='-' else int(word))
    f.add_argument('total',type=lambda word: None if word=='-' else int(word))
    f.add_argument('--exited',action='store_true')
    f.add_argument('--response',required=True)
    g=commands.add_parser('report')
    g.add_argument('board',choices=['13','25'])
    opt=ap.parse_args()
    if opt.cmd=='finish':
        finish(opt.board,opt.run,opt.resolution,opt.dropped,opt.total,opt.exited,opt.response)
    else:
        render(opt.board)
