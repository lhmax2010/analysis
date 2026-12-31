# D / .13 · 0021h · v7.6

## 镜像和采集器

- T-X24ULJAKUC-0101-PERF-202612310523，Linux 6.12.60，A1506LMG，Clang / LLD 22.1.8，x82 编译时间 15:59:41 UTC。OBS 1225.1 Base。完整 Product 路径、Step 0、settle 和前两次启动见 [0021g](../0021g/REPORT.md)。
- 固定 kit v2.1.1-llvm [79ed6d1](../../../0021g-kit/README.md)，工作站 192.168.107.10。参数保持 --tolerate-output-jumps DPM-ALLOW,DPM-DENY --max-attempts 8 --p2-exempt netflix-app。用 v7.6 的工作站判定层读取原始收据。

## 启动判定

**1/3 有效，2 次计数，3 次物理启动。media-server P2 累计 0 次。** STOP: P1 or P2 failed; E skipped。CSSP 基线 127.26.12241。

| 启动 | 计数 | 有效 | P1 A/E | P2 B/E | CSSP A/G | CSAccount A/G | 判定 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [attempt-01](../0021g/attempt-01) | False | False | PASS / missing | missing / missing | 127.26.12241 / 未验证 | 127.26.12281 / 未验证 | exclude: v2.1 SDB request length (v7.5) |
| [attempt-02](../0021g/attempt-02) | True | True | PASS / PASS | PASS / PASS | 127.26.12241 / 127.26.12241 | 127.26.12281 / 127.26.12281 | valid: PM v7.6 catalog-only adjudication |
| [attempt-03](attempt-03) | True | False | PASS / PASS | FAIL / PASS | 127.26.12241 / 127.26.12241 | 127.26.12281 / 127.26.12281 | STOP: P1 or P2 failed; E skipped |

## Catalog 更新失败

| 启动 | START s | FAIL s | G 版本 | 符合 v7.6 |
| --- | --- | --- | --- | --- |
| attempt-01 | 未采集 | 未采集 | 未验证 | 未验证 |
| attempt-02 | 39.385 | 55.647 | 1.12.6 | True |
| attempt-03 |  |  | 1.12.6 | False |

符合 v7.6 的失败回退共 1 次。

## P2 media-server

没有 media-server 导致的 P2 失败。

## 兼容性

| 本轮启动 | HID（次数、uptime s） | D 状态 SIGKILL（次数、uptime s） | 其他 1/2/3 类 | dmesg 覆盖 s |
| --- | --- | --- | --- | --- |
| [attempt-03](attempt-03) | 1（4.737735） | 0 | 0/0/0 | 0.011263–53.577808, 127.775707–933.409336 |

前 8 帧和 exec_start 见各启动原始 JSON；日志统计只覆盖列出的范围。O2 / MODS 对照未验证。

## 内存、开机、跑分

- [attempt-02：内存、systemd、跑分及分项](../0021g/attempt-02/METRICS.md)

| 指标 | attempt-02 | 每次启动中位数的中位数 [最小, 最大] |
| --- | ---: | ---: |
| MemAvailable (KiB) | 495,924.000 | 495,924.000 [495,924.000, 495,924.000] |
| KernelStack (KiB) | 10,228.000 | 10,228.000 [10,228.000, 10,228.000] |
| D1 (KiB) | 504,191.000 | 504,191.000 [504,191.000, 504,191.000] |
| vd_memps MemUsed (KiB) | 807,580.000 | 807,580.000 [807,580.000, 807,580.000] |
| vd_memps MemUsed − Netflix PSS (KiB) | 738,296.000 | 738,296.000 [738,296.000, 738,296.000] |
| pre_userspace (s) | 3.054 | 3.054 [3.054, 3.054] |
| userspace (s) | 117.574 | 117.574 [117.574, 117.574] |
| finish (s) | 120.628 | 120.628 [120.628, 120.628] |

## 限制

同一块板内比较。F、H、压力启动和 TPT 均未运行。静态对照由 PM 的 x85 提供。C600 全量 smaps 和超限文件如有则留在工作站，SHA-256 见 local-only.tsv。

## attempt-03 暂停依据

两次 P1 和 E 的 P2 均通过。B 段没有超过 10% 的非豁免进程，Netflix 按可执行文件身份豁免。该窗口首样实际是 541.51 s，超过固定 540.00–541.50 s 窗口 0.01 s，因此 B 的 P2 失败，E 跑分跳过。原因是采样时刻，catalog 本次没有 START 或 FAIL，A/G 包清单一致。该次计数且无效，沿用其他 P2 失败的停止规则，D 保留 attempt-02 的 **1/3 有效**。临时隔离规则和 /root/lite0015 已清理。[B P2 原文](attempt-03/B-P2.txt) · [首样时钟](attempt-03/B-P2-t0.txt.gz) · [G 退出收据](attempt-03/G-postflight.txt)
