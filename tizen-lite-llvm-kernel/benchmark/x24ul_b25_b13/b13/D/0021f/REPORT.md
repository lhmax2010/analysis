# 0021f · D / .13

## BUILD / IMAGES

- T-X24ULJAKUC-0101-PERF-202612310523，Product 20261231.5，Linux 6.12.60，A1506LMG，Clang 和 LLD 22.1.8，x82 内核时间 15:59:41 UTC。OBS 1225.1 Base，utpa2k 修复 CL 14613380。
- 发布物见 PM guide。Product 路径 http://repos.vd.sec.samsung.net/priv/168.219.236.56:81/PRV/builds/b765/19799765/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.5/ 。QB 编号、manifest MD5、其余 shelve 和 build.conf 未从板端验证。
- 工作站 192.168.107.10，analysis 起点 27df198。kit 及冻结二进制 SHA-256 见 [预检](../../../0021e-preflight/prep-sha256.txt)，kit 提交为 1eebb03b34e0837e43a80c2207cf5bca7889963d。v7.4 只读日志包装器另存。参数为 --workstation 192.168.107.10 --tolerate-output-jumps DPM-ALLOW,DPM-DENY --max-attempts 8 --p2-exempt netflix-app。

## 结果

**STOP: Collector stopped or validity gate failed: RuntimeError: (['sdb', '-s', '192.168.108.13:26101'], 'error: service name too long\n')**。Settle 状态为 stable。

| Settle | boot ID | 应用版本变化 | CSSP 版本 | 安装器行 |
| --- | --- | --- | --- | --- |
| 1 | ed89b936-5fe1-4447-9ed6-218390780ab6 | True | 127.26.12241 | 82 |
| 2 | 7378fcf5-61b7-411a-b89c-d447ff1f765a | False | 127.26.12241 | 2 |
| 3 | 77d7bacf-41eb-485c-b7aa-017b3f9a04e4 | False | 127.26.12241 | 4 |

| 正式启动 | 计数 | 有效 | P1 A/E | P2 B/E | CSSP A/G | CSAccount A/G | 判定 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [attempt-01](attempt-01) | True | False | PASS / missing | missing / missing | 127.26.12241 / 未验证 | 127.26.12281 / 未验证 | STOP: Collector stopped or validity gate failed: RuntimeError: (['sdb', '-s', '192.168.108.13:26101'], 'error: service name too long\n') |

## 兼容性

| 启动 | HID 符号（次数、uptime s） | sdbd D 状态及 ptmx_open（次数、uptime s） | 其他类 1/2/3 | 可读 dmesg 范围（s） |
| --- | --- | --- | --- | --- |
| [settle-13-01-resume](settle-13-01-resume) | 1（4.212055） | 0 | 0/0/0 | 0.000000–25.860791, 145.053068–590.539351 |
| [settle-13-02](settle-13-02) | 1（4.755343） | 0 | 0/0/0 | 0.000000–30.179123, 3.972755–184.176460 |
| [settle-13-03](settle-13-03) | 1（4.672609） | 0 | 0/0/0 | 0.000000–29.100319, 3.984710–186.304163 |
| [attempt-01](attempt-01) | 1（4.134746） | 0 | 0/0/0 | 0.000000–48.047756 |

计数仅覆盖表中仍可读的区间。每条 sdbd 的原文及其前后 SDB 命令见逐启动 JSON。时间接近不证明因果。总部 O2 / MODS 同口径结果未验证。

## 限制

- 按各板 USB 基线，使用 PERF、HDMI1 空信号源及临时网络隔离。F、H、压力启动和 TPT 均未运行。实际声音由现场确认。x85 静态对照待 PM。
- C600-smaps.gz 和超限原件留在工作站，本目录仅存 SHA-256 和大小。

## 内存、开机和跑分

本轮无通过判定的正式启动。原始采样仅供排查。
## 停测证据

D 的 settle 第 2、3 次应用版本连续未变。正式启动 01 恢复 UID 0，A 段 P1 通过，117.31 s 注入 HDMI1，随后读回 SOURCE_TYPE_HDMI1 和 source_type 13。采集在 A 段最后一个 Netflix 进程检查退出，尚未到 C 首次采样 233 s。本轮 **0/3 有效，1 次计数**。[P1](attempt-01/A-P1.txt) · [HDMI1](attempt-01/A-HDMI1-before-C.txt) · [计时日志](attempt-01/timeline.log)

失败调用是固定 kit 的 netflix_presence，SDB 4.2.36 为 2,467 B 的 shell 请求返回 error: service name too long。该次 dmesg 的 HID 消息按 v7.4 记录。随后同一个 boot ID 仍可通过 SDB 读取，采集器记录删除了 3 条临时隔离规则。该错误属于 SDB 请求长度，日志没有显示测量中重启。[调用与返回](attempt-01/v74-sdb-commands.jsonl.gz) · [退出检查](attempt-01/G-postflight.txt)

工作站离线将同一 shell 文本 gzip 后再 base64，候选请求为 986 B，解码后的 1,812 B 逐字节匹配。候选传输的设备端行为和其他长请求未验证。本次仍用固定 kit 原有传输。[工作站校验](measure-13-transport-check.log)
