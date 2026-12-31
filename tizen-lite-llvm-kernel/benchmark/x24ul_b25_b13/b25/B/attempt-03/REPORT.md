# B · attempt-03 · .25

正式启动有效。P1、P2、HDMI1 和 G 证据见本目录。

| 空闲内存（KiB） | 中位数 [最小, 最大] |
| --- | ---: |
| MemAvailable | 504,532.00 [495,580.00, 505,476.00] |
| vd_memps MemUsed | 793,840.00 [786,840.00, 811,580.00] |
| vd_memps MemUsed − Netflix PSS | 728,688.00 [721,626.00, 746,359.00] |
| CSSP PSS | 未验证 |
| vd_memps MemUsed − Netflix PSS − CSSP PSS | 未验证 |
| D1 | 499,995.00 [494,968.00, 520,001.00] |
| KernelStack | 10,028.00 [9,960.00, 10,080.00] |
| Slab | 71,652.00 [71,548.00, 74,788.00] |
| SUnreclaim | 55,164.00 [54,972.00, 55,360.00] |
| PageTables | 14,756.00 [14,676.00, 14,816.00] |
| VmallocUsedVirt | 177,560.00 [177,252.00, 179,360.00] |
| CmaTotal | 303,104.00 [303,104.00, 303,104.00] |
| CmaFree | 24,424.00 [14,896.00, 27,908.00] |
| zram mem_used_total | 32,672.00 [32,384.00, 32,948.00] |
| vd_memps TOTAL PSS | 470,406.00 [465,229.00, 490,749.00] |
| 采集进程 PSS | 2,978.00 [2,975.00, 2,981.00] |
| GPU / 显示映射 PSS | 228.00 [228.00, 228.00] |
| Netflix PSS | 65,221.00 [65,152.00, 65,242.00] |
| MemTotal | 1,101,740.00 [1,101,740.00, 1,101,740.00] |

[D1 分项](d1.csv) · [C600 PSS 校验](c600-pss-crosscheck.txt) · [显示映射 PSS](c600-device-pss.csv) · [可执行映射 PSS](c600-executable-pss.csv)

## 开机、模块和跑分

| 指标 | 读数或重复值的中位数 [最小, 最大] |
| --- | ---: |
| pre_userspace (s) | 3.93 [3.93, 3.93] |
| userspace (s) | 108.20 [108.20, 108.20] |
| finish (s) | 112.13 [112.13, 112.13] |
| 已加载模块数 | 106.00 [106.00, 106.00] |
| lsmod 合计 (B) | 27,865,088.00 [27,865,088.00, 27,865,088.00] |
| coremark_iterations_s | 5,217.55 [5,201.08, 5,260.19] |
| dhrystones_s_adjusted | 5,509,628.00 [5,495,033.00, 5,516,955.00] |
| dhry_wall_runs_s | 5,259,904.91 [5,259,904.91, 5,405,537.46] |
| whetstone_mwips | 2,581.80 [2,547.00, 2,664.70] |
| getpid_ns | 216.44 [213.17, 221.91] |
| pipe_switch_us | 11.59 [11.19, 11.73] |
| fork_exit_wait_us | 431.90 [411.12, 443.91] |
| faults_per_s | 237,312.56 [231,454.39, 240,662.17] |
| read_MB_per_s | 726.48 [715.83, 729.72] |

[开机](D-summary.txt) · [Memory 行](A-kernel-memory-line.txt) · [跑分原始汇总](E-metrics.csv) · [P2 B](B-P2.txt) · [P2 E](E-P2.txt) · [Catalog](G-v76-catalog.json) · [media-server](G-v77-media-cpu.json) · [清理凭据](G-postflight.txt)
