# .25 · B（b684）· Step 0

通过。用户确认刷入 TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.2。实测 BUILD_ID 为 `T-X24ULJAKUC-0101-PERF-202612310514`，内核为 A1408LMG / clang 22.1.8 / LLD 22.1.8 / #1 SMP PREEMPT Wed Dec 30 15:52:04 UTC 2026，与 b684 指定身份一致。固定此 BUILD_ID 供后续每次启动核对。工作站无法连接私有发布目录，身份依据为用户提供的刷机记录和板端内核、产品证据。[身份](identity.txt) · [发布映射](../../../../X24UL_guide_v7_boards25_13.md)

- 原前台为 Cobalt。发出 `app_launcher -t com.samsung.tv.cobalt-yt` 后，`TA_native-home` 成为前台，Cobalt 已退出，因此无需补发 Home 键。[退出](exit-cobalt.txt) · [焦点](focus-after-exit.txt)
- `pnp_done` 存在，app-boot-manager 为 exited / success。PipelineTV 无 abort，重启数为零。utpa2k 已加载，ALSA 列出声卡，现场出声未验证。窗口管理器为 Buffer flush on、Deiconify Approve auto on。[向导](oobe.txt) · [PipelineTV](pipeline.txt) · [模块](modules.txt) · [声卡](cards.txt) · [窗口](topvwins.txt)
- USB 清单与 A 的无 U 盘基线相同。单一 SDB 会话来自 192.168.107.10。[USB](usb.txt) · [SDB](sdb-peer.txt)
- dmesg 可见范围为 268.44–584.52 s。三类非豁免日志均为 0。出现一次 D 状态 SIGKILL 及其 Call trace，按 0021u 记录。失败 unit 均在 v5 清单内。[内核日志分类](health-dmesg-health.json) · [失败 unit](failed.txt)
- 工作站包装器对 .25 绑定 X24UL。MT5873，MemTotal 为 1,101,740 KiB。只读输入通过包装器的 live profile 检查。[板型校验](x24ul-profile.txt) · [板端内存](machine.txt)
