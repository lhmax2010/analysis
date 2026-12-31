# 0021g · D / .13

## BUILD / IMAGES

- T-X24ULJAKUC-0101-PERF-202612310523，Product 20261231.5，Linux 6.12.60，A1506LMG，Clang 和 LLD 22.1.8，x82 内核时间 15:59:41 UTC。OBS 1225.1 Base，utpa2k 修复 CL 14613380。
- 发布物见 PM guide。Product 路径 http://repos.vd.sec.samsung.net/priv/168.219.236.56:81/PRV/builds/b765/19799765/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.5/ 。QB 编号、manifest MD5、其余 shelve 和 build.conf 未从板端验证。
- 工作站 192.168.107.10，analysis 起点 c05b15a。kit 及冻结二进制 SHA-256 见 [预检](../../../0021e-preflight/prep-sha256.txt)。v2.1.1-llvm kit 验证提交 79ed6d1bcd0a722323475eec45ef15400eec1a2f，见 [传输、日志包装器和 SHA-256](../../../0021g-kit)。参数为 --workstation 192.168.107.10 --tolerate-output-jumps DPM-ALLOW,DPM-DENY --max-attempts 8 --p2-exempt netflix-app。

## 结果

**v7.6 复核：1/3 有效，1 次计数，2 次物理启动**。沿用 0021f settle，CSSP 为 127.26.12241。A 的第 3 和第 4 次 settle 应用版本一致，D 的第 2 和第 3 次一致。

| Settle | boot ID | 应用版本变化 | CSSP 版本 | 安装器行 |
| --- | --- | --- | --- | --- |
| 1 | ed89b936-5fe1-4447-9ed6-218390780ab6 | True | 127.26.12241 | 82 |
| 2 | 7378fcf5-61b7-411a-b89c-d447ff1f765a | False | 127.26.12241 | 2 |
| 3 | 77d7bacf-41eb-485c-b7aa-017b3f9a04e4 | False | 127.26.12241 | 4 |

| 正式启动 | 计数 | 有效 | P1 A/E | P2 B/E | CSSP A/G | CSAccount A/G | 判定 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [attempt-01](../0021f/attempt-01) | False | False | PASS / missing | missing / missing | 127.26.12241 / 未验证 | 127.26.12281 / 未验证 | exclude: v2.1 SDB request length (v7.5) |
| [attempt-02](attempt-02) | True | True | PASS / PASS | PASS / PASS | 127.26.12241 / 127.26.12241 | 127.26.12281 / 127.26.12281 | v7.6 第 15 节复核有效 |

## 兼容性

| 启动 | HID 符号（次数、uptime s） | 所有进程 D 状态 SIGKILL（次数、uptime s） | 其他类 1/2/3 | 可读 dmesg 范围（s） |
| --- | --- | --- | --- | --- |
| [attempt-02](attempt-02) | 1（4.743494） | 0 | 0/0/0 | 0.010956–50.504275, 123.771196–926.649575, 619.001434–1426.910890 |

计数只覆盖表中可读区间。D 状态 SIGKILL 的进程、exec_start 和前 8 帧见逐启动 JSON。sdbd 另附 SDB 命令时间相关记录。O2 / MODS 同口径尚未验证。

## 限制

- 按各板 USB 基线，使用 PERF、HDMI1 空信号源及临时网络隔离。F、H、压力启动和 TPT 均未运行。实际声音由现场确认。x85 静态对照待 PM。
- C600-smaps.gz 和超限原件留在工作站，本目录仅存 SHA-256 和大小。

## 内存、开机和跑分

attempt-02 计入正式结果。[内存和跑分表](attempt-02/METRICS.md)

## attempt-02 复核证据

- 运输修复经本次实际启动复核，Netflix presence 正常返回，此启动走完 A、C、B、D、E、G。两次 P1 和两次 P2 都 PASS。118.36 s 注入 HDMI1，C 前读回 SOURCE_TYPE_HDMI1 和 source_type 13。E 的 3 次 CoreMark、3 次 Dhrystone、3 次 Whetstone 和 5 次 micro 原文均已保存供复核。[A 身份](attempt-02/A-kernel.txt) · [HDMI1](attempt-02/A-HDMI1-before-C.txt) · [E 时序](attempt-02/E-runs.csv) · [E 原始组统计](attempt-02/E-metrics.csv)
- G 的包清单发现 default-actions-catalog 从 A 的 2.0.0 变为 1.12.6，installed_time 未变。安装器约 39.385 s 记录 START、55.647 s 记录 FAIL，IPv4 DROP 约 43.52 s。安装器只有 START 和 FAIL，FAIL 早于 233 s，G 版本 1.12.6 与 START 一致。按 v7.6 继续按原启动判定。CSSP 两端都是 127.26.12241。attempt-01 按 v7.5 排除，attempt-02 有效。固定采集器原始退出和计数记录保留。[包清单差异](attempt-02/G-diff-system.txt) · [安装器原文](update-13-attempt-02/installer-this-boot.txt) · [时间线](attempt-02/timeline.log)
- G 的 utpa2k、声卡和 native-home 可读，2 个变化的失败 unit 在 X24UL 已知名单，v7.5 的额外内核故障类别均无命中。收尾 boot ID 未变，临时 OUTPUT 规则和 /root/lite0015 已清理。[平台与内核收尾](attempt-02/G-platform-health.txt) · [收尾身份](attempt-02/G-postflight.txt)
