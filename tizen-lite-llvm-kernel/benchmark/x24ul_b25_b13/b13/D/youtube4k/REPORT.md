# YouTube 4K · D / .13

**试跑/未完成，不参与对比。** 本次对应 `8c14ba5`，缺少可用的播放 CPU 和 Stats for nerds 帧数。

> 试跑记录。0021u / v7.17 要求另行按 0021s 采集播放前 CPU。

## 测试条件

- BUILD_ID T-X24ULJAKUC-0101-PERF-202612310523；x82 内核主机 A1506LMG，编译时间 15:59:41 UTC。
- v7.9 的独立联网热启动和 v7.13 的每镜像一次规则，每次等 uptime 至少 600 s 后取 T0。遥控器由用户操作。T0 及每次采样都按约清缓存。每组从收到开始确认起每 30 s 采样一次，共 10 次。
- 健康检查后按 v7.9 补充在 event1 注入一次 evdev 363，读回 HDMI1 再等至少 60 s 取 T0。播放由用户按 Home 后操作。
- .13 使用 Kingston 0951:177f；.25 采用无 U 盘基线。此项独立于正式启动的 HDMI1 隔离网络采样。
- 用户用遥控器操作的等待时间按每次实测记录。不同等待时间会影响 T0 与播放期内存的差值。
- 视频 [COSTA RICA IN 4K 60fps HDR](https://www.youtube.com/watch?v=LXb3EKWsInQ)。

## 播放与掉帧

| 次数 | T0 uptime（s） | 采样数 | Cobalt PSS 有效点 | Current 分辨率 | 解码日志 | 丢帧 / 总帧 | 丢帧率 | 判定 |
| --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- |
| [第 1 次](run-01) | 673.65 | 10 | 10 | 未核实 | verified 3840x2160 | – / – | 未验证 | 解码 4K 已核实；Stats 缺失 |

| 次数 | T0 vd_memps TOTAL PSS（MiB） | T0 MemAvailable（MiB） | T0 至播放确认（s） |
| --- | ---: | ---: | ---: |
| 第 1 次 | 363.59 | 435.14 | 3208.40 |

![播放采样的内存曲线](memory-curves.png)

## 内存峰值和平均值

内存用 MiB。每个数对为峰值 / 10 个播放点的算术平均；T0 不计入播放平均。Cobalt PSS 为各已识别 Cobalt 进程的 PSS 合计。

| 次数 | vd_memps TOTAL PSS | MemAvailable | Cobalt PSS |
| --- | ---: | ---: | ---: |
| 第 1 次 | 477.91 / 461.56 | 252.54 / 226.12 | 283.04 / 257.74 |

## 播放控制与读数

- v7.13（620a032）改为每镜像 1 次。用户用遥控器打开约定视频并回复「开始」，300 秒内没有注入按键。T0 只有一次 event1／363 的 HDMI1 按键。
- 10/10 个样本读取到 PID 6823 的 Cobalt PSS。10 个窗口里最近的解码器格式事件都是 uptime 3879.283486 s 的 `[SOC_CODEC_VDEC] V4L2_EVENT_VIDEOINFO Resolution:3840x2160`。dlog 筛选未返回可用的额外分辨率或帧计数。
- 采样完成后尝试读屏时，播放器已返回到搜索结果。Stats for nerds 的 Current、丢帧数与总帧数都未恢复。保留解码器和内存数据，掉帧率标未核实。
- Codex 使用 `enlightenment_info -dump_screen -p /root/ -n <临时文件>` 获取一张快照，经 SDB 拉取和 SHA-256 核对，随后清理临时文件。使用 `app_launcher -t com.samsung.tv.cobalt-yt` 退出，在后续检查确认 Cobalt 消失、Home 获得焦点、输入为 HDMI1。收尾未注入按键。[读屏命令](run-01/ui/d-current/commands.jsonl) · [退出命令](run-01/ui/d-exit/commands.jsonl) · [退出确认](run-01/ui/d-exit-confirm/commands.jsonl)

同板后续镜像的差值等待同条件样本。
