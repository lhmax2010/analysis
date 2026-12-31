# X24UL kit v2.1.1-llvm

来源是 VD_GCC_Os_Checking 的 1eebb03b34e0837e43a80c2207cf5bca7889963d。31 个原文件中 30 个逐字节一致。变更是 collect.py 的 SDB shell 传输，另加 test_shell_transport.py。memhold 文件随源版本原样保留，本轮未运行。采样时间、命令正文、阈值、跑分、返回状态解析和冻结二进制不变。v7.5 的日志判定只在工作站测量包装器中实现。[完整 diff](v2.1.1-llvm.diff) · [kit SHA-256](KIT-SHA256SUMS)

按原请求的 UTF-8 字节数分流。最多 900 B 走原传输。更长的请求先将相同脚本 gzip 加 base64；仍超过 900 B 时，将原脚本用 SDB 推入板端独占的 /root/lite0015-sdb.XXXXXXXX，通过 stdin 交给同一 sh，成功或失败都走清理。临时目录按请求隔离，避免 P2 与其他采集线程重名。Python 3.10 工作站测试为 65/65。v7.5 判定另用已保留的 A / D 内核日志验证，非豁免的 Call trace、panic、Unknown symbol 和 RCU stall 仍为阻断项。[顶层测试](test-kit.txt) · [round 测试](test-round.txt) · [v7.5 日志测试](test-v75-health.txt)

## .13 空闲板验证

同一 D 启动上，旧 Netflix 请求 2,467 B，SDB 4.2.36 返回 error: service name too long。新方式执行实际 netflix_presence，走 push 分支。与独立推送、执行的本地解码脚本一致：脚本为 1,812 B，板上独立 SHA-256 与工作站对应文件一致；boot ID、CLK_TCK 和 Netflix 的 PID、starttime、可执行文件路径一致。两个实时采样的 uptime 与瞬时读取错误可以不同。另用 162 B 的 gzip inline 请求验证 1,600 B 的确定输出。验证前后仍是同一 boot，没有重启。结束检查未发现新建的传输临时目录。未动 .25。[板端验证](board13/result.json) · [命令收据](board13/commands.jsonl) · [验证脚本](validate_transport.py)

## .25 X24UL 板配置

用户批准仅在工作站包装器中让 .25 使用与 .13 相同的 X24UL 校验。它只要求 MemTotal 可读，不设数值门槛。其他目标仍调用 kit 原方法，v2.1.1-llvm 未改。之后 .25 的 1229.5 冒烟、B、C、E 和 A 漂移检查统一使用同一源码与 SHA-256。执行包装器须用同一 kit 的 PYTHONPATH，参数原样交给 collect_u11。冒烟检查使用同一包装器中的校验入口。 [源码](x24ul_board_profile.py) · [完整 diff](x24ul_board_profile.diff) · [SHA-256](BOARD-PROFILE-SHA256SUMS)

只读 dry 在 .25 当前 A 启动重现了原校验拒绝。使用包装器后，同一份现场 X24UL / MT5873、1,101,936 kB 读数通过。把已抓取的文本在工作站改成另一正数仍通过，删去 MemTotal 行时按预期拒绝。板子 boot ID 前后一致，没有重启。本轮 A 的原 attempt-01 依用户决定排除计数，沿用已稳定的 settle，从 attempt-02 开始。[干跑收据](board25-profile-dry/result.json)
