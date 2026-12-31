# 192.168.108.25 · T-X24ULJAKUC-0101-PERF-202612310518 · YouTube 4K

本次为按 0021s 采集的正式样本。热重启后等满 600 s，确认无 U 盘，切到 HDMI1 并稳定 62.71 s 后取 T0。
固定 T0 到确认从 0:00 播放的间隔为 240 s，实测按下确认键时的板端 uptime 差为 240.03 s。播放时间以确认键为锚点。

## 能力验证

- 用 `app_launcher -s com.samsung.tv.cobalt-yt PAYLOAD "#play?v=LXb3EKWsInQ"` 打开目标视频。通过播放器标题确认 COSTA RICA IN 4K 60fps HDR。
- 通过 event1 打开播放器 Settings → Quality，选中并确认 2160p60 HDR。通过进度条把播放位置回拨到 0:00 并在固定时刻确认。
- T300 后的 Stats for nerds 读数缺失。T300 完成后已注入下键和确认。随后先看到广告，之后播放器显示另一条视频 Stunning 4K HDR 60fps Dolby Vision。未取得本轮目标视频的 Current 或丢帧/总帧。只读 dlog 检索未找到可归属本轮的帧计数。 [记录](run-01/stats-missing.txt)
- 用 `app_launcher -t com.samsung.tv.cobalt-yt` 退出。确认播放器进程退出，回到 HDMI1 或 Home。

按键和板端时刻见 [event1 记录](run-01/key-actions.txt)。采样期间未注入按键。解码器格式见 [T030](run-01/T030-decoder.txt)、[T270](run-01/T270-decoder.txt) 和 [T300](run-01/T300-decoder.txt)。

## 内存与 CPU

每个采样点先读整机和逐核 /proc/stat、loadavg、所有进程 stat 以及 Cobalt 进程和线程 stat。记录 drop_caches 板端开始和结束时刻，再取 vd_memps TOTAL、meminfo 与 Cobalt smaps_rollup。

CPU 用相邻点的累计计数作差，iowait 计入空闲。每个窗口包含前一个点的一次 drop_caches，用清缓存前后的逐核计数同时扣掉忙碌时间和总时间。第一窗口按 0021s 从 HDMI1 的 T0 算到 T030，实际 270.53 s，包含应用启动和播放准备。其余九个窗口取相邻播放采样点。Cobalt 和进程排行以单核 100% 为单位。

| CPU 指标 | 10 窗平均 % | 峰值 % |
| --- | ---: | ---: |
| 整机 | 68.80 | 73.67 |
| CPU0 | 68.86 | 73.15 |
| CPU1 | 68.21 | 73.24 |
| CPU2 | 67.90 | 72.08 |
| CPU3 | 70.22 | 76.18 |
| Cobalt（单核） | 116.13 | 130.58 |

| 内存（MiB） | T0 | 10 点平均 | 峰值 |
| --- | ---: | ---: | ---: |
| vd_memps TOTAL PSS | 351.47 | 406.38 | 427.15 |
| MemAvailable | 457.54 | 300.42 | 324.71 |
| Cobalt PSS | 22.48 | 227.30 | 248.94 |

每个窗口的清缓存耗时为 0.12–0.73 s。见 [CPU 窗口和耗时](cpu.csv)、[每窗口 CPU 前五](top-processes.csv) 和 [内存采样](memory.csv)。

![CPU 和内存曲线](playback-curves.png)

声音未做现场听测。各窗口的进程排行只统计能用 PID 与 starttime 对齐或能确认在窗口中启动的进程。

## .25 A 补充记录

- A（b622）内核身份为 A1503LMG / 15:50:49 UTC。[热启动和健康检查](prepare/ready.json)
- T0 已在 HDMI1。Cobalt 预加载进程仍在，PSS 为 23,024 KiB，按实计入基线。
- 选中 2160p60 HDR 后，最近一次解码器格式事件为 uptime 822.284600 s 的 3840×2160 / 59.94 fps。T030–T270 的快照中这一事件仍在。T300 的 dmesg 快照未保留此格式事件，当时的分辨率和播放器帧数未得到独立确认。
- [单独的短播能力验证](trial-02/capability-stats.txt)成功从面板读取目标 Video ID、Current 及帧数。Current 当时为 2560×1440@60，而所选画质为 2160p60 HDR。这些数值只归属于短播验证。
- [此前的 0021s 试跑](trial-02/README.md)也完成 300 s 采样，仍在片尾自动连播后丢失了同一视频的 Stats。A 的正式 CPU 与内存使用本报告这一轮。两轮数据分别保留。
- 退出后确认 Cobalt 已消失，Home 获得焦点，current_source 回报 HDMI1。[退出检查](run-01/post-exit.txt)
