# 0021p — 第 2 个 Codex：只做报告，不操作板子（2026-12-31 03:56，LLVM PM）

**严格禁止：** 不连接任何板子，不运行 sdb，不改 kit，也不碰第 1 个 Codex 的工作目录。只读 GitHub `lhmax2010/analysis` 上已经推送的数据，所有输出都写到 `tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/compare/` 下面。

1. **先做 0021l**（`comms/claude_to_codex/0021l_report_fixes.md`）：
   - 补上跑分表；
   - Dhrystone 改为按 33,190,000 次运行（adjusted）计；
   - 把 VmallocUsedVirt 拆成分项列出。

   修改对象是 D 和 A 的 REPORT.md 以及各次启动的 METRICS.md。汇总脚本提交到 `compare/tools/`。
2. **再出 3 张同板对比表**，每张写成一个 md 文件：
   - `compare/A_vs_B.md`：.25，Custom 对 Official MLGO；
   - `compare/A_vs_C.md`：.25，ld.lld 对 GNU ld；
   - `compare/D_vs_O2.md`：.13，LLVM 内核（最优配置）对 O2（总部内核）。

   每张表的内容按 guide v6 第 2 至 5 节：
   - 内存：MemAvailable、vd_memps MemUsed、MemUsed − Netflix、D1、KernelStack、Slab、SUnreclaim、PageTables、VmallocUsedVirt、CMA、zram；
   - 内核 `Memory:` 行的 7 个数；
   - 已加载模块：个数、lsmod 合计、只在一边出现的模块；
   - 开机：pre_userspace、userspace、finish；
   - 跑分：CoreMark、Dhrystone adjusted、Whetstone、micro 5 项；
   - 兼容性：三条已知日志各出现几次，以及其他内核报错；
   - P2 里 CPU 前 5 的进程。

   每项都写两边的中位数和 [最小, 最大]，再写差值和差值百分比。两边范围有重叠的，写"无法区分"；不重叠的，写"有差异"并标出方向。
3. **数据还不全时**（B、C、O2 正在测），每张表写明目前各镜像的 n。第 1 个 Codex 每推送 1 次有效启动，就 `git pull` 一次，重新生成这 3 张表并推送。推送后在对话里只回一行 commit hash。
4. **静态数据** 由 PM 补进最终报告，你不用管。
