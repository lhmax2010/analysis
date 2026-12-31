# .26 · C（b707）· Settle

第 1 次启动将 CSSP 从 `127.26.12111` 更新到 `127.26.12301`。按用户决定使用 8 次上限。
随后 7 次的 G 包清单均无版本差异，但安装器每次都报告 default-actions-catalog 从 `1.12.6` 更新到 `2.0.0` 的 SUCCESS，G 仍为 `1.12.6`。
这些记录不满足仅有 START 和 FAIL 的豁免条件。连续稳定次数为 0，按 v5 第 5 节的上限规则转入正式测量。

前两次观察至 uptime 720 s。随后已确认有版本变化的启动在 uptime 至少 360 s、安装器安静至少 120 s 且没有未结束事务后收尾。候选稳定启动沿用 720 s。
工作站监控进程重连时沿用已核对的同一个 boot ID，表中为实际热启动次数。

| 启动 | Boot ID | G uptime（s） | CSSP | G 版本变化 | 安装器版本变化 | 连续稳定 |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| [1](settle/boot-01/installer-this-boot.json) | `14156c5f-9d5c-4155-be51-828ced8a471e` | 725.82 | `127.26.12301` | 40 | 40 | 0 |
| [2](settle/boot-02/installer-this-boot.json) | `0d07615b-0d6f-4240-85b6-7dc07933ce9a` | 728.43 | `127.26.12301` | 0 | 1 | 0 |
| [3](settle/boot-03/installer-this-boot.json) | `714653f5-fc31-4e75-b401-784cda49ca0b` | 395.12 | `127.26.12301` | 0 | 1 | 0 |
| [4](settle/boot-04/installer-this-boot.json) | `2f15faca-59ca-45b9-af77-a8af560e7242` | 375.51 | `127.26.12301` | 0 | 1 | 0 |
| [5](settle/boot-05/installer-this-boot.json) | `ef33eca4-4443-4b4b-bc1a-d77e5cbd32fc` | 387.12 | `127.26.12301` | 0 | 1 | 0 |
| [6](settle/boot-06/installer-this-boot.json) | `e9a7c32f-db20-425d-87e9-c400893c8480` | 384.72 | `127.26.12301` | 0 | 1 | 0 |
| [7](settle/boot-07/installer-this-boot.json) | `d87c4e8e-8935-4986-862d-0a507c76715e` | 371.62 | `127.26.12301` | 0 | 1 | 0 |
| [8](settle/boot-08/installer-this-boot.json) | `d958e302-5aa6-40e2-bd1e-a14f6f472b82` | 378.16 | `127.26.12301` | 0 | 1 | 0 |

[完整判定和版本差异](settle/settle.json) · [启动及接续记录](settle/worker.log)
