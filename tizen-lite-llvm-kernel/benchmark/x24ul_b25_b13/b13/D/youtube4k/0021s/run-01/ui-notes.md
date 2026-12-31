| 能力项 | 判定 | 收据 |
| --- | --- | --- |
| 独立打开 LXb3EKWsInQ | 未执行。该公开上传含受版权保护的配乐。深链接、历史和搜索选择都会请求同一媒体流。 | `app_launcher --help-all` 未列视频 URI 或 bundle 参数。`launch_app --help` 返回 launch failed。`aul_test --help` 显示 `launch <app_id> <key1> <val1> …`。仅核对本地接口，未向播放器提交该 URL。 |
| 手动设 2160p | 未验证。本次没有启动指定视频。 | T0 前只按规定注入一次 HDMI1，event1 的 evdev 363。 |
| Stats for nerds | 未验证。本次没有对应视频的播放器统计。 | 本次没有截屏、帧计数或播放收据。 |
| 退出 YouTube | 已核实后台 Cobalt 退出。 | `app_launcher -t com.samsung.tv.cobalt-yt` 后确认 Cobalt 进程消失，焦点 PID 429 对应 TV Viewer，source 为 `SOURCE_TYPE_HDMI1`，Kingston USB 与健康检查通过。 |

[启动器参数](run-01/ui/launch-capabilities/commands.jsonl) · [退出和检查](run-01/ui/exit-check/commands.jsonl)

正式 300 秒播放未执行，先前 8c14ba5 的采样仍是试跑。既有的 D 三次有效开机数据继续作为后续 O2 同板比较的 D 基线。
