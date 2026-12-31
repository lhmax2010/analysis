# 0021u · 192.168.108.25

## A（b622）

能力验证通过。通过深链接自主打开 LXb3EKWsInQ，在播放器内确认 2160p60 HDR，用 event1 暂停并打开 Stats for nerds 读出 Video ID、Current 及帧数，最后退出到 HDMI1。[短播能力验证](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b25/A/0021u-youtube4k/trial-02/capability-stats.txt)

0021s 正式 CPU 与内存已取 T0 和完整的 10 个播放点，T0 到确认开播固定为 240 s，实测 240.03 s。采样结束后的正式帧计数缺失。两次均在读到目标片尾的 Stats 前自动连播，短播的帧数单独保留。[报告](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b25/A/0021u-youtube4k/REPORT.md) · [操作指南](../../tizen-lite-llvm-kernel/benchmark/YOUTUBE_AUTOMATION.md)

.25 可刷 B（b684）。待用户完成刷机、设置向导和 YouTube 登录后，开始 B 的 Step 0。

## B（b684）

按用户更新，CSSP 版本差异只记录。完成 7 次 settle，连续版本稳定 2 次。正式启动有效 1/2，计数 1/4，物理 2/6。采集判定为 in progress。YouTube 尚未入表。

[B 结果](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b25/B/REPORT.md) · [同板比较](../../tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b25/compare.md)
