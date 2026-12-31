import csv
import gzip
import json
import re
import statistics
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

CPUS = ('cpu', 'cpu0', 'cpu1', 'cpu2', 'cpu3')
MEMORY = {'vd_pss': 'vd_memps TOTAL PSS', 'available': 'MemAvailable', 'cobalt_pss': 'Cobalt PSS'}
CPU = {'cpu': '整机', **{f'cpu{i}': f'CPU{i}' for i in range(4)}, 'cobalt': 'Cobalt（单核）'}

def parse_cpu(lines):
    values = {line.split()[0]: tuple(map(int, line.split()[1:9])) for line in lines}
    if tuple(values) != CPUS:
        raise ValueError(f'Missing or unexpected CPU lines: {tuple(values)}')
    return values

def parse_proc(lines):
    items = {}
    for line in lines:
        match = re.fullmatch(r'(\d+) \((.*)\) (.*)', line)
        if not match:
            raise ValueError(f'Invalid /proc stat row: {line}')
        pid, name, tail = match.groups()
        fields = tail.split()
        items[int(pid), int(fields[19])] = (name, int(fields[11]) + int(fields[12]))
    return items

def parse_sample(path):
    raw = gzip.decompress(path.read_bytes()).decode()
    by_label = {}
    for line in raw.splitlines():
        if re.fullmatch(r'[A-Z_]+(?: \d+)?', line):
            content = by_label.setdefault(line, [])
        else:
            content.append(line)
    process = parse_proc(by_label['PROCESS'])
    cobalt = {}
    for label, group in by_label.items():
        if label.startswith('COBALT '):
            cobalt.update(parse_proc(group))
    pss = [int(match[1]) for group in by_label if group.startswith('SMAPS ')
           for line in by_label[group] if (match := re.fullmatch(r'Pss:\s+(\d+) kB', line))]
    number = lambda label: float(by_label[label][0].split()[0])
    total_kib = int(by_label['VD_MEMPS'][1].replace(',', '').split()[3])
    avail_kib = int(next(line.split()[1] for line in by_label['MEMINFO'] if line.startswith('MemAvailable:')))
    return dict(uptime=number('CPU_TIME'), start=number('DROP_START'), end=number('DROP_END'),
                boot=by_label['BOOT'][0], cpu=parse_cpu(by_label['CPU']),
                before=parse_cpu(by_label['DROP_BEFORE_CPU']), after=parse_cpu(by_label['DROP_AFTER_CPU']),
                load=by_label['LOAD'][0], process=process, cobalt=cobalt,
                vd_pss=total_kib, available=avail_kib, cobalt_pss=sum(pss) if pss else None)

def busy(counters):
    total = sum(counters)
    if total <= 0:
        raise ValueError('Missing CPU counter change')
    return 100 * (total - counters[3] - counters[4]) / total

def diff(new, old):
    return tuple(a - b for a, b in zip(new, old))

def rank(before, after, uptime, hz, seconds):
    rates = []
    for identity, (name, ticks) in after.items():
        if identity in before:
            elapsed = ticks - before[identity][1]
        elif identity[1] >= uptime * hz:
            elapsed = ticks
        else:
            continue
        rates.append((name, identity[0], 100 * elapsed / hz / seconds))
    return sorted(rates, key=lambda item: -item[2])

def write_csv(path, rows):
    with path.open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

def chart(out, memory, cpu, serial):
    fig, (ax_mem, ax_cpu) = plt.subplots(2, 1, figsize=(10.5, 7), layout='constrained', sharex=True)
    x = list(range(0, 301, 30))
    for name, label in [('vd_pss','vd_memps TOTAL PSS'), ('available','MemAvailable'), ('cobalt_pss','Cobalt PSS')]:
        ax_mem.plot(x, [r[name]/1024 if r[name] is not None else float('nan') for r in memory],
                    '.-', label=label, linewidth=1.9)
    ax_mem.set(ylabel='Memory (MiB)', title=f'YouTube 4K playback on {serial.removesuffix(":26101")}')
    ax_mem.legend(frameon=False, loc='best')
    for name, label in [('cpu','System'), *((f'cpu{i}', f'CPU{i}') for i in range(4)), ('cobalt','Cobalt (one core)')]:
        ax_cpu.plot(x[1:], [r[name] for r in cpu], '.-', label=label, linewidth=2 if name in ('cpu','cobalt') else 1.0)
    ax_cpu.set(ylabel='CPU (%)', xlabel='Playback sample (s; 0 = pre-launch baseline)', xticks=x)
    ax_cpu.legend(frameon=False, loc='best', ncols=3)
    for ax in (ax_mem, ax_cpu):
        ax.grid(alpha=.25)
        ax.spines[['top','right']].set_visible(False)
    fig.savefig(out/'playback-curves.png', dpi=160)
    plt.close(fig)

