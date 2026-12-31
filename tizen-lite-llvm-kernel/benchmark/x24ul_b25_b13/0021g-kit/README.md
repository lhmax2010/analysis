# X24UL kit v2.1.1-llvm

来源是 VD_GCC_Os_Checking 的 1eebb03b34e0837e43a80c2207cf5bca7889963d。31 个原文件中 30 个逐字节一致。变更是 collect.py 的 SDB shell 传输，另加 test_shell_transport.py。memhold 文件随源版本原样保留，本轮未运行。采样时间、命令正文、阈值、跑分、返回状态解析和冻结二进制不变。v7.5 的日志判定只在工作站测量包装器中实现。[完整 diff](v2.1.1-llvm.diff) · [kit SHA-256](KIT-SHA256SUMS)

按原请求的 UTF-8 字节数分流。最多 900 B 走原传输。更长的请求先将相同脚本 gzip 加 base64；仍超过 900 B 时，将原脚本用 SDB 推入板端独占的 /root/lite0015-sdb.XXXXXXXX，通过 stdin 交给同一 sh，成功或失败都走清理。临时目录按请求隔离，避免 P2 与其他采集线程重名。Python 3.10 工作站测试为 65/65。v7.5 判定另用已保留的 A / D 内核日志验证，非豁免的 Call trace、panic、Unknown symbol 和 RCU stall 仍为阻断项。[顶层测试](test-kit.txt) · [round 测试](test-round.txt) · [v7.5 日志测试](test-v75-health.txt)

## .13 空闲板验证

同一 D 启动上，旧 Netflix 请求 2,467 B，SDB 4.2.36 返回 error: service name too long。新方式执行实际 netflix_presence，走 push 分支。与独立推送、执行的本地解码脚本一致：脚本为 1,812 B，板上独立 SHA-256 与工作站对应文件一致；boot ID、CLK_TCK 和 Netflix 的 PID、starttime、可执行文件路径一致。两个实时采样的 uptime 与瞬时读取错误可以不同。另用 162 B 的 gzip inline 请求验证 1,600 B 的确定输出。验证前后仍是同一 boot，没有重启。结束检查未发现新建的传输临时目录。未动 .25。[板端验证](board13/result.json) · [命令收据](board13/commands.jsonl) · [验证脚本](validate_transport.py)
