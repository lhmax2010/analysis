# 0021g · A / .25

## BUILD / IMAGES

- T-X24ULJAKUC-0101-PERF-202612310518，Product 20261231.3，Linux 6.12.60，A1503LMG，Clang 和 LLD 22.1.8，x82 内核时间 15:50:49 UTC。OBS 1225.1 Base，utpa2k 修复 CL 14613380。
- 发布物见 PM guide。Product 路径 http://repos.vd.sec.samsung.net/priv/168.219.236.53:81/PRV/builds/b622/19799622/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.3/ 。QB 编号、manifest MD5、其余 shelve 和 build.conf 未从板端验证。
- 工作站 192.168.107.10，analysis 起点 c05b15a。kit 及冻结二进制 SHA-256 见 [预检](../../../0021e-preflight/prep-sha256.txt)。v2.1.1-llvm kit 验证提交 79ed6d1bcd0a722323475eec45ef15400eec1a2f，见 [传输、日志包装器和 SHA-256](../../../0021g-kit)。参数为 --workstation 192.168.107.10 --tolerate-output-jumps DPM-ALLOW,DPM-DENY --max-attempts 8 --p2-exempt netflix-app。

## 结果

**STOP: Collector stopped or validity gate failed: RuntimeError: Board model or MemTotal changed**。沿用 0021f settle，CSSP 为 127.26.12241。A 的第 3 和第 4 次 settle 应用版本一致，D 的第 2 和第 3 次一致。

| Settle | boot ID | 应用版本变化 | CSSP 版本 | 安装器行 |
| --- | --- | --- | --- | --- |
| 1 | fbd11ee4-eaf4-43b7-ba25-873c4d4273d8 | True | 127.26.12241 | 80 |
| 2 | d724f636-d1f5-4c8e-b3bd-15accb89d3d7 | True | 127.26.12241 | 4 |
| 3 | b134ef0a-8d46-4236-b9c5-0decbef62148 | False | 127.26.12241 | 4 |
| 4 | f368f940-76c6-4fda-983d-d2e301c3a671 | False | 127.26.12241 | 4 |

| 正式启动 | 计数 | 有效 | P1 A/E | P2 B/E | CSSP A/G | CSAccount A/G | 判定 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [attempt-01](attempt-01) | True | False | missing / missing | missing / missing | 未验证 / 未验证 | 未验证 / 未验证 | STOP: Collector stopped or validity gate failed: RuntimeError: Board model or MemTotal changed |

## 兼容性

| 启动 | HID 符号（次数、uptime s） | 所有进程 D 状态 SIGKILL（次数、uptime s） | 其他类 1/2/3 | 可读 dmesg 范围（s） |
| --- | --- | --- | --- | --- |
| [attempt-01](attempt-01) | 1（4.543578） | 1（26.012731） | 0/0/0 | 0.093083–46.925620 |

按进程合计（本轮正式启动可读区间） · sdbd-user 1。

计数只覆盖表中可读区间。D 状态 SIGKILL 的进程、exec_start 和前 8 帧见逐启动 JSON。sdbd 另附 SDB 命令时间相关记录。O2 / MODS 同口径尚未验证。

## 限制

- 记录与基线相同的 USB 设备，PERF 镜像。临时网络隔离已清理，停止前还未注入 HDMI1。F、H、压力启动和 TPT 均未运行。实际声音由现场确认。x85 静态对照待 PM。
- C600-smaps.gz 和超限原件留在工作站，本目录仅存 SHA-256 和大小。

## 内存、开机和跑分

本轮无通过判定的正式启动。原始采样仅供排查。

## .25 的停止原因

- 首次正式启动的 A 段已核实 BUILD_ID 和 x82 内核，UID 恢复为 0。板上报告 dtsversion 为 14573941_0_x24ul_1.5G、设备树为 MediaTek MT5873、MemTotal 1,101,936 kB，与 .25 的 Step 0 相同。
- 固定 kit 的 collect_u7.py 对末段为 25 或 26 的地址进入 KantSU2e 校验。r1.py 的该分支要求标识 kantsu2e 和 807,608 kB，因此本轮作为 X24UL 的 .25 在 A 段报 Board model or MemTotal changed。已保存 kit 的原始判定。没有进入 P1、HDMI1 注入或任何正式采样。当前为 0/3 有效，1 次物理启动。
- 同一 boot ID 的收尾收据可读。采集器回收了自己加入的 3 条临时 OUTPUT 规则。v7.5 的两条例外按规则记录，均不是这次停止的条件。

[板子身份](attempt-01/A-board.txt) · [内核](attempt-01/A-kernel.txt) · [采集器时间线](attempt-01/timeline.log) · [收尾身份](attempt-01/G-postflight.txt)
