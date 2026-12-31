# .25 B（b684）· Official MLGO

TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.2，BUILD_ID T-X24ULJAKUC-0101-PERF-202612310514.
Linux 6.12.60，A1408LMG，15:52:04 UTC，clang / LLD 22.1.8。X24UL 包装器绑定 .25，USB 和 A 相同，均无 U 盘。[Step 0](step0/REPORT.md) · [settle](settle/result.json)

kit v2.1.2-llvm，工作站 192.168.107.10，参数使用耐受 DPM-ALLOW,DPM-DENY、max-attempts 8、P2 豁免 netflix-app、P2 首样放宽 3.5 s。外层计数限制为 4 次计数和 6 次物理启动。
CoreMark、Dhrystone、Whetstone 和 micro 的工作站与板端 SHA-256 由 kit 核对。Dhrystone 使用 33,190,000 runs 和板端 CLK_TCK 调整。

有效 **2/2**，计数 **2/4**，物理 **3/6**。

| 启动 | 计数 | 有效 | P1 A / E | P2 B / E | CSSP A / G | 判定 |
| --- | --- | --- | --- | --- | --- | --- |
| [attempt-01](attempt-01/) | 否 | 否 | PASS / missing | missing / missing | 127.26.12301 / 未验证 | excluded: operator interrupted collection; physical boot only |
| [attempt-02](attempt-02/REPORT.md) | 是 | 是 | PASS / PASS | PASS / PASS | 127.26.12301 / 127.26.12301 | valid |
| [attempt-03](attempt-03/REPORT.md) | 是 | 是 | PASS / PASS | PASS / PASS | 127.26.12301 / 127.26.12301 | valid |

H、压力启动和 TPT 按 0021u 计划留空。全量 C600 smaps 保留在工作站。声音未做现场听测。

## Settle

扩展上限为 8 次，完成 7 次；连续版本稳定 2 次。判定为 stable。
CSSP 为 A 127.26.12241、B 127.26.12301。本轮记录版本差异。 [安装更新](settle/boot-02/install-events.json) · [settle 判定](settle/result.json)

| 启动 | 版本变化 | CSSP | hid_samsung | D 状态 SIGKILL | 其他第 1 / 2 / 3 类 |
| --- | --- | --- | ---: | ---: | ---: |
| [boot-01](settle/boot-01/) | 有 | 127.26.12111 | 1 | 0 | 0 / 0 / 0 |
| [boot-02](settle/boot-02/) | 有 | 127.26.12301 | 1 | 0 | 0 / 0 / 0 |
| [boot-03](settle/boot-03/) | 有 | 127.26.12301 | 1 | 0 | 0 / 0 / 0 |
| [boot-04](settle/boot-04/) | 有 | 127.26.12301 | 1 | 0 | 0 / 0 / 0 |
| [boot-05](settle/boot-05/) | 有 | 127.26.12301 | 1 | 0 | 0 / 0 / 0 |
| [boot-06](settle/boot-06/) | 无 | 127.26.12301 | 1 | 1 | 0 / 0 / 0 |
| [boot-07](settle/boot-07/) | 无 | 127.26.12301 | 1 | 2 | 0 / 0 / 0 |
