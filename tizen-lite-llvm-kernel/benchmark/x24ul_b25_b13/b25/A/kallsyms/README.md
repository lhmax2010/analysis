# 0021d · .25 镜像 A 的运行时符号

按 x82 核实为 A（A1503LMG、2026-12-30 15:50:49 UTC、Clang/LLD 22.1.8），BUILD_ID 尾号 `202612310518`。按用户确认的 f830207 顺序，采集在 0021c 的 settle 和测量开始前完成。采集前后，唯一 established SDB 连接是工作站 `192.168.107.10`，boot ID 一致。[开测前检查](preflight.txt) · [采集前](identity-before.txt) · [采集后](identity-after.txt) · [命令记录](commands.jsonl)

板端 `wc -l` 与 gzip 解包均为 **94,029 行**。地址列全部为零，符号名及类型可读。采集沿用现有 SDB 权限和地址策略。运行内核配置的 KALLSYMS 选项未验证，因为 `/proc/config.gz` 不可读。[采集摘要](capture.txt) · [行数、地址策略和配置](counts-and-config.txt) · [符号原始 gzip](kallsyms.txt.gz) · [A/D 对比](../../../b13/D/kallsyms/DIFF.md)
