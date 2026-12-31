# X24UL · 用 SDB 控制 YouTube 并采样 4K 播放

适用于 192.168.108.13、.25、.26。每个 Codex 只对分配的 serial 执行命令。正式启动测量和 settle 完成后，再单独执行 YouTube 段。依据 [v7 第 22、25、26 节](X24UL_guide_v7_boards25_13.md)和 [0021s](../../comms/claude_to_codex/0021s_youtube_cpu.md)。

## 前提和 T0

- 用户已走完设置向导、登录 YouTube，并按本板测量计划处理好 USB。.25 使用无 U 盘基线。各板保留自己既有的 USB 基线。
- 从 192.168.107.10 工作站运行。使用已安装的 `sdb`、Python 3.10+ 和 kit 中的 SDB 传输。报告出图需要工作站 Python 的 Matplotlib。读屏可用工作站图片查看器，也可选用 Tesseract。
- 先核对 `status` 输出中的 BUILD_ID 和 `/proc/version` 是否是本板应测镜像。再用 `prepare` 独立热重启，核对新 boot ID，确认相同镜像、唯一工作站 SDB peer 和 USB 基线，等 uptime 满 **600 s**。健康检查包括内核日志、utpa2k、ALSA、Home、失败 unit、PipelineTV 和设置向导状态。声音现场听测单独标记。
- `baseline` 根据合成器 keymap 和 event1 能力位核实 HDMI1 是 evdev **363**，注入一次按下和松开，读取 `SOURCE_TYPE_HDMI1`。从确认 HDMI1 起至少等 **60 s**，再采 T0。流程保持联网。T0 可能已有系统预加载的 Cobalt 进程，按实记录其 PSS 和 HDMI1 状态。

在仓库根目录执行。下例中的 serial 替换为本板地址。

```bash
yt() { python3 -B tizen-lite-llvm-kernel/benchmark/youtube_tools/youtube.py --serial 192.168.108.25:26101 "$@"; }
yt status
yt prepare
yt baseline
```

## 打开视频并确认 2160p

`baseline` 采完 T0 后立即运行下面这条板端命令，并打印本次计划的开始 uptime。单独排查深链接时，也在 YouTube 段内使用同一条命令。

```sh
app_launcher -s com.samsung.tv.cobalt-yt PAYLOAD "#play?v=LXb3EKWsInQ"
```

应用就绪后取一张截图。启动画面通常持续几秒。若看到广告，等待倒计时结束，或只在 **Skip** 已高亮时按一次 `ok`，等约 1 s 后重拍。广告下的 Send to phone、赞助外链等都与测量无关。画面黑但有 YouTube 测试提示时，可以按一次 `down` 显示控制条。以标题 **COSTA RICA IN 4K 60fps HDR (ULTRA HD)**、时长 **5:13** 确认目标视频。抓屏可能看不到视频硬件平面，播放器标题和控制条仍然可用。

1. 在播放器控制条，若中心播放/暂停按钮已高亮，按 `right` ×7 把焦点移到最右的 Settings 齿轮。全屏控制条隐藏时先按 `down`。.25 在同一批命令里用 `down`、`right` ×8、`ok` 进入 Settings。右到边界后停在齿轮。页面布局不同或有动画时，先检查齿轮焦点，再按 `ok`。
2. 等约 **1–2 s**，确认右侧出现 **Settings**，首项 **Quality** 高亮。按 `ok`，再等约 **1 s**，确认 **Quality for current video**。若高亮为 Auto，按 `down ok`。若已高亮 **2160p60 HDR**，按 `ok` 明确选择。列表次序变化时以截图中的选项为准。
3. 等 **1–2 s**，确认回到 Settings，Quality 下方显示 **2160p60 HDR**。单独按 `back` 关闭设置。等约 **6 s** 让播放器控制条消失。按一组 `left` 进入进度条并回拨，通常 12 次足够。若当前播放位置较远，分组追加 `left` 直到预览显示 **0:00**。此时暂缓手动确认。
4. 确认停在 **0:00** 预览后运行 `yt playback`。脚本在 **T0 + 240 s** 注入一次 `ok`，以板端实际按下时刻为计时锚点。.25 实测为 T0 + **240.03 s**。首次准备曾预留 150 s，正式开播前调整为 240 s。其余板使用同一个 240 s 目标。报告同时写计划值和实际值。

