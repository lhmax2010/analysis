# A / .25 · 0021h · v7.6

> **旧 USB 基线，作废。** 原始收据和原判定留档。v7.7 从拔盘后的[新 USB 基线](../../USB-BASELINE-v7.7/README.md)从零计数；旧 attempt-03 在旧基线的原判定仍是 media-server 超阈值、无效且计数。

## 镜像和采集器

- T-X24ULJAKUC-0101-PERF-202612310518，Linux 6.12.60，A1503LMG，Clang / LLD 22.1.8，x82 编译时间 15:50:49 UTC。OBS 1225.1 Base。完整 Product 路径、Step 0、settle 和前两次启动见 [0021g](../0021g/REPORT.md)。
- 固定 kit v2.1.1-llvm [79ed6d1](../../../0021g-kit/README.md)，工作站 192.168.107.10。参数保持 --tolerate-output-jumps DPM-ALLOW,DPM-DENY --max-attempts 8 --p2-exempt netflix-app。用 v7.6 的工作站判定层读取原始收据。
- 从 attempt-02 起，.25 使用 b1cb7ee 的 [X24UL 工作站包装器和 SHA-256](../../../0021g-kit/README.md)，和 .13 一样只要求 MemTotal 可读。

## 启动判定

**0/3 有效，2 次计数，3 次物理启动。media-server P2 累计 2 次。** STOP: A-usb Command '['sdb', '-s', '192.168.108.25:26101', 'shell', 'printf %s KAppZiBncmVwIC1xICcgL29wdC9tZWRpYS9VU0JEcml2ZUExICcgL3Byb2MvbW91bnRzOyB0aGVuCmZpbmQgL29wdC9tZWRpYS9VU0JEcml2ZUExIC1tYXhkZXB0aCAxIC10eXBlIGYgXCggLWluYW1lI / P1 or P2 failed; E skipped。CSSP 基线 127.26.12241。

| 启动 | 计数 | 有效 | P1 A/E | P2 B/E | CSSP A/G | CSAccount A/G | 判定 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [attempt-01](../0021g/attempt-01) | False | False | missing / missing | missing / missing | 未验证 / 未验证 | 未验证 / 未验证 | exclude: inherited KantSU2e profile (owner decision) |
| [attempt-02](../0021g/attempt-02) | True | False | PASS / PASS | FAIL / PASS | 127.26.12241 / 127.26.12241 | 127.26.12281 / 127.26.12281 | invalid counted: media-server P2 (PM v7.6) |
| [attempt-03](attempt-03) | True | False | PASS / PASS | FAIL / FAIL | 127.26.12241 / 127.26.12241 | 127.26.12281 / 127.26.12281 | STOP: A-usb Command '['sdb', '-s', '192.168.108.25:26101', 'shell', 'printf %s KAppZiBncmVwIC1xICcgL29wdC9tZWRpYS9VU0JEcml2ZUExICcgL3Byb2MvbW91bnRzOyB0aGVuCmZpbmQgL29wdC9tZWRpYS9VU0JEcml2ZUExIC1tYXhkZXB0aCAxIC10eXBlIGYgXCggLWluYW1lI / P1 or P2 failed; E skipped |

## Catalog 更新失败

| 启动 | START s | FAIL s | G 版本 | 符合 v7.6 |
| --- | --- | --- | --- | --- |
| attempt-01 | 未采集 | 未采集 | 未验证 | 未验证 |
| attempt-02 | 33.946 | 47.584 | 1.12.6 | True |
| attempt-03 |  |  | 1.12.6 | False |

符合 v7.6 的失败回退共 1 次。

## P2 media-server

- attempt-02：B P2 单核 55.741%，计为第 1 次；v7.6 生效前已完成该次 G，线程快照未采集。
- attempt-03：B 62.576%（PID 1526），E 46.361%（PID 1526），G 记录 8 条线程累计 CPU。采样端点均是 HDMI1。 TV Plus 状态和取样间隔限制见 [G 收据](attempt-03/G-v76-media.json)。

## 兼容性

| 本轮启动 | HID（次数、uptime s） | D 状态 SIGKILL（次数、uptime s） | 其他 1/2/3 类 | dmesg 覆盖 s |
| --- | --- | --- | --- | --- |
| [attempt-03](attempt-03) | 1（4.796608） | 1（28.396630） | 0/0/0 | 0.024227–45.957862, 163.971321–941.091417 |

按进程计数 · sdbd-user 1。

前 8 帧和 exec_start 见各启动原始 JSON；日志统计只覆盖列出的范围。O2 / MODS 对照未验证。

## 内存、开机、跑分

本轮无有效启动。未发布性能汇总。

## 限制

同一块板内比较。F、H、压力启动和 TPT 均未运行。静态对照由 PM 的 x85 提供。C600 全量 smaps 和超限文件如有则留在工作站，SHA-256 见 local-only.tsv。

## attempt-03 暂停依据

- B 和 E 的 P2 都因 media-server 超过阈值失败，分别为单核 62.576% 和 46.361%。这是 A 第 2 次同类失败（按启动计数）。该次另有独立的 B 首样越界：541.75 s，晚于 541.50 s。A-USB 文件枚举也出现 25 s 超时；启动前和 G 的文件列表相同，A/G 的 USB sysfs 清单均与基线相符。按其他 P2 时间失败的原规则暂停，暂无第 3 次同类失败。A 累计 **0/3 有效，2 次计数**。[B P2](attempt-03/B-P2.txt) · [E P2](attempt-03/E-P2.txt) · [A USB 超时](attempt-03/A-usb.txt)
- G 在 942.23 s 对 PID 1526 的 8 个线程逐个读取一次 comm 和 stat。TID 1607、ms_storage 的累计 CPU 最大，用户态 38,463 tick、内核态 65,909 tick，CLK_TCK 250，合计 417.488 s。该值是线程自启动以来的累计时间，P2 窗口内该线程单独的 CPU 增量未验证。[线程数据与状态](attempt-03/G-v76-media.json) · [线程原文](attempt-03/G-media-server-thread-raw.txt)
- 采样端点的前台都为 org.tizen.tv-viewer，A 注入之后包括 G 都是 HDMI1，没有观察到活跃解码器、TV Plus 前台切换或匹配的近期播放日志。G 列出了后台 slive-provider，不能据此判定 TV Plus 播放或引发负载，采样间隔内的状态未验证。catalog 本次没有 START 或 FAIL，A/G 包清单一致。冻结采集器清理了临时隔离和 /root/lite0015。[G 源和后台进程](attempt-03/G-media-server-TV-source.txt) · [G 退出收据](attempt-03/G-postflight.txt)
