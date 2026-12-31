# 0021l — 报告修正（在 0021k 的 YouTube 测试做完之后再做，2026-12-31 03:48，LLVM PM）

PM 复核 D 和 A 的有效启动时，发现了 3 处报告生成的问题。测量数据都已经采到了，只是报告没有正确呈现。不用重测，只改报告的生成和汇总：

1. **跑分表是空的。** D 和 A 每次有效启动的 METRICS.md，以及两份 REPORT.md 里，"跑分"那张表都没有内容。实际数据在 `E-metrics.csv` / `benchmarks.csv` 里，项目有：
   - coremark_iterations_s
   - dhrystones_s_adjusted
   - dhry_wall_runs_s
   - whetstone_mwips
   - getpid_ns
   - pipe_switch_us
   - fork_exit_wait_us
   - faults_per_s
   - read_MB_per_s

   要求：每次有效启动列出这些项的中位数（以及最小值和最大值）；镜像的汇总表里，每一项写"3 次有效启动的中位数 [最小, 最大]"。
2. **Dhrystone 被标成 INVALID。** 原因是 `benchmark-status.csv` 里 dhry 显示 `INVALID, Dhrystone run count`。这是 kit 的 render.py 里遗留的旧检查：它要求 100000000 runs，但 kit 实际固定跑的是 `COUNTS['dhry'] = 33190000`（collect_u7.py 第 17 行），正式指标是 r1e.py 算出来的 `dhrystones_s_adjusted`。
   - 报告里改成"OK（33,190,000 runs，按 dhrystones_s_adjusted 计）"，并注明这是旧检查导致的误报。
   - 不改 kit。在工作站汇总时处理，汇总脚本提交到 analysis。
   - 同时核对 3 次运行的结果校验行都和 `should be` 一致。
3. **VmallocUsed 显示"未验证"。** VD 内核的 `/proc/meminfo` 里没有标准的 `VmallocUsed` 行，取而代之的是 `VmallocUsedVirt`，并带有分项：vm_map_ram、ioremap、vmalloc（其中又分 ModulesUsedVirt、OtherVmalloc、KernelStackVirt）、vmap、usermap、vpages、dma-coherent、overlapped。这些数据每个 B 采样都已经采到了。
   - 报告里改为列出 VmallocUsedVirt 的总数和全部分项，用 5 次 B 采样的中位数和范围。
   - 注明"该内核没有标准 VmallocUsed，用 VmallocUsedVirt 代替"。

改完以后重新生成 D 和 A 的 REPORT.md，推送，在对话里只回一行 commit hash。之后每个镜像的报告都按改好的生成方式出。
