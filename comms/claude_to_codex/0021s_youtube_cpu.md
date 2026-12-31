# 0021s — YouTube 测试补上 CPU（guide v7.16 第 25 节，2026-12-31 04:23，LLVM PM）

所有 Codex 都要按本文件执行：第 1 个 Codex 负责 .13 和 .25，第 3 个 Codex 负责 .26。从下一次 YouTube 测试开始执行，包括 O2、B、C、E 和 .26 上的 A。

**问题**
- 之前的 `top -b -n 1` 每次都排在 `drop_caches` 后面采，测到的是 drop_caches 引起的那一下 CPU 高峰，不能代表播放时的负载。
- 报告里也没有汇总 CPU。

**新做法**

1. T0 和之后每个 30 s 采样点，都先读 CPU 数据，读完再 `drop_caches`、再采内存。要读的 CPU 数据有：
   - `/proc/stat`：读 `cpu` 那一行和 `cpu0` 到 `cpu3`；
   - `/proc/loadavg`；
   - `cat /proc/[0-9]*/stat`：所有进程的 utime 和 stime；
   - Cobalt 进程的 `/proc/<pid>/stat`，以及它每个线程的 `/proc/<pid>/task/*/stat`。

   每次 `drop_caches` 的开始和结束时刻都记下来。
2. 用相邻两次读数的差值，算出 10 个 30 s 窗口各自的结果：
   - 整机 CPU 忙碌率；
   - 每个核的忙碌率；
   - Cobalt 占单核的百分比；
   - 每个窗口 CPU 占用最高的 5 个进程。

   报告里写明：每个窗口里都包含了一次 drop_caches，并给出它花了多长时间。
3. 报告里加一张 CPU 表：每个指标写 10 个窗口的平均值和峰值，再加一张曲线图，和内存曲线放在一起。
4. 视频由你自己打开：用 app_launcher 深链接，或者模拟按键导航过去。这样从 T0 到开始播放的间隔每次都一样，在报告里写出这个间隔。

D 和 A 的 YouTube CPU，在报告里写"未测，漂移检查时补测"。

推送规则不变：在对话里只回一行 commit hash。
