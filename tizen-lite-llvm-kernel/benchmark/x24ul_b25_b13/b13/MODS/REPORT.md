# .13 MODS b253 · Step 0、settle 与正式启动

MODS BUILD_ID 为 T-X24ULJAKUC-0101-PERF-202612300208。板上 Clang 20.0.0git（6a84af704f57）、GNU ld 2.43、A1214DKG 和 Tue Dec 29 11:20:08 UTC 2026 符合更正后的要求。native-home 在前台，向导、utpa2k、声卡、失败单元及 PipelineTV 检查通过。[Step 0](step0/result.json)

Step 0 已加载模块 D 108 个，MODS 108 个。D 独有 无，MODS 独有 无。Kingston 直连 1-2、0951:177f，普通文件 3,217 个、116,275,276,628 B。

Settle 共 3 次，连续无应用版本变化 2 次，末次 CSSP 127.26.12301。D 正式启动的 CSSP 为 127.26.12241。每次 settle 保持联网，540–600 s 检查 media-server。[逐次记录](settle/settle.json)

正式启动 1/2 有效，计数 1/4，物理启动 1/6。使用 v2.1.2-llvm、.13 X24UL 包装器、原版 A 段 HDMI1 和临时 OUTPUT 隔离。四个跑分程序与 build.txt SHA-256 一致，主机测试 70/70。

| 尝试 | 有效 | 计数 | 判定 |
| --- | --- | --- | --- |
| [attempt-01](attempt-01/verdict.json) | 是 | 是 | A–E/G complete and P1/P2 passed. |