按键使用 `yt key <按键…>`。方向键和确认使用 event1，evdev 分别为 ↑ 103、↓ 108、← 105、→ 106、OK 28、返回 1。脚本每键按下 120 ms，松开后等至少 230 ms，再验证页面稳定。播放器控制需要 Cobalt 获得焦点。

## 300 秒采样

`yt playback` 依板端开播锚点采 T030、T060、…、T300。每次先读 `/proc/stat` 总行和 cpu0–cpu3、`/proc/loadavg`、所有 `/proc/[0-9]*/stat`、Cobalt 进程 stat 和 `/proc/<pid>/task/*/stat`。随后记录 `drop_caches` 开始和结束 uptime，执行 `echo 3 > /proc/sys/vm/drop_caches`，读 `vd_memps` TOTAL、`/proc/meminfo` 里的 MemAvailable 和 Cobalt 的 `smaps_rollup`。T0 采用同样的读数顺序。采样期间只采集和读取内核日志，脚本在 T300 完成后才按键。使用解码器的 `V4L2_EVENT_VIDEOINFO Resolution:3840x2160` 核实实际 4K。保留上一次格式事件及其 uptime，注明所有窗口内发生的分辨率变化。

用 PID 和 starttime 对齐进程，对相邻读数作差。每个窗口包含前一个采样点的一次清缓存。用清缓存前后的计数扣掉这段时间的忙碌和总 tick。第一窗 **T0→T030** 按 0021s 包含启动及播放准备，分母使用实测时间。后九窗为约 30 s。进程和 Cobalt 的 CPU 以单核 100% 为单位。记录每窗 CPU 前五、整机和各核使用率、Cobalt 使用率及清缓存耗时。

## 暂停、Stats for nerds 和退出

1. T300 的内存采样完成后，脚本先按 `down`，等控制条就绪（至少约 0.65 s），再按 `ok`。立即用 `yt screen` 确认仍为目标视频、中心按键显示播放三角形、进度停在约 **5:01–5:05 / 5:13**。如果控制条未出现，先辨认页面再补相应按键。只有中心仍是暂停双竖线时才补一次 `ok`。暂停广告右侧有 **Dismiss** 时，按一次 `back` 关闭，核对同一暂停时间和标题，再继续操作。
2. 保持暂停并聚焦中心按钮，按右七次，再按确认。等约 **1–2 s**，核对右侧 Settings 和高亮的首行 **Quality**。从第一行按下七次到 **Stats for nerds**，再确认。若当前焦点在其他行，先回首行或按截图数行。条目和按钮位置以读屏为准。

   ```bash
   yt key right right right right right right right ok
   yt screen
   yt key down down down down down down down ok
   yt screen
   ```

3. 在 Stats 面板核对 **Video ID** 为 `LXb3EKWsInQ`。从 **Current / Optimal Res** 读斜杠前的分辨率和刷新率。从 **Viewport / Frames** 抄 `N dropped of M`，不要把 Viewport 的 1920×1080 当作解码分辨率。把暂停位置、实际 Current 和两项帧数写入 `stats.json`。帧数为同一播放器会话的累计计数，可能包含回拨前的播放，不从它推算采样期间的净掉帧数。
4. 用 `yt exit` 执行 `app_launcher -t com.samsung.tv.cobalt-yt`。等待 Cobalt 退出，复核 boot ID、本板 HDMI1 信号源或 Home 焦点。退出可等几十秒。然后用 `yt report` 出 CPU、内存表和曲线。若片尾后已自动连播，写明缺失原因到 `run-01/stats-missing.txt`，仍可生成 CPU 和内存报告。

   ```text
   yt record-stats --video-id LXb3EKWsInQ --current <Current> --dropped <丢帧> --frames <总帧> --position <暂停时间>
   yt clean-screens
   yt exit
   yt report
   ```

### 截屏和临时文件

`yt screen` 用 `enlightenment_info -dump_screen` 把画面写到板端唯一临时文件。SDB 拉取后校验 SHA-256 并删除板端文件。命令返回工作站临时图片路径。只用来确认页面和读数，读完运行 `yt clean-screens` 清理工作站图片。`yt exit` 也会清理。本地作业中断时，用同一清理命令扫尾。推送只含数值、命令、校验值、文本证据和数据曲线。排除所有截图、视频画面及 Stats 的 sCPN。

