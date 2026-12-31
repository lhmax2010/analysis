# D / .13 · 0021i · v7.7

## 设置

- T-X24ULJAKUC-0101-PERF-202612310523，Linux 6.12.60，A1506LMG，Clang / LLD 22.1.8，x82 编译时间 15:59:41 UTC。其余发布身份、基线和 settle 见 [历史收据](../0021g/REPORT.md)。
- kit v2.1.2-llvm 提交 2e8244beb5d1415b833175c9ba7e8e63daf9aed0，见 [变更、试验和 SHA-256](../../../0021i-kit/README.md)。工作站 192.168.107.10，本轮 --p2-start-slack 3.5，同时保留 --max-attempts 8、--p2-exempt netflix-app 和 DPM 选项。
- 用户确认原 Kingston 插回原口，1-2、0951:177f 的枚举与旧基线一致。D 保留旧 attempt-02 的有效成绩，attempt-01 和 03 不计数。

## 启动判定

**3/3 有效，3 次计数，5 次物理启动。** completed。 CSSP 为 127.26.12241。

| 启动 | 计数 | 有效 | P1 A/E | P2 B/E | 判定 |
| --- | --- | --- | --- | --- | --- |
| [attempt-01](../0021g/attempt-01) | False | False | PASS / missing | missing / missing | exclude: v2.1 SDB request length (v7.5) |
| [attempt-02](../0021g/attempt-02) | True | True | PASS / PASS | PASS / PASS | valid: PM v7.6 catalog-only adjudication |
| [attempt-03](../0021h/attempt-03) | False | False | PASS / PASS | FAIL / PASS | exclude: first P2 sample at 541.51 s (PM v7.7) |
| [attempt-04](attempt-04) | True | True | PASS / PASS | PASS / PASS | valid |
| [attempt-05](attempt-05) | True | True | PASS / PASS | PASS / PASS | valid |

## media-server 和 P2 开窗

| 启动 | B 首样 s | B CPU 单核 % | E 首样 s | E CPU 单核 % |
| --- | ---: | ---: | ---: | ---: |
| attempt-01 | 未验证 | 未验证 | 未验证 | 未验证 |
| attempt-02 | 541.22 | 0.000（未见进程） | 860.15 | 0.000（未见进程） |
| attempt-03 | 541.51 | 0.000（未见进程） | 857.89 | 0.000（未见进程） |
| attempt-04 | 541.50 | 0.000（未见进程） | 859.14 | 0.000（未见进程） |
| attempt-05 | 541.45 | 0.000（未见进程） | 860.34 | 0.000（未见进程） |

CPU 取同一 P2 窗口的两次 /proc 采样差值；未出现的进程为 0，无法核实的进程为未验证。

## Catalog 和内核兼容性

| 启动 | catalog START/FAIL s | HID（次数、uptime s） | D 状态 SIGKILL（次数、uptime s） | 其他 1/2/3 类 | dmesg 覆盖 s |
| --- | --- | --- | --- | --- | --- |
| attempt-04 | 无/无 | 1（4.719517） | 1（28.285748） | 0/0/0 | 0.093526–52.081886, 123.107710–925.918927, 616.520495–1425.598518 |
| attempt-05 | 无/无 | 1（4.747022） | 0 | 0/0/0 | 0.046694–51.669008, 121.408472–926.851518, 614.527465–1425.535511 |

本轮符合 v7.6 的 catalog 失败回退 0 次。记录仅覆盖表中的可读窗口。
D 状态 SIGKILL 按进程计数 · sdbd-user 1。

## 内存、开机、跑分

- [attempt-02 各指标和明细](../0021g/attempt-02/METRICS.md)
- [attempt-04 各指标和明细](attempt-04/METRICS.md)
- [attempt-05 各指标和明细](attempt-05/METRICS.md)

| 指标 | attempt-02 | attempt-04 | attempt-05 | 中位数 [启动最小, 最大] |
| --- | ---: | ---: | ---: | ---: |
| MemAvailable (KiB) | 495,924.000 | 476,828.000 | 496,460.000 | 495,924.000 [476,828.000, 496,460.000] |
| KernelStack (KiB) | 10,228.000 | 10,532.000 | 10,220.000 | 10,228.000 [10,220.000, 10,532.000] |
| D1 (KiB) | 504,191.000 | 488,413.000 | 506,262.000 | 504,191.000 [488,413.000, 506,262.000] |
| vd_memps MemUsed (KiB) | 807,580.000 | 807,172.000 | 803,140.000 | 807,172.000 [803,140.000, 807,580.000] |
| vd_memps MemUsed − Netflix PSS (KiB) | 738,296.000 | 740,208.000 | 737,627.000 | 738,296.000 [737,627.000, 740,208.000] |
| pre_userspace (s) | 3.054 | 2.796 | 3.135 | 3.054 [2.796, 3.135] |
| userspace (s) | 117.574 | 107.277 | 117.661 | 117.574 [107.277, 117.661] |
| finish (s) | 120.628 | 110.073 | 120.797 | 120.628 [110.073, 120.797] |

## 限制

以同一板、同一 USB 基线比较。F、H、压力测试和 TPT 均未运行。O2/MODS 兼容性对照待齐；静态对照由 PM 提供。全量 smaps 和超限原件仅留工作站。

## 收尾

达到三次有效后停止。有效的是 v7.6 复核的 attempt-02、v7.7 的 attempt-04 和 attempt-05。后两次 A/E 的 P1 和 B/E 的 P2 均通过。CSSP 及 G 应用包清单稳定，G 段失败单元变化均为 X24UL 已知项。同一支 Kingston 的 USB 描述与基线相符，临时 OUTPUT 规则和采集目录按流程清理，板留在 D 的 attempt-05。[Kingston 恢复收据](usb-restored/README.md) · [最后一次收尾](attempt-05/G-postflight.txt)
