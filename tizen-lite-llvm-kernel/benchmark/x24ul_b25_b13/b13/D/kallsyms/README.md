# 0021d · .13 镜像 D 的运行时符号

按 x82 核实为 D（A1506LMG、2026-12-30 15:59:41 UTC、Clang/LLD 22.1.8），BUILD_ID 尾号 `202612310523`。取样前后，唯一 established SDB 连接是工作站 `192.168.107.10`。已使用当时的 SDB 权限只读采集，boot ID 一致。[采集前](identity-before.txt) · [采集后](identity-after.txt) · [命令记录](commands.jsonl)

`kptr_restrict=1`。板端 `wc -l` 与 gzip 解包都得到 **93,067 行**，地址均为非零。可读的 `/proc/config.gz` 不可用，运行内核配置的 KALLSYMS 选项未验证。[采集摘要](capture.txt) · [行数、地址策略和配置](counts-and-config.txt) · [符号原始 gzip](kallsyms.txt.gz)

## 改刷前复采

同一 D 启动，uptime 4113.07 s，gzip 解包仍为 93,067 行。两次快照的解包内容相同。复采用作本轮 D/A 比较输入。[复采命令](capture-02/commands.jsonl) · [复采摘要](capture-02/capture.txt) · [复采 gzip](capture-02/kallsyms.txt.gz)
