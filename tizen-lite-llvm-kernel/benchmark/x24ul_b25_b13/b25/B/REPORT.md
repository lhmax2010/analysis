# .25 · B（b684）· 停在 settle

Step 0 通过。B 的 BUILD_ID 为 T-X24ULJAKUC-0101-PERF-202612310514，内核匹配 b684。向导已完成，USB 与 A 一致。 [Step 0](step0/REPORT.md)

四次 settle 均检测到应用版本变化，连续稳定次数为 0。B 最终 CSSP 为 **127.26.12301**，A 的三次有效启动均为 **127.26.12241**。v7 第 4 节和 v5 第 5 节要求同板对比使用同一 CSSP 版本。

正式启动为 0 次计数 / 0 次物理启动，YouTube 测量未开始。

| Settle 启动 | 应用版本变化 | CSSP | hid_samsung | D 状态 SIGKILL | 其他 1/2/3 类 |
| --- | --- | --- | ---: | ---: | ---: |
| [boot-01](settle/boot-01/) | 有 | 127.26.12111 | 1 | 0 | 0 / 0 / 0 |
| [boot-02](settle/boot-02/) | 有 | 127.26.12301 | 1 | 0 | 0 / 0 / 0 |
| [boot-03](settle/boot-03/) | 有 | 127.26.12301 | 1 | 0 | 0 / 0 / 0 |
| [boot-04](settle/boot-04/) | 有 | 127.26.12301 | 1 | 0 | 0 / 0 / 0 |

settle 共记录 hid_samsung 4 次、D 状态 SIGKILL 0 次，其他三类分别为 0、0、0 次。Step 0 另记录一次 D 状态 SIGKILL 及其 Call trace。
工作站采集进程曾结束。第 3 次 settle 在同一 boot ID 上恢复，物理启动计作一次。

第 2 次 settle 的安装器在 uptime 45.075 s 启动 CSSP 自动更新，49.183 s 成功更新为 127.26.12301。 [安装器事件](settle/boot-02/install-events.json) · [最终判定](settle/result.json)
