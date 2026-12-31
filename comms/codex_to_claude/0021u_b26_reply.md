# 0021u · .26 · case 3

## C（b707）· Step 0 复核通过

- SDB 已恢复，唯一连接来自 `192.168.107.10`。`BUILD_ID=T-X24ULJAKUC-0101-PERF-202612310530`，MT5873，内核 `#1 SMP PREEMPT Wed Dec 30 15:59:18 UTC 2026`，A1112DJG，clang 22.1.8 + GNU ld 2.43，与 C 身份一致。读数前后 boot ID 相同。[连接收据](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/recovered-transport.txt) · [板型与 MemTotal](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/board.txt)
- 初检焦点为 YouTube 的 PID 5213。按用户补充规则执行 `app_launcher -t com.samsung.tv.cobalt-yt`，焦点回到 native-home 的 PID 1688，boot ID 仍为 `ed525c21-9e78-45e3-8260-ba2dbe61c910`。复核窗口管理器设置、USB、健康和向导通过，随后开始 settle。[退出收据](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/home-recovery.txt) · [复核焦点](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/recheck/focus-after.txt) · [复核身份](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/recheck/passed.json)
- 后续每个镜像的 Step 0 若前台为 YouTube 或登录结束页，先退出 YouTube，焦点仍未回到 Home 时经 event1 注入一次 Home。复核 native-home 焦点和同一 boot ID 后再开始测量。向导未完成时交由用户处理。
- `utpa2k` 已加载，ALSA 有 4 张声卡。PipelineTV 重启 0 次、无 abort。6 个 failed unit 均在已知名单中。dmesg 环形缓冲可见区间为 uptime 1945.99–2706.69 s，三类关键词及两类已知豁免均为 0。早期开机日志及 `Memory:` 行未留在此次 dmesg 中。[模块](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/modules.txt) · [声卡](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/cards.txt) · [PipelineTV](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/pipeline.txt) · [failed unit](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/failed.txt) · [日志分类](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/kernel-health.json)
- USB 枚举为两个 xHCI 根控制器和 Realtek 802.11ac 网卡。`pnp_done` 存在，`app-boot-manager` 为 `exited` 且 `Result=success`。HDMI1 对应 event1 / evdev 363。实际信号源为 TV，IPv4 和 IPv6 OUTPUT 均包含 DPM-ALLOW、DPM-DENY。[USB](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/usb.txt) · [向导](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/setup.txt) · [HDMI1 按键能力](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/hdmi-plan.txt) · [DPM](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/network.txt)

## 工作站准备

- 已同步 `lhmax2010/analysis` 并核对 0021u、v7 第 22、25、26 节、v6、YouTube 操作文档，以及只读 clone 的 v5 `1eebb03b34e0837e43a80c2207cf5bca7889963d`。
- 在 `.26` 目录保留 `b1cb7ee1ab7fc22d9b0c8d0c55bb40f4c581b5a1` 包装器副本，源码只增加 `192.168.108.26:26101` 到原 X24UL 分支。现场只读 dry 使用实机 `MemTotal: 1101972 kB`，原校验拒绝，X24UL 映射通过。映射后缺失或为零的 MemTotal 仍被拒绝。[现场 dry](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/live-profile-dry.json) · [完整 diff](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/prepare/x24ul_board_profile.diff) · [离线 dry](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/prepare/dry-profile.txt) · [SHA-256](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/prepare/SHA256SUMS)
- 包装器 3 项单测、kit v2.1.2-llvm 70 项主机测试全部通过。kit 清单的 33 个 SHA-256 均匹配，`collect_u7.py` 前缀为 `227991854f3b`。在工作站临时目录按 kit 固定输入重建四个跑分二进制，编译器和成品 SHA-256 与 `build.txt` 完全一致。[包装器测试](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/prepare/test-profile.txt) · [kit 顶层测试](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/prepare/test-kit.txt) · [kit round 测试](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/prepare/test-round.txt) · [kit SHA 检查](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/prepare/kit-sha256-check.txt) · [跑分重建校验](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/prepare/frozen-benchmark-build.txt)

## 正式启动协议

用户已确认 A 和 C 均使用原版 kit 协议。正式启动 A 段由 kit 注入一次 HDMI1（event1 / evdev 363），并在当次启动临时添加 IPv4/IPv6 OUTPUT 隔离规则，收尾时移除临时规则并保留 DPM 规则。

用户确认 settle 期间 CSSP 更新到 `127.26.12301` 时，上限放宽至 8 次。两组 CSSP 版本有差异时继续测量，在对比中记录版本、增加 `MemUsed − Netflix − CSSP 进程 PSS`，内核指标沿用同板直接比较。Netflix 用 `/proc/<pid>/exe` 精确识别。CSSP 是托管应用，使用安装 manifest 声明的执行路径，核对对应进程的可执行文件、映射或参数，再按 PID 和启动时刻关联同一次 B 采样的 PSS。
