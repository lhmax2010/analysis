# 0021e · X24UL D / A · guide v7.3

## 准备检查

- 起点 `analysis@4d9b933`。kit 为 `VD_GCC_Os_Checking@1eebb03b34e0837e43a80c2207cf5bca7889963d`。v2.1 的 28 个文件和 4 个冻结二进制的 SHA-256 全部匹配。底层 `collect_u7.py` 为 `227991854f3be1b284f603153359c0bff9f69e4e3a1164710bc40bb34d35e452`。同一 pin 里的 3 个 v2.2 memhold 源文件也与清单匹配，这轮不执行 memhold。[摘要](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/0021e-preflight/prep-sha256.txt)
- Python 3.10 主机测试 **59/59**。只读 kit checkout 缺两个 DRYRUN 目录，初跑有两个缺文件错误。将目录链接到 analysis 内已有的原始 DRYRUN 证据后，31 个顶层和 28 个 round 测试均通过。kit 文件未改。[顶层](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/0021e-preflight/prep-test-kit.txt) [round](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/0021e-preflight/prep-test-round.txt) [原始数据哈希](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/0021e-preflight/prep-fixture-sha256.txt)
- 并行检查通过。两个独立 Python 进程各自设置 serial，各自使用 serial/BUILD_ID 目录下的 attempts、counts 和 net 标记。冻结二进制只在工作站读取，板端临时目录分别在各自设备上。没有共用的写入路径、锁文件或新建的固定本地监听端口。显式的 `sdb connect <serial>` 之外，板端命令均带 `-s <serial>`。共享 SDB 服务的可选重启分支默认关闭，当前环境未设置 `R2_RECOVER_HOST_SERVER`。如果看到争用，两块板错开执行。

## Step 0 初次收据（`0fa9dde`）

| 检查 | .25 / A | .13 / D |
| --- | --- | --- |
| 结果 | 当前可读检查通过，早期开机日志待复核 | **暂停**。ping 3/3，TCP 26101 拒绝连接，SDB 两次均未接入 |
| 身份 | `T-X24ULJAKUC-0101-PERF-202612310518`，Linux 6.12.60，`A1503LMG`，Clang 和 LLD 22.1.8，`2026-12-30 15:50:49 UTC` | 向导完成和拔掉 hub 由用户确认。当前 BUILD_ID、内核、USB 及向导收据未验证 |
| 机器 | MT5873 / Revision 0000，1,101,936 kB，System RAM `20000000–44dfffff` 和 `5fc00000–7fffffff` | 未验证 |
| 连接与向导 | 唯一 SDB peer `192.168.107.10`，标准 `sdb root on` 后 UID 0。Boot ID `dba05150-2cb4-440a-a3a7-a5b962327338`。pnp_done mtime `2026-12-30 23:16:17.052257945 -08:00`，app-boot-manager 为 active (exited)，ExecMainStatus=0 | 未验证 |
| 窗口 | `Buffer flush: on`，`Deiconify Approve: auto on`。native-home 存在且处于前台 | 未验证 |
| USB | **Logitech 已拔掉**（现场 sysfs 未枚举 046d 或 Logitech）。`1-2 090c:1000` Samsung Flash Drive，`2-1 04e8:211a` MediaTek Wireless_Device。另有两个内建 xHCI root hub，无外接 hub | 未验证 |
| 驱动 | `utpa2k` 已加载。ALSA 可列出声卡，实际声音未验证。MODS 对照待采 | 未验证 |
| HDMI1 / OUTPUT | `/dev/input/event1`，wt61p807 rc device 支持 evdev 363。IPv4 和 IPv6 都有 DPM-ALLOW / DPM-DENY | 未验证 |
| 单元和工具 | PipelineTV 对应服务 active，NRestarts=0，当前可读日志无 abort。失败 5 项均在 v5 名单中。vd_memps 存在，irq_storm 和 bpftool.service 不存在，/etc/debug 不存在 | 未验证 |

