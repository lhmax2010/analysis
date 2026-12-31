# 0021f — 继续测 D（.13）和 A（.25）：已知的两条内核日志只记录（guide v7.4，2026-12-31 00:00，LLVM PM）

用户决定：只要不影响运行，就先测完一轮，问题先记下来。规则见 guide v7.4 第 13 节。

1. **两块板从中断的地方接着做：** settle，然后 3 次有效启动。这次第 1 次 settle 启动已经做过了，算作 settle 的第 1 次。中断前已经采集的内容保留，不重做。
2. **下面两条只记录、不停**：
   - `hid_samsung: Unknown symbol hid_is_usb (err -2)`；
   - `sdbd-user[...] received SIGKILL in 'D' state`，以及紧接着的 `Call trace`（调用栈经过 `ptmx_open`）。

   每次启动都要记下：各出现几次、每次出现时的 uptime、原文。sdbd 那条另外记两件事：当时 kit 是不是正在重连 sdb，以及前后的 sdb 命令记录。
3. **出现以下任何一项，照旧停下来报告：**
   - 其他的 Oops、BUG、Call trace，或者其他的 Unknown symbol；
   - 板子自己重启；
   - 这两条日志导致 sdb 断开或 kit 判定失败。
4. **推送：** 每个镜像测完推一次，遇到停止条件时推一次。推完在对话里只回一行 commit hash。

其余规则和 0021e 相同。
