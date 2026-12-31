# 192.168.108.13 · T-X24ULJAKUC-0101-PERF-202612310523 · YouTube 4K

本次为按 0021s 采集的正式样本。热重启后等满 600 s，确认 Kingston 0951:177f 仍直连原 USB 口，切到 HDMI1 并稳定 60.52 s 后取 T0。
固定 T0 到确认从 0:00 播放的间隔为 240 s，实测按下确认键时的板端 uptime 差为 240.02 s。播放时间以确认键为锚点。

## 视频和授权

- **2 Hours 4K Forest Stream Relaxing River Sounds - Nature Sounds, Singing Birds Ambience, River**，ID 3KQk8a8DCAY，上传者 Relaxthrow。播放器显示全长 **2:01:06**。上传简介注明素材来自 Babu’s Relax TV，按 Creative Commons Attribution 授权复用，并注明音轨为自然环境声。简介未标许可证版本。D 与 O2 使用这条视频。[YouTube 视频及简介](https://www.youtube.com/watch?v=3KQk8a8DCAY)

## 启动和 USB 基线

- D b765，A1506LMG，Linux 6.12.60，Clang / LLD 22.1.8，编译时间 15:59:41 UTC。热重启前后 BUILD_ID 一致，600 秒后的 utpa2k、声卡、native-home、PipelineTV、失败单元和向导检查通过。早期开机日志有 1 条 hid_samsung 符号警告和 1 次 sdbd-user D 状态 SIGKILL 及紧跟调用栈，三类其他停止项计数均为 0。[健康和身份](prepare/ready.json) · [早期内核日志分类](prepare/early-kernel-health.json)
- Kingston 直连 USB 1-2，VID:PID 为 0951:177f。退出后只读清点 /opt/media/USBDriveA1 的普通文件，合计 **3,217** 个、**116,275,276,628 B**。media-server 在 540.11–600.11 s 的 P2 窗口各读点均未出现，记单核 **0.000%**。[U 盘清点](prepare/kingston-inventory.txt) · [P2 记录](prepare/media-server-p2.json)
- D 的三次有效正式启动使用 CSSP **127.26.12241**。本次 YouTube 热启动之前，CSSP 已更新到 **127.26.12301**。已存档 manifest 声明的 .NET 入口 /opt/usr/apps/com.samsung.tv.CSSP/bin/Com.Samsung.TV.Wizard.CSSP.dll，供 O2 核对可执行路径。[D 正式启动汇总](../../0021i/REPORT.md) · [CSSP 路径和安装时点](prepare/cssp-executables.txt)

## 能力验证

- 用 `app_launcher -s com.samsung.tv.cobalt-yt PAYLOAD "#play?v=3KQk8a8DCAY"` 打开目标视频。通过播放器标题确认 2 Hours 4K Forest Stream Relaxing River Sounds - Nature Sounds, Singing Birds Ambience, River。
- 通过 event1 打开播放器 Settings → Quality，选中并确认 2160p60。通过进度条把播放位置回拨到 0:00 并在固定时刻确认。
- T300 后暂停，截图中的视频位置 **5:02**。在 Settings 打开 Stats for nerds，并用 `enlightenment_info -dump_screen` 读取。Current **3840x2160@60**，掉帧 **18 / 22,537**（0.0799%）。[读数](run-01/stats.json)
- 用 `app_launcher -t com.samsung.tv.cobalt-yt` 退出。确认播放器进程退出，回到 HDMI1 或 Home。

播放准备时，按下打开控制条，右键到齿轮并确认，进入 Quality 后明确选中 2160p60。退出 Settings 后按下、上进入进度条，再向左回拨，三次读屏确认 0:00。T300 后确认中心按钮为播放三角形，在保持暂停的情况下，从中心右键七次进 Settings，再从 Quality 下键七次进 Stats for nerds。截图校验后即删除。[按键与板端时刻](run-01/key-actions.txt) · [0:00 读数](run-01/seek-zero.txt) · [退出收据](run-01/post-exit.txt)

播放采样期间只有采集和内核日志读取。T030–T180 保存了解码器最后的 3840×2160 格式事件（板端 uptime 683.585182 s，约 59.94 fps）。T210–T300 的可读内核环形日志已不含该事件，因此四个窗口的 stats.json 原始日志分辨率字段保留空值。暂停在 5:02 时，播放器 Current 和 Optimal 均为 3840×2160@60，Video ID 与目标一致。帧数是播放器会话的累计读数，包含回拨前的播放。[T030 解码日志](run-01/T030-decoder.txt) · [T180 解码日志](run-01/T180-decoder.txt) · [播放器统计](run-01/stats.json)

## 内存与 CPU

每个采样点先读整机和逐核 /proc/stat、loadavg、所有进程 stat 以及 Cobalt 进程和线程 stat。记录 drop_caches 板端开始和结束时刻，再取 vd_memps TOTAL、meminfo 与 Cobalt smaps_rollup。

CPU 用相邻点的累计计数作差，iowait 计入空闲。每个窗口包含前一个点的一次 drop_caches，用清缓存前后的逐核计数同时扣掉忙碌时间和总时间。第一窗口按 0021s 从 HDMI1 的 T0 算到 T030，实际 270.60 s，包含应用启动和播放准备。其余九个窗口取相邻播放采样点。Cobalt 和进程排行以单核 100% 为单位。

| CPU 指标 | 10 窗平均 % | 峰值 % |
| --- | ---: | ---: |
| 整机 | 64.48 | 68.75 |
| CPU0 | 64.34 | 67.52 |
| CPU1 | 63.38 | 68.88 |
| CPU2 | 64.34 | 68.66 |
| CPU3 | 65.85 | 70.27 |
| Cobalt（单核） | 98.52 | 111.62 |

| 内存（MiB） | T0 | 10 点平均 | 峰值 |
| --- | ---: | ---: | ---: |
| vd_memps TOTAL PSS | 350.20 | 477.49 | 484.54 |
| MemAvailable | 459.98 | 308.88 | 313.46 |
| Cobalt PSS | 22.42 | 218.72 | 231.83 |

每个窗口的清缓存耗时为 0.10–0.67 s。见 [CPU 窗口和耗时](cpu.csv)、[每窗口 CPU 前五](top-processes.csv) 和 [内存采样](memory.csv)。

![CPU 和内存曲线](playback-curves.png)

## 试跑与限制

- 8c14ba5 和只采到 T0 的 d59f51f 均为**试跑/未完成，不参与对比**。本轮较早的一次 CC 视频试跑也只采到 T0。该次未能在 T0 + 240 s 前从整屏 OCR 核实 0:00。核对时间栏位置后，退出并重新热启动，按相同流程取得本报告的 11 个样本。
- 声音未做现场听测。各窗口的进程排行只统计能用 PID 与 starttime 对齐或能确认在窗口中启动的进程。
