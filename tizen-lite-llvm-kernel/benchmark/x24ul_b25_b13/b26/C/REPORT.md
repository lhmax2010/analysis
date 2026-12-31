# X24UL .26 · C（GNU ld 2.43）

## Build 与环境

| 项目 | 值 |
| --- | --- |
| QB | b707 / 19799707 |
| 镜像 | TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.6 |
| BUILD_ID | `T-X24ULJAKUC-0101-PERF-202612310530` |
| Manifest | `X24UL_O2_LLVMK_CustomMLGO_BFD_obs1225_QB.txt` |
| 内核 | `Linux version 6.12.60 (abuild@A1112DJG) (clang version 22.1.8, GNU ld (GNU Binutils) 2.43) #1 SMP PREEMPT Wed Dec 30 15:59:18 UTC 2026` |
| Base / 产品 | OBS llvm-standard 20261225.1 / X24UL RELEASE_20261223.7 |
| 内核模块修复 | mdp_core_mtk shelve 14613380 |
| 工作站 / serial | 192.168.107.10 / 192.168.108.26:26101 |
| Kit | v2.1.2-llvm + .26 X24UL 映射 |
| 参数 | `--workstation 192.168.107.10 --tolerate-output-jumps DPM-ALLOW,DPM-DENY --max-attempts 8 --p2-exempt netflix-app --p2-start-slack 3.5` |
| USB 基线 | 无 U 盘与外接 hub |

