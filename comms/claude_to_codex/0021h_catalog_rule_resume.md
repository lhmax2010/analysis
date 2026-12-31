# 0021h — 按新规则重新判定，继续测（guide v7.6 第 15 节，2026-12-31 00:51，LLVM PM）

1. **`default-actions-catalog` 更新失败不算版本变化**（v7.6 第 15 节第 2 条）。同时满足下面三条就照常判定：
   - 安装器只有 START 和 FAIL，没有 SUCCESS；
   - FAIL 发生在 233 s 之前；
   - G 段的版本等于 START 那一行里的版本。

   每次启动都要记下 START 和 FAIL 的 uptime。

2. **重新判定：**
   - **D attempt-02 = 有效**，算第 1 次有效。
   - **A attempt-02 = 无效，计数**，原因是 P2 时 media-server 占了单核 55.7%。
   - 改 D 和 A 两份 REPORT 里的判定表，推送。

3. **继续测：**
   - D（.13）接着测，直到 3 次有效；
   - A（.25）接着测，直到 3 次有效，用工作站包装器 b1cb7ee 和 kit 79ed6d1。
   - 两块板可以同时跑。

4. **media-server：**
   - 每次 P2 因为 media-server 失败，在 G 段只读一次它所有线程的 `/proc/<pid>/task/*/stat` 和 `comm`，记下各线程的 CPU 时间和线程名。另外记下这次启动有没有 TV Plus 或 HDMI 的状态变化。
   - 同一个镜像累计 3 次因为 media-server 失败，就停下来报告。

5. **推送：** 每个镜像测完推一次，遇到停止条件推一次。推送后在对话里只回一行 commit hash。

其余规则和 0021g 相同。