.25 的 dmesg 环形缓冲从 uptime 2028.604057 s 起。按 v6 原文三类分别有 **0 / 0 / 0** 行。首次不区分大小写的匹配多计了一条小写的 `[VDEC][574]warning: unexpected poc -26. early return`，作为解码器日志另存。保留了 `[Utopia][mvop]` 的镜像翻转不支持行。内核 journal 无可读条目，早期开机状态未验证。两板当前检查没有重启、注入按键或切换输入。纯连接检查发现 .13 未开通 SDB 后停止该板。需恢复标准 LAN SDB 后再做该板 Step 0。

[A 原始证据](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b25/A/step0) · [D 连接收据](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b13/D/step0)

## 测量限制

.25 整轮固定使用 Step 0 的 USB 配置，Logitech 已拔掉。两块板均不运行 H、压力启动或 F。静态对比由 PM 的 x85 提供。

## .13 / D · SDB 恢复后 Step 0

- 用户已恢复标准 LAN SDB。唯一 SDB peer 为 `192.168.107.10`，`sdb root on` 后 UID 0。当前 boot ID 为 `40fa5fea-1fc8-44f1-91b9-258b2fbb0794`。BUILD_ID `T-X24ULJAKUC-0101-PERF-202612310523`，Linux 6.12.60，`A1506LMG`，Clang 和 LLD 22.1.8，`2026-12-30 15:59:41 UTC`，符合 x82 的 D 身份。
- MT5873 / Revision 0000，1,102,112 kB，System RAM `20000000–44dfffff` 和 `5fc00000–7fffffff`。pnp_done mtime `2026-12-30 23:40:29.340427932 -08:00`，app-boot-manager 为 active (exited)，ExecMainStatus=0。native-home 存在且在前台，两个窗口管理器设置与要求一致。
- USB 为 `1-2 0951:177f` Kingston DataTraveler Max、`2-1 04e8:211a` MediaTek Wireless_Device，另有内建 xHCI root hub。未枚举外接 hub。这个配置作为 .13 整轮的基线。
- `utpa2k` 已加载，ALSA 可列出声卡，实际声音未验证。PipelineTV 对应服务 active、NRestarts=0，可读日志无 abort。5 个失败单元均在 v5 名单。dmesg 三类 **0 / 0 / 0**，环形缓冲从 uptime 423.574661 s 起，早期状态待复核。HDMI1 是 `event1`、evdev 363。IPv4 / IPv6 OUTPUT 都是 ACCEPT，无 DPM 跳转。vd_memps 存在，irq_storm 和 bpftool.service 不存在。[原始记录](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b13/D/step0/reconnected)

## .25 / A · 停测

首次在线 settle 热重启，boot ID 从 `dba05150-2cb4-440a-a3a7-a5b962327338` 变为 `fbd11ee4-eaf4-43b7-ba25-873c4d4273d8`。标准 `sdb root on` 后确认 UID 0，内核身份仍是 A。早期 dmesg 为 **2 / 1 / 0**：

| Uptime | 收到的内核信息 |
| ---: | --- |
| 4.806062 s | `hid_samsung: Unknown symbol hid_is_usb (err -2)` |
| 28.319277 s | `Call trace:`。紧接在 `sdbd-user[2] … received SIGKILL in 'D' state` 后，栈经过 `ptmx_open` |
| 34.496782 s | `Call trace:`。紧接在 `sdbd-user[3] … received SIGKILL in 'D' state` 后，栈经过 `ptmx_open` |

命中 guide v7 第 3 和第 5 节的停止条件。A 停在第 1 次 settle，没有正式启动，没有 HDMI1 注入、隔离规则或跑分。根因和 MODS 对照未验证。[完整 dmesg、SDB 命令及退出收据](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b25/A/settle)

## .13 / D · 停测