[镜像产物](http://repos.vd.sec.samsung.net/priv/168.219.246.232:81/PRV/builds/b707/19799707/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.6/) · [Step 0 复核](step0/recheck/passed.json) · [板型映射](../prepare/x24ul_board_profile.diff) · [kit SHA 检查](../prepare/kit-sha256-check.txt) · [跑分重建校验](../prepare/frozen-benchmark-build.txt)

## Settle 和正式启动

Settle 8 次，状态为 达到上限，未稳定。CSSP 版本 `127.26.12301`。[Settle 记录](SETTLE.md)

| 启动 | 有效 | 计数 | P1 A / E | P2 B / E | 观察 |
| --- | --- | --- | --- | --- | --- |
| [attempt-01](formal/attempt-01/verdict.json) | 是 | 是 | PASS / PASS | PASS / PASS | failed unit list changed；OUTPUT changed only by DPM jumps |
| [attempt-02](formal/attempt-02/verdict.json) | 是 | 是 | PASS / PASS | PASS / PASS | failed unit list changed |

## attempt-01 · 有效启动

[HDMI1 记录](formal/attempt-01/raw/A-HDMI1-injection.txt.gz) · [P2 B](formal/attempt-01/raw/B-P2.txt.gz) · [P2 E](formal/attempt-01/raw/E-P2.txt.gz) · [安装器](formal/attempt-01/raw/G-installer-this-boot.json) · [模块](formal/attempt-01/module-samples.json)

| 内存（KiB） | 5 点中位数 [最小, 最大] |
| --- | ---: |
| MemAvailable | 497,044.00 [489,044.00, 499,956.00] |
| vd_memps MemUsed | 822,340.00 [810,300.00, 837,536.00] |
| MemUsed − Netflix | 756,505.00 [744,370.00, 771,561.00] |
| MemUsed − Netflix − CSSP 进程 PSS | 756,505.00 [744,370.00, 771,561.00] |
| D1 | 517,895.00 [513,351.00, 536,349.00] |
| 采集程序 PSS | 2,851.00 [2,848.00, 2,859.00] |
| GPU 和显示映射 PSS | 228.00 [228.00, 228.00] |
| Netflix PSS | 65,930.00 [65,835.00, 65,975.00] |
| CSSP PSS | 0.00 [0.00, 0.00] |
| KernelStack | 10,156.00 [10,092.00, 10,228.00] |
| Slab | 68,600.00 [68,376.00, 71,756.00] |
| SUnreclaim | 51,736.00 [51,648.00, 51,976.00] |
| PageTables | 14,656.00 [14,552.00, 14,820.00] |
| VmallocUsedVirt | 178,772.00 [177,784.00, 179,748.00] |
| CmaTotal | 303,104.00 [303,104.00, 303,104.00] |
| CmaFree | 18,248.00 [10,308.00, 21,556.00] |
| zram mem_used_total | 28,524.00 [28,236.00, 28,724.00] |

[五点样本](formal/attempt-01/B-derived.csv) · [进程 PSS、路径证据和七项内核内存](formal/attempt-01/derived-metrics.json) · [C 段进程采样](formal/attempt-01/raw)

开机时间（s）pre_userspace 3.328, userspace 118.728, finish 122.056。
跑分使用固定次数，其中 Dhrystone adjusted 为 33,190,000 runs。
[开机时间](formal/attempt-01/raw/D-summary.txt.gz) · [跑分汇总](formal/attempt-01/E-metrics.csv) · [跑分每次记录](formal/attempt-01/E-runs.csv)

[A 段内核兼容性](formal/attempt-01/raw/A-compat-kernel-health.json) · [G 段内核兼容性](formal/attempt-01/raw/G-compat-kernel-health.json) · [G 段失败服务](formal/attempt-01/raw/G-failed.txt.gz)

## attempt-02 · 有效启动

[HDMI1 记录](formal/attempt-02/raw/A-HDMI1-injection.txt.gz) · [P2 B](formal/attempt-02/raw/B-P2.txt.gz) · [P2 E](formal/attempt-02/raw/E-P2.txt.gz) · [安装器](formal/attempt-02/raw/G-installer-this-boot.json) · [模块](formal/attempt-02/module-samples.json)

| 内存（KiB） | 5 点中位数 [最小, 最大] |
| --- | ---: |
| MemAvailable | 499,376.00 [489,868.00, 501,528.00] |
| vd_memps MemUsed | 784,632.00 [773,360.00, 798,660.00] |
| MemUsed − Netflix | 728,381.00 [717,061.00, 742,353.00] |
| MemUsed − Netflix − CSSP 进程 PSS | 728,381.00 [717,061.00, 742,353.00] |
| D1 | 462,475.00 [457,427.00, 481,495.00] |
| 采集程序 PSS | 1,996.00 [1,992.00, 1,998.00] |
| GPU 和显示映射 PSS | 232.00 [232.00, 232.00] |
| Netflix PSS | 56,307.00 [56,251.00, 56,321.00] |
| CSSP PSS | 0.00 [0.00, 0.00] |
| KernelStack | 10,348.00 [10,300.00, 10,396.00] |
| Slab | 69,748.00 [69,424.00, 73,236.00] |
| SUnreclaim | 52,452.00 [52,380.00, 52,700.00] |
| PageTables | 15,412.00 [15,392.00, 15,520.00] |
| VmallocUsedVirt | 180,568.00 [179,616.00, 180,640.00] |
| CmaTotal | 303,104.00 [303,104.00, 303,104.00] |
| CmaFree | 35,484.00 [26,760.00, 38,040.00] |
| zram mem_used_total | 49,240.00 [48,588.00, 49,672.00] |

[五点样本](formal/attempt-02/B-derived.csv) · [进程 PSS、路径证据和七项内核内存](formal/attempt-02/derived-metrics.json) · [C 段进程采样](formal/attempt-02/raw)

开机时间（s）pre_userspace 3.317, userspace 119.659, finish 122.975。
跑分使用固定次数，其中 Dhrystone adjusted 为 33,190,000 runs。
[开机时间](formal/attempt-02/raw/D-summary.txt.gz) · [跑分汇总](formal/attempt-02/E-metrics.csv) · [跑分每次记录](formal/attempt-02/E-runs.csv)

[A 段内核兼容性](formal/attempt-02/raw/A-compat-kernel-health.json) · [G 段内核兼容性](formal/attempt-02/raw/G-compat-kernel-health.json) · [G 段失败服务](formal/attempt-02/raw/G-failed.txt.gz)

## YouTube 4K

等待该镜像的正式启动采集结束后执行。

## 测量范围

开机和跑分为 PERF 镜像，使用原版 kit 的临时 OUTPUT 隔离与 HDMI1 空信号源。TPT、现场听音、压力启动与 H 段应用启动为未测项。完整 C600 smaps 保存在工作站，文件摘要见各启动的 C600-info 收据。