def render(out, image, hz, serial):
    samples = [parse_sample(out / 'run-01' / f'T{t:03d}-sample.txt.gz') for t in range(0, 301, 30)]
    if len({s['boot'] for s in samples}) != 1:
        raise ValueError('Samples span multiple boots')
    memory, cpu, top = [], [], []
    for t, row in enumerate(samples):
        memory.append(dict(target_s=t*30, uptime_s=row['uptime'], load=row['load'],
                           drop_start_s=row['start'], drop_end_s=row['end'],
                           **{key:row[key] for key in MEMORY}))
    for i, (before, after) in enumerate(zip(samples, samples[1:]), 1):
        for name in CPUS:
            if len(after['cpu'][name]) != 8:
                raise ValueError('Invalid CPU counters')
        seconds = after['uptime'] - before['uptime']
        adjusted, gross = {}, {}
        for name in CPUS:
            totals = diff(after['cpu'][name], before['cpu'][name])
            dropped = diff(before['after'][name], before['before'][name])
            gross[name] = busy(totals)
            adjusted[name] = busy(diff(totals, dropped))
        cobalt_rates = rank(before['cobalt'], after['cobalt'], before['uptime'], hz, seconds)
        if not cobalt_rates:
            raise ValueError(f'Cobalt CPU unavailable at T{i*30:03d}')
        cpu.append(dict(target_s=i*30, span_s=round(seconds, 3),
                        drop_s=round(before['end']-before['start'], 3), **adjusted,
                        cobalt=sum(r[2] for r in cobalt_rates),
                        **{f'{k}_gross':v for k,v in gross.items()}))
        for n, (name, pid, rate) in enumerate(rank(before['process'], after['process'], before['uptime'], hz, seconds)[:5], 1):
            top.append(dict(target_s=i*30, rank=n, pid=pid, process=name, one_core_pct=round(rate, 5)))
    write_csv(out/'memory.csv', memory)
    write_csv(out/'cpu.csv', cpu)
    write_csv(out/'top-processes.csv', top)
    chart(out, memory, cpu, serial)

    run = out/'run-01'
    baseline = json.loads((run/'baseline.json').read_text())
    timing = json.loads((run/'playback-timing.json').read_text())
    stats_path = run/'stats.json'
    if stats_path.is_file():
        stats = json.loads(stats_path.read_text())
        dropped, frames = stats['dropped_frames'], stats['total_frames']
        if stats['video_id'] != 'LXb3EKWsInQ' or frames <= 0 or not 0 <= dropped <= frames:
            raise ValueError('Incomplete Stats for nerds')
        stats_note = (f'- T300 后暂停，截图中的视频位置 **{stats["paused_position"]}**。'
                      '在 Settings 打开 Stats for nerds，并用 `enlightenment_info -dump_screen` 读取。'
                      f'Current **{stats["current"]}**，掉帧 **{dropped:,} / {frames:,}**（{dropped/frames:.4%}）。'
                      '[读数](run-01/stats.json)')
    else:
        reason = (run/'stats-missing.txt').read_text().strip()
        stats_note = f'- T300 后的 Stats for nerds 读数缺失。{reason} [记录](run-01/stats-missing.txt)'
    source = (run/'post-exit.txt').read_text()
    if 'SOURCE_TYPE_HDMI1' not in source and 'native-home' not in source:
        raise ValueError('Exit destination unconfirmed')
    report = [
        f'# {serial.removesuffix(":26101")} · {image} · YouTube 4K',
        '',
        f'本次为按 0021s 采集的正式样本。热重启后等满 600 s，确认无 U 盘，切到 HDMI1 并稳定 '
        f'{baseline["sample"]["cpu_uptime_s"]-baseline["hdmi_confirmed_uptime_s"]:.2f} s 后取 T0。',
        f'固定 T0 到确认从 0:00 播放的间隔为 {baseline["planned_t0_to_playback_s"]:.0f} s，实测按下确认键时的板端 uptime 差为 '
        f'{timing["t0_to_play_command_s"]:.2f} s。播放时间以确认键为锚点。',
        '',
        '## 能力验证',
        '',
        '- 用 `app_launcher -s com.samsung.tv.cobalt-yt PAYLOAD "#play?v=LXb3EKWsInQ"` 打开目标视频。'
        '通过播放器标题确认 COSTA RICA IN 4K 60fps HDR。',
        '- 通过 event1 打开播放器 Settings → Quality，选中并确认 2160p60 HDR。'
        '通过进度条把播放位置回拨到 0:00 并在固定时刻确认。',
        stats_note,
        '- 用 `app_launcher -t com.samsung.tv.cobalt-yt` 退出。确认播放器进程退出，回到 HDMI1 或 Home。',
        '',
        '按键和板端时刻见 [event1 记录](run-01/key-actions.txt)。'
        '采样期间未注入按键。'
        '解码器格式见 [T030](run-01/T030-decoder.txt)、[T270](run-01/T270-decoder.txt) 和 [T300](run-01/T300-decoder.txt)。',
        '',
        '## 内存与 CPU',
        '',
        '每个采样点先读整机和逐核 /proc/stat、loadavg、所有进程 stat 以及 Cobalt 进程和线程 stat。'
        '记录 drop_caches 板端开始和结束时刻，再取 vd_memps TOTAL、meminfo 与 Cobalt smaps_rollup。',
        '',
        'CPU 用相邻点的累计计数作差，iowait 计入空闲。每个窗口包含前一个点的一次 drop_caches，'
        '用清缓存前后的逐核计数同时扣掉忙碌时间和总时间。'
        f'第一窗口按 0021s 从 HDMI1 的 T0 算到 T030，实际 {cpu[0]["span_s"]:.2f} s，'
        '包含应用启动和播放准备。其余九个窗口取相邻播放采样点。Cobalt 和进程排行以单核 100% 为单位。',
        '',
        '| CPU 指标 | 10 窗平均 % | 峰值 % |',
        '| --- | ---: | ---: |',
        *[f'| {label} | {statistics.mean(r[key] for r in cpu):.2f} | {max(r[key] for r in cpu):.2f} |'
          for key, label in CPU.items()],
        '',
        '| 内存（MiB） | T0 | 10 点平均 | 峰值 |',
        '| --- | ---: | ---: | ---: |',
        *[f'| {label} | {format(memory[0][key]/1024, ".2f") if memory[0][key] is not None else "—"} | '
          f'{statistics.mean(r[key]/1024 for r in memory[1:]):.2f} | {max(r[key]/1024 for r in memory[1:]):.2f} |'
          for key, label in MEMORY.items()],
        '',
        f'每个窗口的清缓存耗时为 {min(r["drop_s"] for r in cpu):.2f}–{max(r["drop_s"] for r in cpu):.2f} s。'
        '见 [CPU 窗口和耗时](cpu.csv)、[每窗口 CPU 前五](top-processes.csv) 和 [内存采样](memory.csv)。',
        '',
        '![CPU 和内存曲线](playback-curves.png)',
        '',
        '声音未做现场听测。各窗口的进程排行只统计能用 PID 与 starttime 对齐或能确认在窗口中启动的进程。',
    ]
    save = out/'REPORT.md'
    save.write_text('\n'.join(report)+'\n')

if __name__ == '__main__':
    folder = Path(sys.argv[1])
    ready = json.loads((folder/'prepare/ready.json').read_text())
    render(folder, ready['build_id'], ready['clock_ticks'], ready['serial'])