首次在线 settle 热重启，boot ID 从 `40fa5fea-1fc8-44f1-91b9-258b2fbb0794` 变为 `ed89b936-5fe1-4447-9ed6-218390780ab6`。标准 `sdb root on` 后确认 UID 0，内核身份仍是 D。早期 dmesg 为 **0 / 1 / 0**，在 uptime 4.212055 s 出现 `hid_samsung: Unknown symbol hid_is_usb (err -2)`，命中与 A 相同的第二类停止条件。D 停在第 1 次 settle。当前两块板均为 **0/3 有效启动**，未进入正式测量。该符号报错是否也出现在同板 MODS，以及它与两条 A 的 SDB call trace 是否相关，均未验证。[完整 dmesg、SDB 命令及退出收据](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b13/D/settle)

两块板的 Step 0 可读环形缓冲都已经覆盖了这一时间段，因此此前的 0 计数只适用于当时仍然保留的日志。首次 settle 捕获的内核 `Memory:` 行已分别保存。[A](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b25/A/settle/boot-01/early-memory-line.txt) · [D](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b13/D/settle/boot-01/early-memory-line.txt)

## 0021f / v7.4 · .13 D

Settle 已完成，CSSP 127.26.12241。首次正式启动恢复 UID 0，A 段 P1 和 HDMI1 确认通过。随后 Netflix 进程读取的长 SDB 请求被拒绝，原文是 error: service name too long。同一 boot ID 可读，临时隔离规则已由采集器清理。D 为 0/3 有效，1 次计数，已停测。[D 报告](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b13/D/0021f/REPORT.md)

## 0021f / v7.4 · .25 A

第 4 次 settle 在 70.649055 s 记录新的 Call trace。DN_fication-app[1] 在 D 状态收到 SIGKILL，栈经过 z_erofs_runqueue 和 z_erofs_readahead。该事件不属于 v7.4 的两条例外，A 已停测，0/3 有效。HID 和 sdbd-user / ptmx_open 的原文、计数、uptime 及 SDB 重连记录都已归档。[A 报告](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b25/A/0021f/REPORT.md)

## 0021g / v7.5 · kit 和 .25 A

v2.1.1-llvm 传输提交 79ed6d1bcd0a722323475eec45ef15400eec1a2f。65 个工作站测试通过，.13 上复现旧请求超长并核对了新传输的结果。[验证](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/0021g-kit/README.md)

.25 的 A 正式启动 01 在 A 段暂停。采集器按 serial 尾号 25 进入 KantSU2e 校验，要求 807,608 kB。实测身份仍是 Step 0 的 X24UL / MT5873，1,101,936 kB。临时隔离已复原，未注入 HDMI1，0/3 有效，留待 PM 确认启用 X24UL 校验。[A 报告](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b25/A/0021g/REPORT.md)

.25 X24UL 包装器提交 b1cb7ee1ab7fc22d9b0c8d0c55bb40f4c581b5a1，只读 dry 通过。A 从 attempt-02 续跑，原 attempt-01 按用户决定排除。attempt-02 在 B 段 P2 因 media-server 占单核 55.741% 停测，另有 default-actions-catalog 包版本变化、安装器 FAIL。两次 P1 通过，HDMI1 已确认，未跑 E。A 为 0/3 有效、1 次计数。输出隔离已复原。[A 最终报告](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b25/A/0021g/REPORT.md)

## 0021g / v7.5 · .13 D

D 的 attempt-02 已通过两次 P1 和 P2，USB 基线、HDMI1 和退出清理有收据，E 全部跑完。G 比对发现 default-actions-catalog 从 2.0.0 变为 1.12.6。安装器记录 START 在网络隔离前、FAIL 在隔离后，没有 SUCCESS，版本变化的完成时刻待 PM 复核。D 停在 0/3 有效、1 次计数，旧 attempt-01 排除。[D 最终报告](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b13/D/0021g/REPORT.md)

## 0021h / v7.6 · 既往判定复核

两个 attempt-02 的 default-actions-catalog 安装器都只有 START 和 FAIL，FAIL 早于 233 s，G 版本都回到 START 的 1.12.6。D 按 v7.6 计为有效，累计 1/3。A 因 B 段 P2 media-server 单核 55.741% 无效且计数，累计 0/3，也是第 1 次同类 P2 失败。固定采集器原始判定保留。[D](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b13/D/0021g/REPORT.md) · [A](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b25/A/0021g/REPORT.md)

