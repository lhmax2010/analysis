# 0021a — .13（A 镜像）开机卡在 "initial"：只读诊断（2026-12-30 22:19，LLVM PM）

**现象（用户）：** 192.168.108.13 刷了 A（b622/19799622，RELEASE_20261231.3），开机停在 "initial" 不往下走。
"initial" 是首次开机的初始设置向导，还是开机流程本身卡住，现在还不知道。

**先暂停 0021 在 .13 上的所有步骤。** .25 上已经开始的步骤照常做，但不能和本诊断同时操作 .25。

## 规则

**禁止：**
- 重启；
- 注入任何按键；
- 启动或结束应用；
- 改任何设置，包括替用户走完初始设置向导；
- 读写 Factory 项；
- 使用窗口查询白名单以外的命令，白名单见 v5 第 4 节第 5 条。

**允许：** 只读命令。

**开始前：** 先确认 .13 上只有本工作站一个 sdb 连接（v5 第 4 节第 4 步），有别的连接就停。

## 采集

在 .13 上采集，结果存到 `tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b13/A/diag_initial/`。每条命令都记下：执行时刻的 uptime、命令本身、退出码、输出。

1. **连接：** `sdb connect 192.168.108.13:26101`，然后 `sdb -s 192.168.108.13:26101 root on`。连不上就把错误记录下来，然后停止。
2. **身份和状态：**
   - `cat /proc/uptime /proc/loadavg /proc/version /etc/tizen-release`
   - `systemctl is-system-running`
   - `systemctl list-jobs --no-pager`：还在排队的 job 说明开机流程没走完，这一项最重要
   - `systemctl list-units --state=activating,failed --no-pager`
   - `systemctl --failed --no-pager`
3. **内核：**
   - `dmesg` 全文存档；
   - 按 v6 第 4 节第 1 条的三类关键词分别计数；
   - 含 `utopia`、`utpa2k`、`UtopiaOpen` 的行全部存档；
   - `dmesg` 的最后 200 行；
   - `lsmod` 全量（看 utpa2k 在不在）；
   - `cat /proc/asound/cards`。
4. **进程：**
   - `ps -eo pid,ppid,etimes,stat,pcpu,rss,wchan:32,args`，全量存档；
   - 状态是 D 的进程，逐个读 `/proc/<pid>/stack` 和 `/proc/<pid>/wchan`；
   - CPU 前 10 的进程，间隔 10 s 采两次。
5. **屏幕上是什么：**
   - `enlightenment_info -topvwins` 只执行一次，存档前 60 行；
   - `aul_window get_focused_pid`，再读这个 pid 的 `/proc/<pid>/cmdline`；
   - 查看 wizard 和 native-home 进程在不在：`ps -eo pid,etimes,args | grep -iE 'wizard|native-home|launchpad|amd'`。
6. **日志：** 这一步只读。
   - 板上有 `journalctl` 就执行 `journalctl -b --no-pager | tail -300`；
   - 有 `dlogutil` 就执行 `dlogutil -d | tail -300`；
   - 没有的工具记"无此命令"。
7. **对照：**
   - .25（D）上的第 2、3、5 步，在不影响它正在跑的流程的前提下各做一次；
   - 如果 .25 正在测量，就不做，在报告里写明。

## 结论

报告写成 `diag_initial/REPORT.md`，回答下面三个问题，每个回答都附证据所在的文件和行号。核实过的写结论，没核实的写"未验证"：
1. 卡住的是首次开机的初始设置向导（屏幕上是 wizard 窗口，systemd 已经 running 或 degraded），还是开机流程本身没走完（有 job 卡住，或有进程卡在 D 状态）？
2. 内核有没有问题：Oops、utpa2k 有没有加载、声卡在不在？
3. 和 .25（D）比，差在哪里？

推送后在对话里只回一行 commit hash。
