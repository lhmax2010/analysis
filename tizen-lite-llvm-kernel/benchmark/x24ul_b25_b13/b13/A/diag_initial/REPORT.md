# 0021a · .13 停在「initial」的只读诊断

**.13 的前台确实是首次设置向导，同时 systemd 的开机流程也没有结束。** `app-boot-manager.service` 的启动 job 在同一次启动中持续可见。它具体在等待什么，以及向导为何不推进，均未验证。**.13 的 0021 测量继续暂停。**

## 1. 前台和开机流程

- **前台是向导。** 在 uptime 874 s，窗口表显示 PID 432 的 `WizardApp.dll` 是 1920×1080 可见窗口，焦点查询也返回 432，进程命令行属于 `com.samsung.tv.wizard`。在 uptime 1019 s，`/run/.pkgmgr_ready` 和 `/opt/pnp_boot` 存在，未观测到 `/home/owner/share/pnp_done`。具体停在哪个页面、在等待什么，未验证。[窗口表，第 15–20 行](a/topvwins.txt#L15) · [焦点，第 1–2 行](a/focus.txt#L1) · [进程命令行，第 1 行](a/focus-cmdline.txt#L1) · [设置向导标记，第 1–4 行](a-final/wizard-markers.txt#L1)
- **系统仍在启动。** `is-system-running` 返回 `starting`，唯一的排队 job 是 28，`app-boot-manager.service start running`。它在 uptime 852.88、899.99、955.30 和 1038.92 s 均可见。该服务是 `oneshot`，启动超时为 infinity，主进程 656 在复查时是 `Ss`。Recovery OOBE 的 `com.samsung.tv.wizard.service` 为 `failed`，退出状态 1，记录到 9 次重启。这个 unit 的状态与前台向导进程的状态分别记录。两者与启动 job 之间的因果关系未验证。[系统状态，第 1 行](a/system-running.txt#L1) · [首次 job，第 2 行](a/system-jobs.txt#L2) · [末次 job，第 2 行](a-final/system-jobs-final.txt#L2) · [服务属性，第 1–29 行](a-focused/units-show-nopager.txt#L1) · [主进程状态，第 2 行](a-focused/abm-pid-state.txt#L2) · [uptime 和退出码，第 64 行](a-final/commands.jsonl#L64)
- **D 状态是独立观察。** 两次全量进程快照有相同的 28 个 D 状态 PID。27 个为内核线程，用户态 PID 205 `kfactoryd` 在 `kfactory_drv_read`。PID 432 和 656 都未处于 D 状态。各 D 状态 PID 的栈和 wchan 已保存。D 状态是否造成此次停滞未验证。[首轮全量进程，第 104、145、222 行](a/ps-all.txt.gz) · [宽列复查，第 102、142、218 行](a-final/ps-all.txt.gz) · [PID 205 栈，第 1 行](a-final/d-205-stack.txt#L1)
- **CPU 和日志。** 宽列的 CPU 前 10 名在 uptime 1028.25 和 1038.54 s 采集，相隔 10.29 s。`ps` 的 %CPU 是进程生存期指标，榜单含采集进程。两次均看到 `crossgen2`，向导的 %CPU 为 37.7 和 37.6。journal 返回无日志文件。`dlogutil -d` 只返回工具头和缓冲区信息，应用报错未验证。[CPU 第一次，第 2–11 行](a-final/cpu-top10-a.txt#L2) · [CPU 第二次，第 2–11 行](a-final/cpu-top10-b.txt#L2) · [uptime，第 62–63 行](a-final/commands.jsonl#L62) · [journal，第 1–2 行](a/journal-tail.txt.gz) · [dlog，第 1–9 行](a/dlog-tail.txt.gz)

## 2. 内核、模块和声卡

- .13 保留的 6,305 行 `dmesg` 覆盖 uptime 334.399–853.855 s。v6 三类关键字依次命中 **0、0、0**，其中 Oops 为 0。更早是否出现异常未验证。另有 **10 行** Utopia 音频消息，均报告 `unsupported command type(26)`，它们与向导停滞的关系未验证。[三类计数和边界，第 2–25 行](a/kernel-counts.txt#L2) · [Utopia，第 2–11 行，含原文行号](a/dmesg-utopia.txt#L2) · [完整 dmesg](a/dmesg.txt.gz) · [最后 200 行](a/dmesg-tail200.txt)
- `utpa2k` 已加载，`lsmod` 大小为 **7,692,288 B**。ALSA 列出 **4 张卡**，分别是 mdp_scard_audio、AMP、sif_scard_audio 和 mdp_scard3_audio。实际声音输出未验证。[模块，第 58 行](a/lsmod.txt#L58) · [声卡，第 1–8 行](a/asound-cards.txt#L1)

## 3. 与 .25 的单次只读对照

采集 .25 前，工作站未发现进行中的测量进程，板端也只观测到本工作站一个已建立的 SDB 连接。.25 保持原有 UID 5001。两块板的对照命令串行执行。[工作站检查，第 1 行](d-reference/host-processes.txt#L1) · [板端 UID 第 3 行，SDB 连接第 148 行](d-reference/peer-before.txt.gz)

| 观察 | .13（用户标为 A） | .25（用户标为 D） |
|---|---|---|
| 运行身份 | BUILD_ID 尾号 `202612310523`，Clang/LLD 22.1.8，内核构建时间 `15:59:41 UTC`。[身份，第 3、7 行](a/identity.txt#L3) | BUILD_ID 尾号 `202612310518`，Clang/LLD 22.1.8，内核构建时间 `15:50:49 UTC`。[身份，第 3、7 行](d-reference/identity.txt#L3) |
| systemd 和排队 job | `starting`，job 28 是 `app-boot-manager.service`。[状态，第 1 行](a/system-running.txt#L1) · [job，第 2 行](a/system-jobs.txt#L2) | 也为 `starting`，唯一的 job 14217 是 `was-background-update.service`。[状态，第 1 行](d-reference/system-running.txt#L1) · [job，第 2 行](d-reference/system-jobs.txt#L2) |
| 失败 unit | 6 个，其中 `com.samsung.tv.wizard.service` 是该板相对对照的区别。[失败列表，第 2–7 行](a/system-failed.txt#L2) | 同为 6 个。其余 5 个相同，该板多出 `bootmode-graphical.service`。[失败列表，第 2–7 行](d-reference/system-failed.txt#L2) |
| 前台 | WizardApp，PID 432。`native-home` 也有进程，PID 1679。[窗口，第 19 行](a/topvwins.txt#L19) · [进程，第 5 行](a/wizard-home.txt#L5) | 焦点返回 PID 1618。窗口表和该 PID 的 cmdline 读取均因权限失败，前台应用未验证。进程过滤只看到 launchpad 脚本，UID 5001 的可见性有限。[窗口表，第 1 行](d-reference/topvwins.txt#L1) · [焦点，第 2 行](d-reference/focus.txt#L2) · [cmdline，第 1 行](d-reference/focus-cmdline.txt#L1) · [进程过滤，第 1 行](d-reference/wizard-home.txt#L1) |
| 内核检查 | 三类均为 0，Utopia 10 行，`utpa2k` 为 7,692,288 B，4 张声卡。[计数，第 2–25 行](a/kernel-counts.txt#L2) · [模块，第 58 行](a/lsmod.txt#L58) · [声卡，第 1–8 行](a/asound-cards.txt#L1) | 三类均为 0，Utopia 0 行，`utpa2k` 为 7,700,480 B，声卡名单相同。日志起点是 uptime 784.484 s，观察期较短。[计数，第 2–25 行](d-reference/kernel-counts.txt#L2) · [模块，第 59 行](d-reference/lsmod.txt#L59) · [声卡，第 1–8 行](d-reference/asound-cards.txt#L1) |

**镜像绑定待核对。** 用户给出 .13 为 A `b622/19799622`、`RELEASE_20261231.3`。板上的 `/etc/tizen-release` 与 `/etc/os-release` 都给出尾号 `202612310523`，而 .13 本次 `dlogutil` 的 `Build:` 字段写的是 **`RELEASE_20261231.5`**。两块板的运行内核 banner 和 BUILD_ID 不同。该字段与实际 QB 的绑定未验证，需用 x82 或对应发布物的 BUILD_ID / UTS_VERSION 核对。以上结论绑定到原始 boot ID 和实测 BUILD_ID。[用户与 PM 提供的镜像信息，第 3–5 行](../../../../../../comms/claude_to_codex/0021a_b13_stuck_initial.md#L3) · [本机 release 文件，第 1–10 行](a-final/release-files.txt#L1) · [dlog 标签，第 2–3 行](a/dlog-tail.txt.gz)

## 采集记录

.13 在采集前、执行任务指定的 `sdb root on` 后以及采集结束时均为同一 boot ID，且只有 `192.168.107.10` 一个 established SDB peer。起始 UID 已为 0，命令返回 0，复核 UID 仍为 0。全程未重启、注入按键、启动或结束应用、改设置、调用 Factory 或操作向导。.25 未执行 `root on`。[初始连接及权限，第 2–6 行](a/commands.jsonl#L2) · [结束时的连接，第 1–3 行及 SDB 行](a-final/peer-final-detail.txt.gz)

每条板端命令的派发时间、uptime、boot ID、退出码和输出路径在 `commands.jsonl`。连接建立前的 uptime 不适用。`dmesg` 与全量进程原文以 gzip 保存，本文引用的是解压后的行号。窗口查询按白名单执行，每板只调用一次 `enlightenment_info -topvwins`。[.13 主采集](a/commands.jsonl) · [同启动的服务追查](a-detail/commands.jsonl) · [服务属性](a-focused/commands.jsonl) · [宽列复查和镜像标记](a-final/commands.jsonl) · [.25 对照](d-reference/commands.jsonl)
