# 0021f · A / .25

## BUILD / IMAGES

- T-X24ULJAKUC-0101-PERF-202612310518，Product 20261231.3，Linux 6.12.60，A1503LMG，Clang 和 LLD 22.1.8，x82 内核时间 15:50:49 UTC。OBS 1225.1 Base，utpa2k 修复 CL 14613380。
- 发布物见 PM guide。Product 路径 http://repos.vd.sec.samsung.net/priv/168.219.236.53:81/PRV/builds/b622/19799622/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.3/ 。QB 编号、manifest MD5、其余 shelve 和 build.conf 未从板端验证。
- 工作站 192.168.107.10，analysis 起点 27df198。kit 及冻结二进制 SHA-256 见 [预检](../../../0021e-preflight/prep-sha256.txt)，kit 提交为 1eebb03b34e0837e43a80c2207cf5bca7889963d。v7.4 只读日志包装器另存。参数为 --workstation 192.168.107.10 --tolerate-output-jumps DPM-ALLOW,DPM-DENY --max-attempts 8 --p2-exempt netflix-app。

## 结果

**STOP: Unexpected class 1 or class 2 kernel message**。Settle 状态为 STOP: Unexpected class 1 or class 2 kernel message。

| Settle | boot ID | 应用版本变化 | CSSP 版本 | 安装器行 |
| --- | --- | --- | --- | --- |
| 1 | fbd11ee4-eaf4-43b7-ba25-873c4d4273d8 | True | 127.26.12241 | 80 |
| 2 | d724f636-d1f5-4c8e-b3bd-15accb89d3d7 | True | 127.26.12241 | 4 |
| 3 | b134ef0a-8d46-4236-b9c5-0decbef62148 | False | 127.26.12241 | 4 |
| 4 | f368f940-76c6-4fda-983d-d2e301c3a671 | False | 127.26.12241 | 4 |

| 正式启动 | 计数 | 有效 | P1 A/E | P2 B/E | CSSP A/G | CSAccount A/G | 判定 |
| --- | --- | --- | --- | --- | --- | --- | --- |

## 兼容性

| 启动 | HID 符号（次数、uptime s） | sdbd D 状态及 ptmx_open（次数、uptime s） | 其他类 1/2/3 | 可读 dmesg 范围（s） |
| --- | --- | --- | --- | --- |
| [settle-25-01-resume](settle-25-01-resume) | 1（4.806062） | 2（28.319248, 34.496750） | 0/0/0 | 0.000000–42.398378, 512.285606–693.632372 |
| [settle-25-02](settle-25-02) | 1（4.454327） | 1（27.629983） | 0/0/0 | 0.011479–41.553599, 4.395817–184.071490 |
| [settle-25-03](settle-25-03) | 1（4.698935） | 0 | 0/0/0 | 0.000000–29.381533, 4.789636–188.717501 |
| [settle-25-04](settle-25-04) | 1（4.701130） | 1（30.091334） | 1/0/0 | 0.000000–43.085439, 4.848702–184.619413 |

计数仅覆盖表中仍可读的区间。每条 sdbd 的原文及其前后 SDB 命令见逐启动 JSON。时间接近不证明因果。总部 O2 / MODS 同口径结果未验证。

## 限制

- 按各板 USB 基线，使用 PERF、HDMI1 空信号源及临时网络隔离。F、H、压力启动和 TPT 均未运行。实际声音由现场确认。x85 静态对照待 PM。
- C600-smaps.gz 和超限原件留在工作站，本目录仅存 SHA-256 和大小。

## 内存、开机和跑分

本轮无通过判定的正式启动。原始采样仅供排查。
## 停测证据

Settle 第 4 次在 70.649024 s 记录 DN_fication-app[1] 在 D 状态收到 SIGKILL，70.649055 s 打出 Call trace。栈包含 wait_for_completion_io、z_erofs_runqueue 和 z_erofs_readahead。这条栈与 v7.4 放行的 sdbd-user / ptmx_open 不同，按原停止条件收尾。第 4 次应用版本与第 3 次一致，CSSP 是 127.26.12241。没有正式启动，本轮 **0/3 有效**。该栈的根因和总部 O2 / MODS 是否也出现均未验证。[完整 dmesg](settle-25-04/end-dmesg.txt.gz) · [分类与时间](settle-25-04/end-kernel-health.json) · [应用版本](settle-25-04/end-system.txt)

A 的可读日志共记 4 条 hid_samsung 符号消息、4 条 sdbd-user / ptmx_open 事件。后者分别落在 settle 第 1、2、4 次的 SDB 重连阶段，均在首次成功的同 boot 身份探测前。四条事件各自在估计时间前后 5 s 有重连或身份探测命令。首次成功的 SDB 收据和按时间排序的前后命令见逐启动 v74-events.json，不能从时间相关性认定谁触发了 SIGKILL。
