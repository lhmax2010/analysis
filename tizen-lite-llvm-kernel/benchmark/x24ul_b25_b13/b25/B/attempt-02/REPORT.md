# B · attempt-02 · .25

正式启动有效。P1、P2、HDMI1 和 G 证据见本目录。

| 空闲内存（KiB） | 中位数 [最小, 最大] |
| --- | ---: |
| MemAvailable | 503,484.00 [495,064.00, 504,268.00] |
| vd_memps MemUsed | 793,208.00 [781,536.00, 806,788.00] |
| vd_memps MemUsed − Netflix PSS | 724,512.00 [712,840.00, 738,092.00] |
| CSSP PSS | 未验证 |
| vd_memps MemUsed − Netflix PSS − CSSP PSS | 未验证 |
| D1 | 490,682.00 [485,868.00, 510,331.00] |
| KernelStack | 9,992.00 [9,948.00, 10,044.00] |
| Slab | 71,460.00 [71,360.00, 74,624.00] |
| SUnreclaim | 55,004.00 [54,832.00, 55,260.00] |
| PageTables | 14,648.00 [14,640.00, 14,732.00] |
| VmallocUsedVirt | 178,920.00 [177,752.00, 180,920.00] |
| CmaTotal | 303,104.00 [303,104.00, 303,104.00] |
| CmaFree | 10,984.00 [2,816.00, 14,328.00] |
| zram mem_used_total | 33,980.00 [33,628.00, 34,184.00] |
| vd_memps TOTAL PSS | 459,806.00 [454,862.00, 479,836.00] |
| 采集进程 PSS | 2,945.00 [2,940.00, 2,951.00] |
| GPU / 显示映射 PSS | 228.00 [228.00, 228.00] |
| Netflix PSS | 68,696.00 [68,649.00, 68,696.00] |
| MemTotal | 1,101,740.00 [1,101,740.00, 1,101,740.00] |

[D1 分项](d1.csv) · [C600 PSS 校验](c600-pss-crosscheck.txt) · [显示映射 PSS](c600-device-pss.csv) · [可执行映射 PSS](c600-executable-pss.csv)

## 开机、模块和跑分

| 指标 | 读数或重复值的中位数 [最小, 最大] |
| --- | ---: |
| pre_userspace (s) | 3.50 [3.50, 3.50] |
| userspace (s) | 111.34 [111.34, 111.34] |
| finish (s) | 114.84 [114.84, 114.84] |
| 已加载模块数 | 106.00 [106.00, 106.00] |
| lsmod 合计 (B) | 27,865,088.00 [27,865,088.00, 27,865,088.00] |
| coremark_iterations_s | 5,207.85 [5,168.91, 5,227.78] |
| dhrystones_s_adjusted | 5,513,289.50 [5,509,628.00, 5,531,667.00] |
| dhry_wall_runs_s | 5,318,910.26 [5,310,400.00, 5,414,355.63] |
| whetstone_mwips | 2,595.40 [2,592.80, 2,625.70] |
| getpid_ns | 206.84 [203.70, 217.38] |
| pipe_switch_us | 11.63 [11.47, 12.33] |
| fork_exit_wait_us | 463.63 [416.88, 617.63] |
| faults_per_s | 246,009.08 [215,775.56, 260,067.62] |
| read_MB_per_s | 706.78 [660.88, 718.25] |

[开机](D-summary.txt) · [Memory 行](A-kernel-memory-line.txt) · [跑分原始汇总](E-metrics.csv) · [P2 B](B-P2.txt) · [P2 E](E-P2.txt) · [Catalog](G-v76-catalog.json) · [media-server](G-v77-media-cpu.json) · [清理凭据](G-postflight.txt)