### .13 D · attempt-03

B 段 P2 首样为 541.51 s，比冻结窗口晚 0.01 s。没有非豁免进程超阈值，catalog 未发生更新，E 没跑。该次无效计数，D 保留 1/3 有效、2 次计数，按其他 P2 失败规则暂停。[D 报告](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b13/D/0021h/REPORT.md)

### .25 A · attempt-03

B/E P2 的 media-server 为单核 62.576% / 46.361%，本镜像累计第 2 次。G 已读取 PID 1526 的 8 条线程记录；ms_storage 的累计 CPU 是 417.488 s。采样的输入状态为 HDMI1，未观察到 TV Plus 前台切换或活跃解码器。B 首样另晚于冻结窗口 0.25 s，按其他 P2 失败规则暂停，累计 0/3 有效、2 次计数。catalog 本次无 START 或 FAIL。临时规则和目录已清理。[A 报告](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b25/A/0021h/REPORT.md)

## 0021i / v7.7 · P2 容差、计数和 USB 基线

v2.1.2-llvm 加入 --p2-start-slack，默认 0。本轮两块板指定 3.5 s，B 首样合法区间为 540.00–545.00 s，E 以自己的板上取样起点计算。70 个工作站测试通过。[变更、测试和哈希](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/0021i-kit/README.md)

D attempt-03 按工具原因不计数，D 保留 1/3。续测前 .13 的 Kingston 未枚举；同一 boot 的内核日志 1272.431727 s 有原设备在 USB 1-2 断开。恢复并核实原 Kingston 基线前暂停 D。[预检](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b13/D/0021i/usb-preflight/README.md)

.25 已核实 Samsung U 盘拔掉，A 旧 USB 基线的历史报告保留。本轮新基线从零开始，有效、计数和物理启动都重新计算。[.25 新 USB 基线](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b25/USB-BASELINE-v7.7/README.md)

### .13 D · v7.7 完成

用户插回 Kingston 后核实与 Step 0 的 USB 路径和 VID:PID 一致。D 达到 3/3 有效（attempt-02、04、05），attempt-01 和 03 排除。续跑两次在 B/E 的 media-server 均为 0.000%（这些端点未观察到进程），采集器清理临时规则后停在 D。[D 报告](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b13/D/0021i/REPORT.md)

### .25 A · v7.7 完成

.25 按无 U 盘新基线从零计数，attempt-01、02、03 达到 3/3 有效。六个 P2 窗口的 media-server 均为单核 0.000%（端点未观察到进程）。该对照结果与旧基线的 U 盘扫描推断一致。两板均达到 3/3；.13 的 D 在 7f67439，.25 留在 A。[A 报告](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b25/A/0021i/REPORT.md)

## 0021q / v7.13 · YouTube 和改刷顺序

### .13 D · 已收尾

用同一视频采得 300 秒内的全部 10 个点。内核 VDEC 核实 3840×2160；读屏时播放器已回到搜索结果，Stats for nerds 的 Current 和帧计数未核实。已退出 YouTube，确认 Home 聚焦、HDMI1 和原 Kingston 基线。已进入 .25 A 的单次测试，等两板都收尾再通知改刷。[D 播放报告及取证命令](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b13/D/youtube4k/REPORT.md)

### .25 A · 已收尾

300 秒全部 10 个点已存档，解码器核实 3840×2160。最后一个样本后发送暂停键，读屏时已显示 Up next 卡片，Stats for nerds 的 Current 和帧计数未核实。已退出 YouTube，确认 Home 聚焦、HDMI1 和无 U 盘基线。两板的当前 YouTube 测试已收尾，可由用户把 .13 刷成 O2（b665），.25 刷成 B。[A 播放报告及取证命令](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b25/A/youtube4k/REPORT.md)
