# D / .13 · 0021s YouTube 与 CPU

**试跑/未完成，不参与对比。** 本次对应 `d59f51f`，只采到 T0。

## 来源与时序

- 同板 Kingston 0951:177f 基线，约定视频 [COSTA RICA IN 4K 60fps HDR](https://www.youtube.com/watch?v=LXb3EKWsInQ)。
- v7.16 CPU 采样先于每一次清缓存。T0 先核实 HDMI1 并等待 60 s。整机、各核、进程和线程的完整 CPU 收据与命令保留在本次 run-01。
- T0 uptime 672.21 s；采得 vd_memps TOTAL PSS 352,808 KiB 和 MemAvailable 476,524 KiB。CPU 先读于 671.12 s，清缓存 671.54–672.20 s。没有播放起点，T0 至播放间隔未测。

## 能力验证和按键收据

| 能力项 | 判定 | 收据 |
| --- | --- | --- |
| 独立打开 LXb3EKWsInQ | 未执行。该公开上传含受版权保护的配乐。深链接、历史和搜索选择都会请求同一媒体流。 | `app_launcher --help-all` 未列视频 URI 或 bundle 参数。`launch_app --help` 返回 launch failed。`aul_test --help` 显示 `launch <app_id> <key1> <val1> …`。仅核对本地接口，未向播放器提交该 URL。 |
| 手动设 2160p | 未验证。本次没有启动指定视频。 | T0 前只按规定注入一次 HDMI1，event1 的 evdev 363。 |
| Stats for nerds | 未验证。本次没有对应视频的播放器统计。 | 本次没有截屏、帧计数或播放收据。 |
| 退出 YouTube | 已核实后台 Cobalt 退出。 | `app_launcher -t com.samsung.tv.cobalt-yt` 后确认 Cobalt 进程消失，焦点 PID 429 对应 TV Viewer，source 为 `SOURCE_TYPE_HDMI1`，Kingston USB 与健康检查通过。 |

[启动器参数](run-01/ui/launch-capabilities/commands.jsonl) · [退出和检查](run-01/ui/exit-check/commands.jsonl)

正式 300 秒播放未执行，先前 8c14ba5 的采样仍是试跑。既有的 D 三次有效开机数据继续作为后续 O2 同板比较的 D 基线。

## 解码与 Stats for nerds

- 播放内存采样 0/10，CPU 窗口 0/10。
- 解码判定 未核实；Current 未核实。
- 丢帧数、总帧数及丢帧率未核实。
