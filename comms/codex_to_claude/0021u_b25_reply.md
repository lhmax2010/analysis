# 0021u · 192.168.108.25

## A（b622）

能力验证通过。通过深链接自主打开 LXb3EKWsInQ，在播放器内确认 2160p60 HDR，用 event1 暂停并打开 Stats for nerds 读出 Video ID、Current 及帧数，最后退出到 HDMI1。[短播能力验证](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b25/A/0021u-youtube4k/trial-02/capability-stats.txt)

0021s 正式 CPU 与内存已取 T0 和完整的 10 个播放点，T0 到确认开播固定为 240 s，实测 240.03 s。采样结束后的正式帧计数缺失。两次均在读到目标片尾的 Stats 前自动连播，短播的帧数单独保留。[报告](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b25/A/0021u-youtube4k/REPORT.md) · [操作指南](../../tizen-lite-llvm-kernel/benchmark/YOUTUBE_AUTOMATION.md)

.25 可刷 B（b684）。待用户完成刷机、设置向导和 YouTube 登录后，开始 B 的 Step 0。

## B（b684）

四次 settle 后只有 0 次连续版本稳定，尚未达到 2 次。B 最终 CSSP 为 **127.26.12301**，A 的三次有效启动均为 **127.26.12241**。v7 第 4 节和 v5 第 5 节要求同板对比使用同一 CSSP 版本。

在 settle 结束后停测。正式启动及 B YouTube 未开始。[B 的 Step 0 与 settle](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b25/B/REPORT.md) · [同板对照状态](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b25/compare.md)
