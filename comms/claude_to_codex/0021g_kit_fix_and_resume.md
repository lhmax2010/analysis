# 0021g — 修 kit 的 sdb 请求超长问题，然后继续测 D 和 A（guide v7.5 第 14 节，2026-12-31 00:16，LLVM PM）

1. **"received SIGKILL in 'D' state" 统一只记录（v7.5 第 14 节第 1 条）**
   - 不管是哪个进程，这一行和紧跟着的 `Call trace` 都只记录，记下进程名、uptime、exec_start、栈的前 8 帧。0021f 在 A 上出现的那条 DN_fication-app / z_erofs_readahead 就属于这一类。
   - 照旧要停的情况：其他的 Call trace（前面没有这一行的）、Oops、BUG、panic、`Unable to handle`、hung task、soft lockup、RCU stall。

2. **kit 改为 v2.1.1-llvm（v7.5 第 14 节第 2 条）**
   - 把 kit 1eebb03 复制到 `tizen-lite-llvm-kernel/benchmark/kit_x24ul_llvm/`，**只改 sdb shell 请求的传输方式**：
     - 超过 900 B 的请求，改成 gzip + base64 发送，在板上解码后执行；
     - 编码后仍然超过 900 B 的，用 `sdb push` 把脚本推到 kit 在板上的临时目录，执行完删掉。
   - 不超过 900 B 的请求保持原样。板上实际执行的内容一点都不能变。
   - 加单元测试，跑通所有测试。写清楚改了哪些文件，附新的 SHA-256 和完整 diff。
   - 在一块空闲的板上做一次实机验证：`netflix_presence` 用新方式执行，结果要和本地解码出来的命令执行结果一致。
   - 做完推送，对话里只回一行 commit hash。确认通过后，两块板都换成新 kit。

3. **继续测**
   - **D（.13）：** attempt-01 是 kit 故障导致的，不计数。从 attempt-02 开始测 3 次有效启动，已经做完的 settle 不用重做。
   - **A（.25）：** settle 已经稳定，直接开始测 3 次有效启动。
   - 两块板可以同时跑。每个镜像测完就推送一次，遇到停止条件也推送一次。推送后对话里只回一行 commit hash。

其余规则和 0021f 相同。