## 常见失败

| 现象 | 处理 |
| --- | --- |
| 深链接启动成功但仍在启动页或广告 | 等界面稳定。只在明确高亮 Skip 时确认。打开控制条核对标题，确认仍未进入视频后再考虑在 YouTube 主页用搜索键盘输入标题、选中对应的 5:13 视频。 |
| 画质菜单识别不清 | 通过截图核对选中的一行和勾选标记。用解码日志核实 3840×2160，Stats 分辨率降到 1440p 时如实记录。 |
| 齿轮或 Stats 路径移动 | 确认播放器控制条中的齿轮，按实际行次移动。每次确认前核对焦点。 |
| 到 T0 + 240 s 时尚未在 0:00 | 保留该次为试跑，退出并准备新的一次。两组沿用同一固定间隔。 |
| 暂停后出现广告面板 | 确认 Dismiss 画面后按一次返回，复核原视频标题和冻结的播放位置。 |
| 自动跳到下一条或 Stats ID 不符 | 这次的目标视频掉帧读数缺失。保留 CPU、内存和解码证据，另起正式尝试。重新打开目标取得的帧数只算能力验证。 |
| 采样过程出现广告或解码分辨率变化 | 等采样结束统一检查日志和 Stats，记录发生的窗口。按实际分辨率和播放状态判定。 |
| 读屏为黑色或 OCR 把 2160 认错 | 看标题、控件和菜单是否正常绘制，等待动画完成后重拍。人工核对必要的三行。 |
| SDB、身份、USB 或健康检查异常 | 检查本板的 boot ID、USB 基线和停止条件。保留原始证据。按 v7 处理 hid_samsung 的 Unknown symbol 及 D 状态 SIGKILL 记录。 |

## 输出与 REPORT 模板

默认在 `~/.local/state/x24ul-youtube/<serial>/<UTC 运行时间>/` 写数据。每个镜像的正式结果复制到本板目录。一次正式样本应包括：

| 文件 | 内容 |
| --- | --- |
| `prepare/ready.json`、`prepare/*-kernel-health.json` | 身份、CLK_TCK、热启动和健康检查 |
| `run-01/baseline.json`、`playback-timing.json` | HDMI1 确认时间、T0、开播与暂停、各采样和清缓存的板端 uptime |
| `run-01/T000-sample.txt.gz`、`T030-sample.txt.gz` 至 `T300-sample.txt.gz` | 带分区标题的原始 CPU、负载、进程及线程、内存文本 |
| `run-01/T030-decoder.txt` 至 `T300-decoder.txt` | 解码器格式日志 |
| `run-01/key-actions.txt`、`screen-checks.txt`、`stats.json`、`post-exit.txt` | 按键、截图校验值、读数和退出证明 |
| `memory.csv`、`cpu.csv`、`top-processes.csv` | 逐点内存、逐窗 CPU 与清缓存耗时、每窗口 CPU 前五 |
| `REPORT.md`、`playback-curves.png` | 结果摘要和上下两幅同轴曲线 |

可使用 `yt report` 生成以下结构，再补充广告、缓冲、实际 4K 判定及任何协议偏差。

```markdown
# 板号 / 镜像 / YouTube 4K

## 条件与操作
BUILD_ID、内核、USB、启动健康、HDMI1 等待、T0 至开播计划与实测间隔。
深链接、画质确认、T300 暂停、Stats 采集和退出收据。

## 视频和帧
Video ID、Current 分辨率、掉帧 / 总帧、掉帧率、内核解码证据。

| 内存（MiB） | T0 | 10 点平均 | 峰值 |
| --- | ---: | ---: | ---: |
| vd_memps TOTAL PSS | | | |
| MemAvailable | | | |
| Cobalt PSS | | | |

| CPU 指标 | 10 窗平均 % | 峰值 % |
| --- | ---: | ---: |
| 整机 | | |
| CPU0 | | |
| CPU1 | | |
| CPU2 | | |
| CPU3 | | |
| Cobalt（单核） | | |

附 CPU 窗口、drop_caches 时刻和耗时、每窗进程前五。
![CPU 和内存曲线](playback-curves.png)

## 限制
首个 CPU 窗口的实际时长、广告或解码变化、帧统计覆盖范围和现场声音核实状态。
```
