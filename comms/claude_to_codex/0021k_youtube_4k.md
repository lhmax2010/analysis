# 0021k — YouTube 4K 播放测试，有人值守（guide v7.9 第 18 节，2026-12-31 02:46，LLVM PM）

**先停下 0021j：** 用户没有改刷之前，D（.13）和 A（.25）都还在板上，先在这两个镜像上补做 YouTube 4K 测试。

**每个镜像做 2 次，每次按下面顺序：**
1. 用 `reboot` 热重启，等 600 s。这次不加网络隔离。
2. 做健康检查。
3. 记录 T0：
   - 先执行 `echo 3 > /proc/sys/vm/drop_caches`；
   - 再读 vd_memps TOTAL、`/proc/meminfo`、`top -b -n 1` 的前 15 行。
4. 在对话里请用户：用遥控器打开 YouTube，播放约定好的那个 4K 视频，手动把画质设成 2160p，全屏，然后回复"开始"。
   - 第一次测试时，请用户告诉你视频的标题和链接，记下来。之后所有镜像都用这一个视频。
5. 从用户回复"开始"起，每 30 s 采一次，共 300 s。每次采样：
   - 先 `drop_caches`；
   - 再读 vd_memps TOTAL、MemAvailable、`top -b -n 1` 的前 15 行；
   - 再读 Cobalt（YouTube）进程的 `/proc/<pid>/smaps_rollup`。
6. 300 s 后，请用户打开"详细统计信息"（Stats for nerds），报出分辨率、丢帧数和总帧数，然后退出 YouTube。

**规则：**
- 全程只读，不按键，不启动或结束应用。所有操作都由用户用遥控器完成。
- USB 基线不变：.13 插着 Kingston 那个 U 盘，.25 不插 U 盘。
- 一块板做完 2 次，就把结果写进 `<board>/<image>/youtube4k/REPORT.md` 并推送。报告包括：
  - 两次测试的曲线：vd_memps TOTAL、MemAvailable、Cobalt PSS；
  - 峰值和平均值；
  - 丢帧率；
  - 视频标题和链接、实际画质。
- 推送后在对话里只回一行 commit hash。

**D 和 A 都做完以后，** 用户再改刷，按 0021j 测 MODS 和 1229.5。之后的每个镜像（MODS、B、C、E、O2、D2）也都要做：3 次有效启动测完后，接着做这 2 次 YouTube。1229.5 不做。

## 补充（12-31 02:55）
- **视频固定用这个：** COSTA RICA IN 4K 60fps HDR，https://www.youtube.com/watch?v=LXb3EKWsInQ （ID `LXb3EKWsInQ`）。KantSU2e 那条线在 0015/0018 里用的就是它。4 次测试都用这一个。
- **解码分辨率要从日志里核实。** 用户报的是 2160p 也不能直接认：0015 r2 那次实际解码是 2560×1440。播放期间只读 dmesg 和 dlog，确认解码器分辨率是 3840×2160。确认不了的，那次测试标"未验证为 4K"。
- **T0 不能在 TV Plus 播放时采。** 采之前先切到 HDMI1，做法和 kit 正式测量时一样：往 event1 注入 keycode 363，读回 `SOURCE_TYPE_HDMI1` 确认切换成功。切换后等 60 s 再采 T0。之后请用户在 HDMI1 状态下按 Home，再打开 YouTube。
