# 0021u · .26 · case 3

## C（b707）· Step 0 因前台应用暂停

- SDB 已恢复，唯一连接来自 `192.168.107.10`。`BUILD_ID=T-X24ULJAKUC-0101-PERF-202612310530`，MT5873，内核 `#1 SMP PREEMPT Wed Dec 30 15:59:18 UTC 2026`，A1112DJG，clang 22.1.8 + GNU ld 2.43，与 C 身份一致。读数前后 boot ID 相同。[连接收据](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/recovered-transport.txt) · [板型与 MemTotal](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/board.txt)
- **前台条件未通过。** native-home 进程为 PID 1688，实际焦点 PID 5213 的可执行文件为 `cobalt_launcher`。两个窗口管理器设置符合要求。需回到 Home 后复核，当前 settle、正式启动和 YouTube 均为 0 次。[焦点与可执行文件](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/focus.txt) · [窗口状态](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/topvwins.txt)
- `utpa2k` 已加载，ALSA 有 4 张声卡。PipelineTV 重启 0 次、无 abort。6 个 failed unit 均在已知名单中。dmesg 环形缓冲可见区间为 uptime 1945.99–2706.69 s，三类关键词及两类已知豁免均为 0。早期开机日志及 `Memory:` 行未留在此次 dmesg 中。[模块](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/modules.txt) · [声卡](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/cards.txt) · [PipelineTV](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/pipeline.txt) · [failed unit](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/failed.txt) · [日志分类](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/kernel-health.json)
- USB 枚举为两个 xHCI 根控制器和 Realtek 802.11ac 网卡。`pnp_done` 存在，`app-boot-manager` 为 `exited` 且 `Result=success`。HDMI1 对应 event1 / evdev 363。实际信号源为 TV，IPv4 和 IPv6 OUTPUT 均包含 DPM-ALLOW、DPM-DENY。[USB](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/usb.txt) · [向导](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/setup.txt) · [HDMI1 按键能力](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/hdmi-plan.txt) · [DPM](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/network.txt)

## 工作站准备

- 已同步 `lhmax2010/analysis` 并核对 0021u、v7 第 22、25、26 节、v6、YouTube 操作文档，以及只读 clone 的 v5 `1eebb03b34e0837e43a80c2207cf5bca7889963d`。
- 在 `.26` 目录保留 `b1cb7ee1ab7fc22d9b0c8d0c55bb40f4c581b5a1` 包装器副本，源码只增加 `192.168.108.26:26101` 到原 X24UL 分支。现场只读 dry 使用实机 `MemTotal: 1101972 kB`，原校验拒绝，X24UL 映射通过。映射后缺失或为零的 MemTotal 仍被拒绝。[现场 dry](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/live-profile-dry.json) · [完整 diff](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/prepare/x24ul_board_profile.diff) · [离线 dry](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/prepare/dry-profile.txt) · [SHA-256](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/prepare/SHA256SUMS)
- 包装器 3 项单测、kit v2.1.2-llvm 70 项主机测试全部通过。kit 清单的 33 个 SHA-256 均匹配，`collect_u7.py` 前缀为 `227991854f3b`。当前 checkout 缺少默认 `.0015/bin`，冻结的跑分二进制仍需在正式测量前定位并核验。[包装器测试](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/prepare/test-profile.txt) · [kit 顶层测试](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/prepare/test-kit.txt) · [kit round 测试](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/prepare/test-round.txt) · [kit SHA 检查](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/prepare/kit-sha256-check.txt)

## 正式启动协议冲突

v2.1.2-llvm 的 `collect_u11.measure()` 在正式启动 A 段调用 `select_hdmi1()`，向 `/dev/input/event1` 写 HDMI1 按键。`Run.reboot()` 同一阶段调用 `offline('A')`，添加临时 IPv4 和 IPv6 OUTPUT 规则。0021u 将按键注入限制在 YouTube 段，并禁止改网络配置。正式采集须先确认允许这两个 kit 步骤，或采用经确认的替代启动协议。
