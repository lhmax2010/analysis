# 0021b · .13（D）设置向导「下一步」只读诊断

**用户按了一次「下一步」。据用户观察，画面从有「下一步」按钮的一页跳到没有任何按钮的一页，然后停住。** 同一个 WizardApp 进程在后续约 30 s 内持续有 CPU 活动。新画面停滞的原因未验证。[按键确认，第 1 行](user-confirmation.txt#L1) · [用户的画面描述，第 1 行](user-screen.txt#L1) · [四次采样，第 3–6 行](SAMPLES.tsv#L3)

本轮以 v7.1 第 10 节 x82 映射为准。.13 的 A1506LMG、15:59:41 UTC 对应 **D**，BUILD_ID 尾号 `202612310523`。.25 的 A1503LMG、15:50:49 UTC 对应 **A**，BUILD_ID 尾号 `202612310518`。两块板的 banner 均为 Clang/LLD 22.1.8。[v7.1 身份表，第 185–199 行](../../../../../../tizen-lite-llvm-kernel/benchmark/X24UL_guide_v7_boards25_13.md#L185) · [.13 身份，第 2、6 行](d13/identity.txt#L2) · [.25 身份，第 2、6 行](a25/identity.txt#L2)

## 1. .25（A）是否完成向导

**已观测到 OOBE 完成标记，前台是 native-home。** `/home/owner/share/pnp_done` 存在，mtime 和 ctime 均为 **2026-12-30 22:15:07.660102948 PST**。文件系统未返回 birth time，首次创建时刻未验证。`app-boot-manager.service` 已正常退出，Recovery OOBE unit 退出状态为 0。焦点 PID 1618 的命令行是 `team:com.samsung.tv.native-home`，窗口标题为 `com.samsung.tv.csfs`。systemd 仍报 `starting`，唯一的启动 job 是 `was-background-update.service`。[标记，第 1–2 行](a25/pnp-markers.txt#L1) · [时间属性，第 1 行](a25/pnp-stat.txt#L1) · [unit 状态，第 1–9 行](a25/units-status.txt#L1) · [焦点，第 2 行](a25/focus.txt#L2) · [命令行，第 1 行](a25/focus-cmdline.txt#L1) · [窗口，第 19 行](a25/topvwins.txt#L19) · [系统状态，第 1 行](a25/system-running.txt#L1) · [job，第 2 行](a25/system-jobs.txt#L2)

## 2. .13（D）按键前后发生了什么

按键前确认 PID 432 的命令行为 `WizardApp.dll`，四次采样的进程起始 tick 都为 793，boot ID 始终是 `4b750593-5fe0-410a-b6f9-624b0613d84e`。按键前 dmesg 最后一行的时间戳 **T0 = 1902.736023 s**。收到「已按」后，工作站记录时间到 S01 派发相隔约 **0.22 s**。后续派发各相隔约 10 s。按键的实际硬件时间未验证。按键前线程快照与 S01 相隔约 105 s，因此这段 CPU 增量同时包含用户按键前后无法分开的活动。[按键前进程身份](baseline-ready/pid-final.txt#L1) · [T0 和 boot ID](baseline.json#L1) · [确认时间](user-confirmation-received.txt#L1) · [采样时间，第 2–6 行](SAMPLES.tsv#L2) · [逐条命令记录](after/commands.jsonl)

| 采样 | 线程采样 uptime（s） | 主线程累计 ticks | 自上次采样的可匹配线程 CPU 增量 ticks | 状态变化 / wchan 变化 | Wizard TCP 行数 | T0 后 dmesg 行数 |
|---|---:|---:|---:|---:|---:|---:|
| 按键前 | 1900.29 | 14,407 | — | — | 3 | 0 |
| S01 | 2005.07 | 14,762 | +8,320 | 0 / 0 | 3 | 906 |
| S02 | 2015.08 | 14,787 | +791 | 0 / 0 | 3 | 979 |
| S03 | 2025.08 | 14,813 | +792 | 0 / 0 | 3 | 1,082 |
| S04 | 2035.08 | 14,839 | +786 | 0 / 0 | 3 | 1,160 |

- **线程有 CPU 活动。** 五个快照各读取 102 个线程，采样时全部是 `S`，可读 wchan 全为 `0`。按键前到 S01，TID 5904 不再出现，TID 10664 新出现，两者都叫 `.NET TP Worker`。这个替换发生在约 105 s 的未观测间隔内。S01 到 S04，主线程每段增加 25–26 ticks，`RenderThread` 每段增加 457–461 ticks。按键处理线程、两次快照之间的瞬时状态以及 CPU 活动和画面变化的因果关系未验证。[全部线程读数](THREADS.tsv) · [线程差量，替换第 28–29 行，后续 CPU 第 30–64 行](THREAD_DELTAS.tsv#L28)
- **进程名单变化可见。** 采集进程之外，S01 看到新 `kworker` 和 `sleep 5` 各一个。S02–S04 各见两个新 `kworker` 和一个新 `sleep 5`，对按键前基线少了一个同属 PPID 483 的 `sleep 5`。另外有既有工作线程的名称变化。四次快照均未见新出现或退出的向导应用进程。用户操作与这些进程变化的关联未验证。[新出现、退出、改名明细，第 2–53 行](PROCESS_DELTAS.tsv#L2) · [按键前 ps](baseline-ready/ps.txt.gz) · [S04 ps](after/s04-ps.txt.gz)

## 3. 网络或服务等待

**四次快照没有发现 WizardApp 新建的 TCP/UDP 连接或处于 `SYN_SENT` 的连接。** 系统缺少 `ss`，返回 127，所以连接对比使用成功执行的 `netstat -tunap`。三条 Wizard TCP 行在基线及四次复查均相同：

- 与本机 `cms-daemon`（127.0.0.1:19155）及 `pisa-service`（127.0.0.1:19154）的两条连接均为 `ESTABLISHED`。
- 对 `44.214.188.49:443` 的连接一直为 `CLOSE_WAIT`，Recv-Q 均为 64。它在按键前已存在。

这些快照无法确认向导是否在等待服务回复、其他 IPC 或采样间隔内的短连接。地址、路由、DNS 配置与 fd 目录均已存档。S01 的 fd 列表返回 1，保留了原始错误，其余连接比较来自 `netstat`。[Wizard 连接，第 2–16 行](WIZARD_CONNECTIONS.tsv#L2) · [监听者，基线 netstat 第 3–4 行](baseline-ready/netstat.txt.gz) · [ss 和回退退出码，第 4–6 行](after/commands.jsonl#L4) · [.13 地址](d13/ip-addr.txt) · [路由](d13/ip-route.txt) · [DNS](d13/resolv-conf.txt) · [初始 fd 列表](d13/wizard-fd.txt.gz)

**可验证的失败是 Recovery OOBE 的 `ExecStart=/bin/sh -c` 退出 1。** unit 定义里有等待 pkgmgr 准备、检查 OOBE 标记以及查询或启动向导的分支。systemd 记录 `Result=exit-code`、`ExecMainPID=2455`、`ExecMainStatus=1`、`NRestarts=9`。实际运行的前台向导 PID 为 432。`app-boot-manager.service` 是仍在 `activating` 的 oneshot，主进程为 656，启动超时设为 infinity。退出 1 的具体分支、触发条件，以及它与当前向导页面停滞的关系未验证。[unit 定义摘录，第 1–14 行](d13/units-cat-extract.txt#L1) · [ExecStart 和退出状态，第 1–25 行](d13/units-show-extract.txt#L1) · [systemd 状态，第 1–11 行](d13/units-status.txt#L1)

## 4. 内核时间线

- 从 T0 到 S04 保留 **1,160 条**新 dmesg 行。S01 快照以后又新增 **254 条**。v6 的 Oops／告警、模块加载错误、lockup／stall 三类关键字在 T0 之后均为 **0**。[累计和分次计数，第 2–6 行](SAMPLES.tsv#L2) · [S04 完整新增行](S04-dmesg-since-T0.tsv)
- T0 后出现两条 Utopia 音频 `unsupported command type(26)`，时间戳 **1979.388465 s** 和 **1992.127812 s**。它们均早于第一组按键确认后的采样，S01 至 S04 之间没有新增 Utopia 关键字行。因缺少实际按键硬件时间，不能把两条消息绑定到按键。[Utopia 行，第 6–9 行](S04-dmesg-matches.tsv#L6)
- 按键确认后看到 uptime **2025.715 s** 的一组 ALSA AMP PEQ 文件处理错误。按键前，同样的消息在 1785.654、1845.670、1905.681 和 1965.699 s 已周期性出现。可验证的是既有音频错误复现，向导停滞的内核因果关系仍未验证。[基线 dmesg 第 4667–4670、5164–5167 行](baseline-ready/dmesg.txt.gz) · [T0 后的错误，第 2–5、10–11 行](S04-dmesg-matches.tsv#L2)

## 采集边界

只观测和记录，未重启、注入按键、启动或结束应用、改设置或访问 Factory。按任务规定，在确认单一 SDB peer 后，只在 .25 执行标准 `sdb root on`。.13 沿用已有 UID 0。首次基线的工作站解析器误匹配了 ps 中的命令文本，已在通知用户按键前修正并重新取得 T0。每条命令的 uptime、退出码和输出路径均在 `commands.jsonl`。额外保存了完整的进程、线程、网络和内核快照。unit 摘录保留诊断相关属性，完整 inline 单元内容仅留在工作站。.13 的 0021 测量继续暂停。[.25 命令](a25/commands.jsonl) · [.13 静态命令](d13/commands.jsonl) · [修正后的按键前基线](baseline-ready/commands.jsonl) · [按键后的四次采样](after/commands.jsonl)
