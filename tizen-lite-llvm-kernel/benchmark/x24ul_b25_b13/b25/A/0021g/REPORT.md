# 0021g · A / .25

> **旧 USB 基线，作废。** 原始收据和原判定留档。v7.7 从拔盘后的[新 USB 基线](../../USB-BASELINE-v7.7/README.md)从零计数；旧 attempt-03 在旧基线的原判定仍是 media-server 超阈值、无效且计数。

## BUILD / IMAGES

- T-X24ULJAKUC-0101-PERF-202612310518，Product 20261231.3，Linux 6.12.60，A1503LMG，Clang 和 LLD 22.1.8，x82 内核时间 15:50:49 UTC。OBS 1225.1 Base，utpa2k 修复 CL 14613380。
- 发布物见 PM guide。Product 路径 http://repos.vd.sec.samsung.net/priv/168.219.236.53:81/PRV/builds/b622/19799622/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.3/ 。QB 编号、manifest MD5、其余 shelve 和 build.conf 未从板端验证。
- 工作站 192.168.107.10，analysis 起点 c05b15a。kit 及冻结二进制 SHA-256 见 [预检](../../../0021e-preflight/prep-sha256.txt)。v2.1.1-llvm kit 验证提交 79ed6d1bcd0a722323475eec45ef15400eec1a2f，见 [传输、日志包装器和 SHA-256](../../../0021g-kit)。参数为 --workstation 192.168.107.10 --tolerate-output-jumps DPM-ALLOW,DPM-DENY --max-attempts 8 --p2-exempt netflix-app。

- .25 使用 b1cb7ee1ab7fc22d9b0c8d0c55bb40f4c581b5a1 的 [X24UL 工作站包装器](../../../0021g-kit/x24ul_board_profile.py)。该包装器仅让 .25 使用与 .13 相同的 MemTotal 可读性校验，后续镜像保持同一源码。原 attempt-01 按用户复核排除。
## 结果

**v7.6 复核：attempt-02 因 B 段 P2 media-server 无效且计数，0/3 有效**。沿用 0021f settle，CSSP 为 127.26.12241。A 的第 3 和第 4 次 settle 应用版本一致，D 的第 2 和第 3 次一致。

| Settle | boot ID | 应用版本变化 | CSSP 版本 | 安装器行 |
| --- | --- | --- | --- | --- |
| 1 | fbd11ee4-eaf4-43b7-ba25-873c4d4273d8 | True | 127.26.12241 | 80 |
| 2 | d724f636-d1f5-4c8e-b3bd-15accb89d3d7 | True | 127.26.12241 | 4 |
| 3 | b134ef0a-8d46-4236-b9c5-0decbef62148 | False | 127.26.12241 | 4 |
| 4 | f368f940-76c6-4fda-983d-d2e301c3a671 | False | 127.26.12241 | 4 |

| 正式启动 | 计数 | 有效 | P1 A/E | P2 B/E | CSSP A/G | CSAccount A/G | 判定 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [attempt-01](attempt-01) | False | False | missing / missing | missing / missing | 未验证 / 未验证 | 未验证 / 未验证 | exclude: inherited KantSU2e profile (owner decision) |
| [attempt-02](attempt-02) | True | False | PASS / PASS | FAIL / PASS | 127.26.12241 / 127.26.12241 | 127.26.12281 / 127.26.12281 | 无效，计数，media-server 单核 55.741% |

## 兼容性

| 启动 | HID 符号（次数、uptime s） | 所有进程 D 状态 SIGKILL（次数、uptime s） | 其他类 1/2/3 | 可读 dmesg 范围（s） |
| --- | --- | --- | --- | --- |
| [attempt-01](attempt-01) | 1（4.543578） | 1（26.012731） | 0/0/0 | 0.093083–46.925620 |
| [attempt-02](attempt-02) | 1（6.341107） | 0 | 0/0/0 | 0.000000–42.657106, 176.007080–939.324893 |

按进程合计（本轮正式启动可读区间） · sdbd-user 1。

计数只覆盖表中可读区间。D 状态 SIGKILL 的进程、exec_start 和前 8 帧见逐启动 JSON。sdbd 另附 SDB 命令时间相关记录。O2 / MODS 同口径尚未验证。

## 限制

- 按各板 USB 基线，使用 PERF、HDMI1 空信号源及临时网络隔离。F、H、压力启动和 TPT 均未运行。实际声音由现场确认。x85 静态对照待 PM。
- C600-smaps.gz 和超限原件留在工作站，本目录仅存 SHA-256 和大小。

## 内存、开机和跑分

本轮无通过判定的正式启动。原始采样仅供排查。

## attempt-02 停测证据

- 工作站的 .25 X24UL 包装器生效。A 段恢复到 UID 0，142.46 s 注入 HDMI1，随后读回 SOURCE_TYPE_HDMI1 和 source_type 13。A / E 的 P1 均通过。[身份](attempt-02/A-board.txt) · [HDMI1](attempt-02/A-HDMI1-before-C.txt)
- B 段 P2 在 541.49–601.74 s 失败。media-server 为单核 55.741%，GIBBON_MAIN 为 13.145%，后者的可执行文件是 Netflix。Netflix 只有在它是唯一超阈值进程时才能豁免。此窗口 bms-service 为 0.027%，两个窗口端点的前台是 org.tizen.tv-viewer，均为 HDMI1，采样未见活跃解码器。media-server 的具体负载来源未验证。E 段 P2 通过，E 跑分按固定协议跳过。[P2](attempt-02/B-P2.txt) · [t0 状态](attempt-02/B-P2-t0-TV-summary.txt) · [t1 状态](attempt-02/B-P2-t1-TV-summary.txt)
- A / G 的 CSSP 都是 127.26.12241。default-actions-catalog 在包清单从 2.0.0 变为 1.12.6，安装器约 33.946 s START、47.584 s FAIL，网络隔离约 37.61 s 插入。安装器只有 START 和 FAIL，FAIL 早于 233 s，G 版本 1.12.6 与 START 一致，符合 v7.6 的 catalog 判定。A 段 USB 文件查询另有一次 25 s 超时。P2 media-server 仍触发无效判定，并记为本镜像第 1 次同类失败。attempt-01 按用户决定排除，attempt-02 无效且计数，合计 **0/3 有效，1 次计数，2 次物理启动**。[包变化](attempt-02/G-diff-system.txt) · [安装器](update-25-attempt-02/installer-this-boot.txt) · [采集问题](attempt-02/issues.txt)
- 采集器移除了本次的 OUTPUT 规则和 /root/lite0015。收尾 boot ID 未变，v7.5 核心健康额外类别没有命中。[退出记录](attempt-02/G-postflight.txt) · [时间线](attempt-02/timeline.log)
