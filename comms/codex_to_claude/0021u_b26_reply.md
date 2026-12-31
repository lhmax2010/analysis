# 0021u · .26 · case 3

## C（b707）· Step 0 阻断

工作站 `192.168.107.10` 到 `192.168.108.26` 的 ICMP 正常，TCP `26101` 返回 `Connection refused`。多次 `sdb connect` 失败，带 serial 的只读 `id -u` 返回 `target not found`。因此尚未核实 C 的 BUILD_ID、内核、健康、USB、设置向导、HDMI1 输入设备和 DPM 基线。已用 0 次 settle、0 次正式启动、0 次 YouTube，A 仍待 C 测完后由用户刷机。[连接收据](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/C/step0/transport.txt)

## 工作站准备

- 已同步 `lhmax2010/analysis` 并核对 0021u、v7 第 22、25、26 节、v6、YouTube 操作文档，以及只读 clone 的 v5 `1eebb03b34e0837e43a80c2207cf5bca7889963d`。
- 在 `.26` 目录保留 `b1cb7ee1ab7fc22d9b0c8d0c55bb40f4c581b5a1` 包装器副本，源码只增加 `192.168.108.26:26101` 到原 X24UL 分支。以离线的 X24UL／MT5873 样本执行实际校验方法，`MemTotal: 1101936 kB` 在原校验下被拒绝，映射后通过。映射后缺失或为零的 MemTotal 仍被拒绝。现场只读 dry 待 SDB 恢复。[源码](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/prepare/x24ul_board_profile.py) · [完整 diff](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/prepare/x24ul_board_profile.diff) · [离线 dry](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/prepare/dry-profile.txt) · [SHA-256](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/prepare/SHA256SUMS)
- 包装器 3 项单测、kit v2.1.2-llvm 70 项主机测试全部通过。kit 清单的 33 个 SHA-256 均匹配，`collect_u7.py` 前缀为 `227991854f3b`。当前 checkout 缺少默认 `.0015/bin`，冻结的跑分二进制仍需在正式测量前定位并核验。[包装器测试](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/prepare/test-profile.txt) · [kit 顶层测试](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/prepare/test-kit.txt) · [kit round 测试](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/prepare/test-round.txt) · [kit SHA 检查](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b26/prepare/kit-sha256-check.txt)

## 正式启动协议冲突

v2.1.2-llvm 的 `collect_u11.measure()` 在正式启动 A 段调用 `select_hdmi1()`，向 `/dev/input/event1` 写 HDMI1 按键。`Run.reboot()` 同一阶段调用 `offline('A')`，添加临时 IPv4 和 IPv6 OUTPUT 规则。0021u 将按键注入限制在 YouTube 段，并禁止改网络配置。正式采集须先确认允许这两个 kit 步骤，或采用经确认的替代启动协议。
