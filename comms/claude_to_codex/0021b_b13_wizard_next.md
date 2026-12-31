# 0021b — .13（实际是 D）设置向导点"下一步"没有反应：只读诊断（2026-12-30 22:35，LLVM PM）

**两块板实际刷的镜像（x82 + 0021a 核实）：**
- .13 是 **D**：内核编译时间 15:59:41 UTC，编译机 A1506LMG；
- .25 是 **A**：内核编译时间 15:50:49 UTC，编译机 A1503LMG。

guide v7 已改成 v7.1：两串测试顺序对调，各镜像应有的内核身份见第 10 节。

**用户描述的现象：** .13 的首次设置向导里，点"下一步"没有任何反应，可以回到上一步，但走不下去。

**规则：** 和 0021a 相同，只读：
- 不重启；
- 不注入按键：按"下一步"的是用户，不是你；
- 不启动或结束应用；
- 不改设置；
- 不碰 Factory 项；
- 只用白名单里的窗口查询命令。

结果存到 `tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b13/D/diag_wizard/`。每条命令都记下 uptime、命令、退出码和输出。

## 1. .25（A）有没有走完向导
按 v5 第 4 节先执行 `root on`，然后读：
- `ls -l --time-style=full-iso /home/owner/share/pnp_done /opt/pnp_boot`
- `systemctl is-system-running`、`systemctl list-jobs --no-pager`
- `systemctl status com.samsung.tv.wizard.service app-boot-manager.service --no-pager -l`
- `aul_window get_focused_pid`，再读这个 pid 的 `/proc/<pid>/cmdline`
- `enlightenment_info -topvwins`，只执行一次

## 2. .13（D）：向导和相关服务的静态信息
- `systemctl cat com.samsung.tv.wizard.service app-boot-manager.service`
- `systemctl status com.samsung.tv.wizard.service app-boot-manager.service --no-pager -l`
- 向导进程（0021a 看到的 PID 432，先确认它还是向导进程）：
  - `/proc/432/status`；
  - 每个线程的 `/proc/432/task/*/stat`：读状态和 wchan，再读 `/proc/432/task/*/comm`；
  - `ls -l /proc/432/fd`；
- 网络：
  - `ip addr`、`ip route`、`cat /etc/resolv.conf`；
  - `ss -tunap`，存全量，另外单独列出属于 432 的连接（看有没有卡在 SYN-SENT 这类状态）。
- `dmesg` 最后一行的时间戳，记作 T0。

## 3. .13（D）：用户按一次"下一步"前后对比
1. 在对话里请用户：在向导当前页按一次"下一步"，按完立刻回复"已按"。
2. 收到回复后，马上采集，之后每 10 s 再采一次，共采 4 次：
   - `dmesg` 中时间戳晚于 T0 的新行；
   - 432 的每个线程的状态、wchan 和 CPU 时间（utime+stime）；
   - `ss -tunap` 中属于 432 的连接；
   - `ps -eo pid,ppid,etimes,stat,args`，和按键前对比，找新出现或退出的进程。
3. 用户按完"下一步"后，画面如果有变化，请用户在对话里描述一下；没有变化就记"无变化"。

## 4. 报告 `diag_wizard/REPORT.md`
回答下面 4 个问题，每个都附证据所在的文件和行号。没核实的写"未验证"：
1. .25（A）有没有走完向导？pnp_done 是什么时候生成的？
2. .13（D）按了"下一步"之后，向导进程有没有任何活动：线程状态变化、CPU 增加、网络连接、新进程、新的 dmesg 行？
3. 向导是不是在等网络或某个服务？`com.samsung.tv.wizard.service` 失败的原因是什么（ExecStart 和退出码）？
4. 有没有证据表明和内核有关，比如按键之后出现新的内核报错、Utopia 报错或驱动报错？

推送后在对话里只回一行 commit hash。
