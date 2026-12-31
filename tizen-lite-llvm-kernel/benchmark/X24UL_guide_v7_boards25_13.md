# X24UL 板测指南 v7：两块板并行（192.168.108.25 / .13），LLVM 线（2026-12-30；12-30 22:07 第二块板由 .26 改为 .13）

由 LLVM PM 编写，给 LLVM 线的 Codex（工作站 192.168.107.10，仓库 `lhmax2010/analysis`）使用。

**文档关系：** 本指南 = v5 正文 + v6 增补 + 本 v7。三者冲突时，以 v7 为准，其次 v6，再次 v5。
- v5 正文：`lhmax2010/VD_GCC_Os_Checking` 仓库，commit `1eebb03`，文件 `docs/bench/X24UL_benchmark_guide.md`。只读 clone，不往那个仓库推任何东西。
- v6 增补：本仓库 `tizen-lite-llvm-kernel/benchmark/X24UL_guide_v6_HQ_coverage_addendum.md`。

v5 里写的工作站 .11、`analysis_ro` 等路径和地址，按本指南第 2 节替换；.13 仍是测试板之一（.13 原来由 GCC -Os 线使用，这一轮由 LLVM 线使用）。标"未验证"的内容不能当结论用。

---

## 1. 板子、镜像和测试顺序

**规则：所有对比只在同一块板子上做**，沿用 v5 第 12 节第 6 条。两块板同时测，但每块板各自按下面的顺序测完一串镜像。

| 板子 | 用途 | 顺序 |
|---|---|---|
| .13 | 内核效果：最优 LLVM 内核对 GCC 内核 | ① D → ② MODS → ③ D2（重编完成、LLVM PM 给出地址后）→ ④ 漂移检查：重新刷回 D |
| .25 | 单变量对比：MLGO 模型、链接器、ld.lld -O2 | ① A → ②a 1229.5（只做冒烟检查，见第 6 节）→ ② B → ③ C → ④ E → ⑤ 漂移检查：重新刷回 A |

**现在先测的两个：.13 测 D，.25 测 A。**（12-30 22:35 x82 核实：用户实际把 D 刷在 .13、A 刷在 .25，两串顺序随之对调，见第 10 节。）
- D 是目前已经编出来的最优方案（ld.lld -O2 + DCE + KEEP + Custom MLGO），用来回答最关键的问题：修好 utpa2k 之后，最优 LLVM 内核能不能正常开机、效果如何。
- A 是 .25 这串对比的基准镜像，同时也是第二种 LLVM 内核配置（普通 lld、不开 DCE）的开机验证。

**镜像信息：**

| 镜像 | 镜像 URL（artifacts） | manifest | 内核配置 | 内核 banner 应为 |
|---|---|---|---|---|
| D | `…236.56:81/PRV/builds/b765/19799765/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.5/` | X24UL_O2_LLVMK_CustomMLGO_LLDO2_DCE_obs1225_QB.txt | lld + -O2，DCE 开，custom | `clang version 22.1.8` + LLD 22.1.8 |
| A | `…236.53:81/PRV/builds/b622/19799622/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.3/` | X24UL_O2_LLVMK_CustomMLGO_obs1225_QB.txt | lld，DCE 关，custom | 同 D |
| B | `…236.43:81/PRV/builds/b684/19799684/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.2/` | X24UL_O2_LLVMK_OfficialMLGO_obs1225_QB.txt | lld，DCE 关，official | 同 D |
| C | `…246.232:81/PRV/builds/b707/19799707/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.6/` | X24UL_O2_LLVMK_CustomMLGO_BFD_obs1225_QB.txt | GNU ld，DCE 关，custom | `clang version 22.1.8` + GNU ld 2.43 |
| E | `…236.45:81/PRV/builds/b729/19799729/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.4/` | X24UL_O2_LLVMK_CustomMLGO_LLDO2_obs1225_QB.txt | lld + -O2，DCE 关，custom | 同 D |
| 1229.5 | `…236.24:81/PRV/builds/b839/19799839/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261231.1/` | X24UL_O2_LLVMK_CustomMLGO_LLDO2_DCE_p12295_neon12294_QB.txt | 同 D；base neon 1229.4，product 1229.5 | 同 D |
| MODS | `…246.249:81/PRV/builds/b253/19784253/artifacts/TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261230.5/` | X24UL_O2_MODS_bbs1223_QB.txt | 总部内核：clang 20 + GNU ld（v7.18 按板上 /proc/version 更正） | `clang version 20.0.0git (… 6a84af704f57…), GNU ld (GNU Binutils) 2.43` |
| D2 | 待重编（wizard 编译时被杀，exit 137） | X24UL_O2_LLVMK_VDKERNELDEV_LLDO2_DCE_obs1225_QB.txt | 同 D，模型 VD_KERNEL_DEV | 同 D |

- URL 前缀都是 `http://repos.vd.sec.samsung.net/priv/168.219.`。
- 除 MODS 和 1229.5 外，其余镜像都用 OBS base `tizen-10.0-base-dev-llvm-standard_20261225.1`，product 都是 X24UL RELEASE_20261223.7。MODS 用 bbs base 1223.5。
- 所有 LLVM 内核镜像都带 mdp_core_mtk 的修复 shelve 14613380。LLVM PM 已静态核实：perf 版 utpa2k.ko 里的 AUDIOOpen、CECOpen、SYSOpen 都是真实函数，大小分别是 3096、380、412 字节。
- A 和 E 的内核 .config 完全一样，区别只在顶层 Makefile 的 ld.lld -O2，所以只能靠 BUILD_ID 和 UTS_VERSION 区分。每个镜像的 UTS_VERSION 由 LLVM PM 用 x82 提供，见第 3 节第 2 条。
- .13 上以前测过的 O2 参考数据（v5 第 11 节）用的是旧 kit，而且没有 netflix 豁免，这一轮的镜像**不和它比**。
- **刷机由用户完成，Codex 不刷机。** 每刷好一个镜像，用户都会告诉你哪块板刷了哪个镜像。

---

## 2. 环境与 kit

| 项目 | 值 |
|---|---|
| 工作站 | 192.168.107.10（LLVM 线），即 kit 的默认值；仍然显式写 `--workstation 192.168.107.10` |
| 板子 | `192.168.108.25:26101`、`192.168.108.13:26101` |
| kit | `VD_GCC_Os_Checking@1eebb03` 的 `bench_kit/x24ul_13/kit`，用 kit v2.1 的文件。memhold（v2.2）这一轮不用 |
| 运行目录 | 你本地的 analysis checkout（collect_u7 需要的 `.0015/bin` 在这里） |
| 跑分程序 | `.0015/bin` 下的 4 个程序，SHA-256 必须和 kit/build.txt 一致 |

**开测前检查。** 任何一项不一致都先停下来报告：
1. kit v2.1 的每个文件和 `docs/bench/x24ul_13/KIT_CHANGELOG.md` 里 "Kit v2.1 file SHA-256" 表的 SHA-256 一致。
2. kit 的主机测试全部通过。
3. 4 个跑分程序的 SHA-256 正确。
4. collect_u7.py 的 SHA-256 前缀是 227991854f3b。

**两块板同时跑之前，先做并行检查：**
- 读 kit 代码，确认两次运行之间没有共用的状态。包括：输出目录之外的固定路径、/tmp 下的固定文件名、锁文件、固定的本地端口，以及不带 `-s <serial>` 的 sdb 调用。
- 结果写进报告。
- 只要有共用的状态，两块板就**错开跑**，两边的采集不能同时进行，并把检查结果报给 LLVM PM。

命令（每块板各开一个终端，从 analysis checkout 目录运行）：

```sh
kit=<VD_GCC_Os_Checking 只读 clone>/bench_kit/x24ul_13/kit
serial=192.168.108.25:26101        # 另一块板用 192.168.108.13:26101
PYTHONPATH="$kit" python3.10 -B -u "$kit/round/collect_u11.py" --serial "$serial" --expected-build "$build_id" \
  --workstation 192.168.107.10 --tolerate-output-jumps DPM-ALLOW,DPM-DENY --max-attempts 8 --p2-exempt netflix-app
```

- `--p2-exempt netflix-app` 这一轮的所有镜像都要加。
- 结果在 `.r3/u11/<serial>/<BUILD_ID>/attempt-NN/`。

---

## 3. Step 0（每个镜像刷好后做一次；只读，在任何重启之前）

1. **v5 第 4 节全部照做**，serial 换成对应板子。包括：
   - 窗口管理器的两个设置必须是 `Buffer flush: on` 和 `Deiconify Approve: auto on`；
   - 窗口查询命令只能用白名单里的命令；
   - 确认板子没被别人占用。
2. **板子和镜像身份：**
   - `/etc/tizen-release` 的 BUILD_ID 必须以 `T-X24ULJAKUC` 开头。不是的话，说明这块板不是 X24UL，先停下来。
   - `/proc/version` 的 banner 要和第 1 节的表一致。
   - 两块板上第一次刷机时，各记录一次 MemTotal、`/proc/iomem` 的 System RAM 区间和 CPU 信息（`/proc/cpuinfo` 的 Hardware 和 Revision）。
   - UTS_VERSION 和 LLVM PM 用 x82 给的值比对。还没拿到 x82 的值时，先记录下来，由 LLVM PM 事后比对。
3. **开机健康检查（新增，所有镜像都做，MODS 也做，作为对照）。** 只读：
   1. 用 `dmesg` 按 v6 第 4 节第 1 条的三类关键词分别计数，原文存档。另外，`dmesg` 里含 `utopia`、`utpa2k`、`UtopiaOpen` 的行全部存档。
   2. `lsmod` 全量存档：
      - **必须有 utpa2k**；
      - 和 .13 上 MODS 的 step 0 模块名单逐个对比，只在一边出现的模块全部列出来。.13 上 MODS 测完之前，先记录下来，之后再对比。
   3. `cat /proc/asound/cards`：必须能列出声卡。这只能说明声卡驱动在。"实际有没有声音"需要有人在现场听，不在这里判定，报告里写"未验证"。
   4. 首页：
      - native-home 进程存在（用 `ps -eo pid,etimes,args`）；
      - `aul_window get_focused_pid` 得到 pid，再读这个 pid 的 `/proc/<pid>/cmdline`，记录下来。
   5. `systemctl --failed`：和 v5 第 9 节第 6 条的已知名单对比，多出来的逐个列出来。
   6. PipelineTV：没有 abort，重启次数为 0。
   - **判定：**
     - 第 1 项第一类（Oops、BUG、panic、Unable to handle、Call trace）或第二类（Unknown symbol、版本不符等）出现在 LLVM 内核镜像上：停下来，不测量，把 `dmesg` 全文存档后报告。
     - 没有 utpa2k、没有声卡、找不到首页进程：同样处理。
     - 第三类和多出来的失败 unit：先记录；同一个现象 MODS 上没有，就停下来报告。
4. **每块板第一次刷机后的基线（v5 第 12 节）。** .13 在 v5 里已经有一份基线：event1 "wt61p807 rc device"、DPM 规则、已知失败的 unit。这次重新记录，和 v5 的那份对照；.25 是第一次做：
   - HDMI1 注入用哪个输入设备：遥控器，支持 keycode 363；记录 event 编号；
   - 是否有 DPM 的 OUTPUT 规则；
   - 本来就失败的 unit 名单。

   这块板之后的镜像都和这个基线对照。

---

## 4. Settle 和正式测量

1. **Settle：** 按 v5 第 5 节。同一块板上要对比的镜像，CSSP 版本必须相同。
2. **正式测量：** 按 v5 第 6 到 8 节。每个镜像 3 次有效启动；计数的启动最多 5 次，物理启动最多 8 次；判定和停止条件不变。
3. **这一轮不做：**
   - H 段（应用启动）；
   - 压力启动；
   - F（4K 播放）。**v7.9 更正：** F 不放进自动测量，改成有人值守时另外做，见第 18 节。

   原因：memhold 的 dry run（r186）停在了强制中止那一步，返回码是 2，预期是 10；H 段也还没有 dry run 通过。不做的项目在报告的"限制"里写明，所有镜像都一样不做，不能只给部分镜像做。
4. **漂移检查：** 每块板最后重新刷回它的第一个镜像（.13 刷 D，.25 刷 A），做 1 次 settle 和 1 次正式测量，规则同 v5 第 14.4 节。

---

## 5. 停止条件（在 v5 第 8 节的基础上增加）

遇到下面任一情况就停下来，不再继续测这个镜像，报告 LLVM PM：
1. 第 3 节第 3 条的判定不通过。
2. 测量过程中出现 Oops 或 panic，或者板子自己重启，在 LLVM 内核镜像上出现且 MODS 上没有。
3. BUILD_ID 或 banner 和用户说的镜像对不上。
4. 两块板之间相互影响，比如一块板的采集导致另一块板的 sdb 断开。这时改成错开跑，并报告。

---

## 6. 1229.5 冒烟检查（.25 上，A 测完后、B 之前）

1229.5 只给总部用，因为 base 和 product 都和其他镜像不同，**不参与对比，不做 settle 和测量**：
1. 做第 3 节的 step 0 和健康检查。
2. 热重启 1 次，等开机 600 s，再做一遍健康检查。
3. 两次都通过，结论是"可以交给总部"；不通过就按第 5 节停下来。
4. 报告只需要健康检查的结果和身份信息。

---

## 7. 对比关系（只比同一块板上的镜像）

| 板子 | 对比 | 能看出什么 | 两边不同的地方 |
|---|---|---|---|
| .13 | D 对 MODS | 最优 LLVM 内核对总部的 GCC 内核线（主要结论） | 内核编译器、链接器、DCE、MLGO；base（OBS 1225.1 对 bbs 1223.5） |
| .13 | D2 对 D | VD_KERNEL_DEV 模型对 custom | 只差 MLGO 模型 |
| .25 | A 对 B | Custom 对 Official MLGO | 只差 MLGO 模型 |
| .25 | A 对 C | ld.lld 对 GNU ld | 只差链接器 |
| .25 | E 对 A | ld.lld -O2 的效果 | 只差链接器优化级别 |

- 范围重叠写"无法区分"。
- 不同板子之间的数字不做比较。

---

## 8. 报告

1. **每个镜像的报告：**
   - v5 第 10 节的全部内容；
   - v6 第 2 到 5 节要求的内容：内核运行时内存细项、模块大小和名单、兼容性检查结果、ROUND2 格式；
   - 本指南第 3 节第 3 条的健康检查结果。
2. **每块板测完后：** 交一份同板对比报告，按第 7 节的对比关系写。
3. **路径：**
   - 文件放在 `tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/<板子>/<镜像>/`；
   - 回复写在 `comms/codex_to_claude/0021_reply.md`；
   - 超过 5 MB 的文件不推，C600-smaps.gz 也不推，只在报告里列出来。
4. **什么时候推送：** 推送后在对话里只回一行 commit hash，不贴内容。在下面这些时间点推送：
   - 每块板 step 0 和健康检查做完后：这一步最重要，能确认 utpa2k 修复在板上生效；
   - 每个镜像测完后；
   - 遇到停止条件时。

---

## 10. 每个镜像应有的内核身份（x82，12-30 22:35，从各 QB 的 tztv-kernel-devel 读出）

step 0 时，`/proc/version` 必须和下表完全一致（编译时间、编译机、编译器和链接器），不一致就停下来：

| 镜像 | UTS_VERSION | 编译机 | 编译器、链接器 | 顶层 Makefile 的 `LDFLAGS_vmlinux/MODULE += -O2` |
|---|---|---|---|---|
| A | #1 SMP PREEMPT Wed Dec 30 15:50:49 UTC 2026 | A1503LMG | clang 22.1.8, LLD 22.1.8 | 无 |
| B | #1 SMP PREEMPT Wed Dec 30 15:52:04 UTC 2026 | A1408LMG | clang 22.1.8, LLD 22.1.8 | 无 |
| C | #1 SMP PREEMPT Wed Dec 30 15:59:18 UTC 2026 | A1112DJG | clang 22.1.8, GNU ld 2.43 | 无 |
| E | #1 SMP PREEMPT Wed Dec 30 15:57:42 UTC 2026 | A1410LMG | clang 22.1.8, LLD 22.1.8 | 有 |
| D | #1 SMP PREEMPT Wed Dec 30 15:59:41 UTC 2026 | A1506LMG | clang 22.1.8, LLD 22.1.8 | 有 |
| 1229.5 | #1 SMP PREEMPT Wed Dec 30 16:06:32 UTC 2026 | A1304DKG | clang 22.1.8, LLD 22.1.8 | 有 |
| MODS | #1 SMP PREEMPT Tue Dec 29 11:20:08 UTC 2026 | A1214DKG | clang version 20.0.0git (6a84af704f57), GNU ld 2.43（v7.18 更正：kernel-devel 头文件里写的是 gcc 14.2.0，以板上 /proc/version 为准） | 无 |
| D2 | #1 SMP PREEMPT Thu Dec 31 05:30:57 UTC 2026 | A1406DKG | clang version 22.1.8, LLD 22.1.8；Makefile 有 ld.lld -O2 | 无 |

0021a 核实：.13 的内核是 15:59:41 / A1506LMG，即 **D**；.25 的是 15:50:49 / A1503LMG，即 **A**。

## 11. ~~v7.2 临时计划：先测 MODS 对 A，两块板交叉~~（v7.3 已取消，原文保留备查）

D 在 .13 上卡在设置向导（0021b），原因由 LLVM PM 继续查，**在查清以前，第 1 节的两串顺序暂停**，先测"O2 GCC 内核"对"O2 + LLVM 内核 + MLGO"：
- GCC 侧用 **MODS**：O2 + 同样的 32 个 shelve + GCC 14.2 内核。和 A 相比只差内核，能单独看出内核的效果。O2 b665 的内核是总部的 clang 20，而且没有 shelve，不适合做这组对比。
- LLVM 侧用 **A**：Custom MLGO + ld.lld，不开 DCE，已经在 .25 上走完了设置向导。

**交叉排法：** 两块板同时测，测两轮。每块板上都有一对 A 和 MODS，板子之间的差异不影响结论：

| 轮次 | .25 | .13 |
|---|---|---|
| 第 1 轮 | A（已经刷好，向导已走完） | MODS（用户刷机、走完向导） |
| 第 2 轮 | MODS | A |

- 每个镜像刷好后，都按第 3 节做 step 0 和健康检查，再按第 4 节做 settle 和 3 次有效启动。
- 设置向导由用户用遥控器走完，选项每次都一样。step 0 时记录 `pnp_done` 的时间，向导没走完不能开始 settle。
- 每块板测完一对，交一份同板对比报告（MODS 对 A），格式按第 8 节。两块板都测完后，再交一份汇总：分别列出两块板上的差值，看两块板的方向是否一致。不同板子的绝对值不放在一起比。
- 不做漂移检查，交叉排法本身已经起到了核对作用。D 的问题查清后，第 1 节的顺序再继续。

## 12. v7.3（12-30 23:41）：恢复第 1 节的顺序；USB 外设规则

1. **D 卡在设置向导的原因已经查明：** 是 .13 上插着的 USB hub 造成的，用户拔掉以后向导就能正常走完。和内核、DCE 都没有关系。
   - 0021d 的 kallsyms 对比也一致：D 内核本体的函数名是 A 的子集，少掉的 969 个都是没有被引用的代码。
2. **第 11 节的交叉方案取消，回到第 1 节的顺序：**
   - .13：D → MODS → D2 → 再测一次 D（漂移检查）；
   - .25：A → 1229.5（只做冒烟检查）→ B → C → E → 再测一次 A（漂移检查）。
   - **现在先测的两个：.13 测 D，.25 测 A。**
3. **USB 外设规则（新增）：**
   - 每块板在 step 0 时记录接了哪些 USB 设备：读 `/sys/bus/usb/devices/*/` 下的 `idVendor`、`idProduct`、`product`、`manufacturer`，只读，然后存档；
   - 同一块板上，所有镜像测试期间接的 USB 设备必须完全一样。和这块板第一个镜像的记录不一致，就先停下来报告。
   - 不允许接 USB hub。
   - 0021d 发现 .25 加载了 `hid-logitech-hidpp`，说明 .25 上接着 Logitech 设备。这台设备要不要保留，由用户决定。决定以后不能再变，并写进报告的"限制"。
4. **开测前设置向导必须已经走完：** `/home/owner/share/pnp_done` 存在，`app-boot-manager.service` 已经退出。没走完不开始 settle。
5. **静态对比由 LLVM PM 在 Native Server 上做（x85），Codex 不做。** 内容包括：每个包的 rpm 大小、内核 uImage 和 zImage 的大小、每个 perf 版 .ko 的文件大小和加载后的大小，以及 D 对 MODS、A 对 MODS、B 对 A、C 对 A、E 对 A、D 对 E 的缩减率。报告里引用 x85 的结果。

## 13. v7.4（12-31 00:00，用户决定）：已知的两条内核日志只记录，不停

用户决定：只要不影响运行，就先测完一轮。两条日志都要和 O2（总部内核）的日志做对照，那组 benchmark 今天也会测，到时一起看；内部分析照常进行。

1. **以下两条从停止条件里拿掉，改为只记录**（第 3 节第 3 条、第 5 节、v6 第 4 节不再对它们生效）：
   - `hid_samsung: Unknown symbol hid_is_usb (err -2)`：A 和 D 开机后 4–5 s 都出现过；
   - `sdbd-user[...] received SIGKILL in 'D' state`，以及紧跟在它后面、调用栈经过 `ptmx_open` 的 `Call trace`：A 开机后 28 s、34 s 出现过。
2. **每次启动都要记录：** 这两条各出现几次、出现时的 uptime，以及原文。按镜像汇总，写进报告的"兼容性"一节。sdbd 那条还要写清楚：出现时 kit 是不是正在重连 sdb，以及前后的 sdb 命令记录。
3. **启动是否有效，照原规则判定：** 这两条出现与否不影响判定；但如果因为它们导致 sdb 断开、kit 判定失败，就按原规则处理。
4. **其他内核报错仍然按原规则停**，包括：别的 Oops、BUG 或 Call trace；别的 Unknown symbol；板子自己重启；utpa2k 没加载；没有声卡；首页进程不在。
5. 对照方法：O2（总部内核）和 MODS 测试时也按第 2 条记录这两条。报告里列出每个镜像的出现次数。只在 LLVM 内核上出现的，交给 LLVM PM 分析。

## 14. v7.5（12-31 00:16）："D 状态被 SIGKILL" 统一只记录；修 kit 里超长的 sdb 请求

1. **"received SIGKILL in 'D' state" 这一类日志统一只记录。** 这是 VD 内核自带的诊断信息：一个进程处在 D 状态（不可中断等待）时收到 SIGKILL，内核就打印一行 `Pid:…, comm: <进程>[…] exec_start[…] received SIGKILL in 'D' state`，紧接着打出这个进程的调用栈。它本身不是 Oops，也不是 BUG。
   - 0021f 看到过两种：sdbd-user 卡在 `ptmx_open` 上等锁；DN_fication-app 在 70.6 s 卡在 `z_erofs_readahead` 上等 I/O 完成，而它在 0.2 ms 前刚刚 exec。
   - **规则：** 凡是紧跟在这一行后面的 `Call trace`，不管是哪个进程、栈里是什么，都只记录：进程名、uptime、exec_start、栈的前 8 帧。v7.4 第 13 条里专门为 sdbd 定的那条规则，并入本条。
   - **照旧要停的情况：** 前面没有这一行的 `Call trace`；以及 Oops、BUG、panic、`Unable to handle`、hung task、soft lockup、RCU stall。另外，同一个进程反复出现这条日志、并且导致服务失败或 P1 不通过，也要停。
   - 报告里按进程统计次数，和 O2（总部内核）、MODS 对照。
2. **kit 的 sdb 请求超长（D 第 1 次正式启动时触发）：** kit v2 的 `netflix_presence` 发出的 shell 命令有 2,467 B，超过了工作站 sdb 4.2.36 的长度上限，sdb 返回 `error: service name too long`。这是 kit 的问题，和镜像无关。
   - **修法：** 只改传输方式，不改板上执行的内容。kit 1eebb03 在 analysis 里复制一份，放在 `tizen-lite-llvm-kernel/benchmark/kit_x24ul_llvm/`，版本记为 v2.1.1-llvm。
     - 超过 900 B 的 shell 命令，改成 gzip + base64 后发送，在板上解码后执行（Codex 离线验证过：986 B 的请求，解码后和原文逐字节一致）；
     - 如果编码后仍然超过 900 B，就先用 `sdb push` 把脚本推到 kit 自己在板上的临时目录，再执行，执行完删除。
   - **验证：**
     - 加单元测试：解码后和原文逐字节一致；不超过 900 B 的命令不做任何改动。
     - 在板上把 `netflix_presence` 用新旧两种方式各跑一次，输出要一致（旧方式会报错的，只比新方式和本地解码后的内容）。
     - 写清楚改了哪些文件、新的 SHA-256 和完整 diff。
   - **生效范围：** 这一轮两块板的所有镜像都用 v2.1.1-llvm，因为还没有任何有效启动，现在换不影响可比性。-Os 线的 kit 有同样的问题，由 LLVM PM 通知用户。
3. **计数：** D 的 attempt-01 是 kit 故障导致的，不计数（属于外部原因）。正式测量从 attempt-02 开始；已经做完的 settle 仍然有效。A 的 settle 已经稳定（第 3、4 次都没有版本变化），可以直接开始正式测量。

## 15. v7.6（12-31 00:51）：.25 的板子配置；default-actions-catalog 更新失败的判定；media-server 负载

1. **.25 的板子配置。** kit 是按 serial 尾号判断板子型号的，尾号 25 会被当成 KantSU2e，去做 MemTotal 必须等于 807,608 kB 的校验。现在改由工作站包装器（b1cb7ee）给 .25 指定 X24UL 配置，和 .13 一样，只检查 MemTotal 能不能读到。kit v2.1.1-llvm（79ed6d1）本身不改。
   - .25 之后的所有镜像都用这个包装器，每份报告都要写明。
   - A 的 attempt-01 是配置用错导致的，不计数。
   - 最终版 guide 会加一条通用规则：每块板都要明确指定板子配置，不能靠 IP 尾号推断。
2. **`com.samsung.tv.default-actions-catalog` 的判定。** 两块板的 attempt-02 都出现了同样的情况：
   - 安装器在 34–39 s 记了一条 `Update START`，写的版本是 1.12.6，也就是装着的旧版本；
   - 网络隔离在 37–44 s 生效；
   - 47–56 s 记了 `FAIL`，写的版本是 2.0.0，也就是想更新到的版本，之后没有 SUCCESS。
   - A 段读包清单的时候更新正在进行，所以读到的是 2.0.0；G 段读到的是 1.12.6。
   - v5 第 5 节记录过：O2 参考那组测试里，这个包也更新失败过。

   **判定：** 下面三条都满足，就不算应用版本变化，这次启动照常判定：
   - 安装器只有 START 和 FAIL，没有 SUCCESS；
   - FAIL 发生在 C 段开始之前（233 s 之前）；
   - G 段的版本等于 START 那一行里的版本（1.12.6）。

   每次启动都要记录 START 和 FAIL 的 uptime，按镜像统计次数。其他包出现版本变化，照原规则处理。
3. **按第 2 条重新判定之前那两次启动：**
   - **D attempt-02：有效**，计为第 1 次。P1、P2 都通过，E 跑完了，default-actions-catalog 符合第 2 条。
   - **A attempt-02：无效，计数**。原因在 P2：541–602 s 这个窗口里 media-server 占了单核 55.7%，netflix 的 GIBBON_MAIN 占了 13.1%。netflix 只有在它是唯一超过 10% 的进程时才豁免，这次不满足。
4. **media-server 负载的处理。** A 可以继续测下一次。
   - 以后每次 P2 因为 media-server 失败，都要在 G 段读一次它的线程：`/proc/<media-server pid>/task/*/stat` 和 `comm`，读 CPU 时间和线程名，只读。同时记录这次启动有没有 TV Plus 或 HDMI 相关的状态变化。
   - 同一个镜像累计 3 次 P2 因为 media-server 失败，就停下来报告。

## 16. v7.7（12-31 01:19）：P2 开窗时间放宽；.25 上的 media-server 负载来自 U 盘扫描（推断）

1. **P2 开窗时间放宽。** 冻结的 kit 要求 B 段 P2 的第一次采样落在 540.00–541.50 s 之间。实际情况：
   - D attempt-03 的第一次采样在 541.51 s，晚了 0.01 s；
   - A attempt-03 晚了 0.25 s。

   kit 只因为这一点就判 P2 失败，E 段跑分也没跑。新传输方式会多花一点时间，这可能是采样变晚的原因之一，未验证。

   **修法：** kit v2.1.2-llvm 只加一个选项 `--p2-start-slack <s>`，默认 0，也就是原来的行为。这一轮两块板都用 `--p2-start-slack 3.5`，允许的开窗区间变成 540.00–545.00 s。
   - 窗口长度和 10% 阈值都不变；
   - 第一次采样的实际时刻照常记录在报告里；
   - 要有单元测试：541.51 s 和 544.99 s 通过，545.01 s 不通过；默认值 0 的行为和原来完全一样；
   - 记录新的 SHA-256 和完整 diff。

   **改判：** D attempt-03 只是因为开窗时间失败（B 段 P2 的 CPU 是合格的），算工具原因，不计数。A attempt-03 仍然按 media-server 计数。
2. **.25 上的 media-server。** A attempt-03 的 G 段读了 media-server（PID 1526）各个线程的状态，负载全在 `ms_storage` 这一个线程上：
   - 当时处在 D 状态，minflt 807,049；
   - utime 38,463、stime 65,909 个 tick（HZ 250），合计约 418 s CPU，而当时开机才约 942 s。

   **推断（未验证）：** media-server 一直在扫描 .25 上插着的 Samsung U 盘里的媒体文件。.13 插的是 Kingston U 盘，D 没有出现这个负载。

   **处理：**
   - **.25：** 请用户拔掉 Samsung U 盘。A 还没有有效启动，所以把拔掉之后的状态作为 .25 新的 USB 基线；.25 之后的所有镜像都不插 U 盘。拔掉后先确认 media-server 在 P2 里低于 10%，这样推断才算得到验证。A 的计数从新基线重新开始：之前的 2 次计数、3 次物理启动都作废，计数上限和物理启动上限从头算。
   - **.13：** D 已经有 1 次有效启动，是在插着 Kingston U 盘的情况下测的。所以 .13 的所有镜像测试期间都保持这个 U 盘插着，而且不往盘里写入任何文件。每次启动都检查一次 media-server 的 CPU，超过 10% 就停下来。

## 17. v7.8（12-31 02:41）：D 和 A 测完，接着测下一组；刷机用的 U 盘怎么处理

1. **完成情况：**
   - D 在 .13 上 3/3 有效，有效的是 attempt-02、04、05，提交 7f67439；
   - A 在 .25 上 3/3 有效，用的是新的无 U 盘基线，有效的是 attempt-01、02、03，提交 c8e1e17。
   - .25 拔掉 U 盘以后，6 个 P2 窗口里 media-server 都是 0.000%，第 16 节第 2 条"负载来自 U 盘扫描"的推断得到证实。
   - **D 和 A 的数值不能互相比较，因为不在同一块板上。**
2. **下一组：**
   - .13 测 MODS；
   - .25 先测 1229.5，只做冒烟检查（第 6 节）；然后测 B。
3. **刷机用的 U 盘：**
   - .25：刷完机、走完向导以后，把 U 盘拔掉再开测，保持无 U 盘的基线。
   - .13：刷完机以后，把那个 Kingston U 盘插回原来的口，路径和 VID:PID 要跟基线一致。盘里的内容可能因为刷机变了，所以每次启动都要检查 media-server 的 P2 CPU，超过 10% 就停，按第 16 节处理。step 0 时记录盘里的文件数和总大小，只读：`find <挂载点> -type f | wc -l`，以及 `du -s`。

## 18. v7.9（12-31 02:46）：YouTube 4K 播放测试（有人值守，补充项）

v5 第 14.3 节和 v6 第 5 节第 5 条要求做 YouTube 4K 内存测试，这一项对应总部 ROUND2 报告里的"YouTube 4K 内存"。v7 第 4 节把 F 一并写成了"这一轮不做"，**这样写不对**。v5 本来的意思是：F 不放进 kit 自动跑的正式测量，改成有人在现场时另外做的补充项。从 v7.9 起改为：**每个参与对比的镜像，在 3 次有效启动测完之后、改刷下一个镜像之前，做 YouTube 4K 测试。同一组对比里的镜像，做的次数和条件必须一样。**

**视频（固定）：** COSTA RICA IN 4K 60fps HDR，https://www.youtube.com/watch?v=LXb3EKWsInQ （ID `LXb3EKWsInQ`）。之前 KantSU2e 那条线（0015、0018）用的就是这个视频，0018 里核实过解码是 3840×2160。注意：0015 r2 那次，操作的人报的是 2160p，但日志显示实际解码只有 2560×1440。所以**每次都要从日志核实解码分辨率**，只看画面上的设置不算数；核实不到的，那次测试的内存数据标"未验证为 4K"。

**T0 的状态（12-31 02:55 补充）：** 开机后电视会自动播放 TV Plus，这时候采样不行，因为 TV Plus 本身就在占用解码器、网络和内存。采 T0 之前先切到 HDMI1（没有接信号）：用 kit 正式测量时同样的方法，在 event1 上注入 keycode 363，读回 `SOURCE_TYPE_HDMI1`，等 60 s 再采 T0。用户从 HDMI1 状态下按 Home 键，再打开 YouTube。

**流程（每个镜像做 2 次）：**
1. Codex 用 `reboot` 热重启一次，等 600 s。这次启动不加网络隔离，YouTube 需要联网。随后做健康检查。记录 T0：先 `drop_caches`，再读 vd_memps TOTAL、`/proc/meminfo`、`top -b -n 1` 的前 15 行。
2. 先按上面的方法切到 HDMI1，等 60 s，再采 T0。然后用户用遥控器按 Home 键，打开 YouTube，播放上面那个固定视频，手动把画质设成 2160p，全屏，开始播放后在对话里告诉 Codex "开始"。播放过程中 Codex 只读 dmesg 和 dlog，从中找到解码器的分辨率并记下来（3840×2160 才算 4K）。
3. 从"开始"算起，每 30 s 采一次，一共 300 s：先 `drop_caches`，再读 vd_memps TOTAL、MemAvailable、`top -b -n 1` 的前 15 行，以及 YouTube 进程（Cobalt）的 `/proc/<pid>/smaps_rollup`。这一步只读，不按键、不切换应用。
4. 300 s 到了以后，用户打开"详细统计信息"（Stats for nerds），读出分辨率、丢帧数、总帧数，告诉 Codex，然后退出 YouTube。
5. 第 2 次从第 1 步重新做。

**报告：** 每个镜像写出 2 次测试的内存曲线（vd_memps TOTAL、MemAvailable、Cobalt 的 PSS），以及峰值、平均值、丢帧率；按第 7 节的同板对比关系列出差值。没做的镜像在"限制"里写明。Netflix 4K 是可选项，用户要求时按同样流程做。

**顺序：**
- D（.13）和 A（.25）现在还在板上，**先补做这两个**，然后再改刷 MODS 和 1229.5。
- 后面的镜像（MODS、B、C、E、O2 和 D2）都在测完 3 次有效启动后接着做 YouTube。
- 1229.5 只做冒烟检查，不做 YouTube。

## 19. v7.10（12-31 03:51）：时间紧，调整顺序，晚上无人值守接着跑

用户 3–4 小时后下班，要求今晚把能跑的都跑完。刷机、走设置向导、YouTube 这三件事必须有人在场，其余步骤 Codex 可以自己跑完。

**估算：** 一个镜像大约 2 小时。其中刷机加设置向导约 15 分钟，settle 约 30 分钟，3 次有效启动约 75 分钟，YouTube 约 10 分钟。

1. **YouTube 从现在起每个镜像只做 1 次。** D 和 A 如果已经做了 2 次，两次都保留，但跨镜像对比只用第 1 次。v7.9 第 18 节"每个镜像做 2 次"改为 1 次，原因写进"限制"。
2. **顺序：**
   - **.13：** MODS，现在就刷；用户下班前刷 O2（b665），O2 晚上无人值守跑完 settle 和 3 次有效启动；O2 的 YouTube 第二天早上改刷之前补做。
   - **.25：** 1229.5 只做冒烟检查，约 20 分钟；接着刷 B；用户下班前刷 C，C 晚上跑完；C 的 YouTube 第二天早上补做。
   - **第二天再做：** E、D2（还要重编 QB）、两块板的漂移检查。
3. **无人值守的要求：** 用户刷完最后一个镜像、走完向导、处理好 U 盘（.13 插回 Kingston，.25 拔掉）之后，Codex 自己跑完 step 0、settle 和 3 次有效启动，不需要用户。遇到停止条件就推送并停下，等第二天处理。推送规则不变。
4. **报告修正（0021l）和测量同时做：** 0021l 只在工作站上改报告的生成，不碰板子，可以在两块板测量的时候做。
5. **O2（b665）还能不能下载：** 由 PM 用 x87 确认，同时补上镜像文件大小这一项静态数据。如果 b665 已经下载不了，.13 晚上改测 D2；D2 也没有的话就测漂移检查（D）。

## 20. v7.11（12-31 03:54）：用户下班前要出报告，顺序再改

用户下班前要交报告，内容是三组对比：MLGO（A 对 B）、LLD 对 LD（A 对 C）、LLVM 内核对 O2（D 对 O2）。第 19 节的顺序按下面改：
- **.13：** 现在就刷 **O2（b665）**，MODS 放到明天。D 对 O2 是同一块板上的对比，今晚出运行时结果。
- **.25：** 现在就刷 **B**，1229.5 的冒烟检查放到明天。A 对 B 今晚出运行时结果。B 测完以后，先做 1 次 YouTube，再刷 **C**；C 晚上无人值守跑完，A 对 C 的运行时结果明早出。今晚的报告里，A 对 C 只写静态数据，运行时数据标"测试中"。
- **YouTube：** D 和 A 如果第 1 次已经做完，就到此为止，马上可以改刷；如果还没做完，等第 1 次做完再改刷。O2 的 YouTube 明早做，B 的在改刷 C 之前做。
- **静态数据：** 全部由 PM 出（x85 已经出了，O2 的由 x88 补）。

## 21. v7.12（12-31 03:56）：今天必须测完三组，每个新镜像改为 2 次有效启动

用户要求今天之内测完这三组：A 对 B、A 对 C、D 对 O2。三组都要在同一块板上比：A、B、C 在 .25 上测，D 和 O2 在 .13 上测。限制速度的是板子，多开几个 Codex 也不会更快。.25 要按顺序测完 B 和 C，所以新镜像的测法改成下面这样：

1. **B、C、O2 各测 2 次有效启动**（之前是 3 次）。计数上限 4 次，物理启动上限 6 次。A 和 D 照旧保留 3 次。报告里写"B、C、O2 各 n=2"，并且在"限制"里写明。2 次的范围和 A 的范围有重叠时，写"无法区分"。
2. **settle 不变**：要连续 2 次启动都没有版本变化。设置向导由用户走完。
3. ~~今晚不做 YouTube~~（v7.13 改为每个镜像各做 1 次，由 Codex 自己完成，见第 22 节）。
4. **时间安排（假设没有失败的启动）：**
   - .25：现在刷 B，约 04:10 能开始；settle 到约 04:40；2 次有效启动到约 05:30。然后刷 C，settle 到约 06:15，2 次有效启动到约 07:05。
   - .13：现在刷 O2，到约 05:30 测完 2 次有效启动。之后如果还有时间，补测 O2 的第 3 次，再测 MODS。
5. **分工：**
   - 第 1 个 Codex 只负责操作板子：0021o。
   - 第 2 个 Codex 只负责改报告和出对比表（0021p），完全不碰板子，不用 sdb，只读 GitHub 上已经推送的数据。

## 22. v7.13（12-31 04:03，用户决定）：YouTube 测试全部交给 Codex；先测完当前的，再一起刷

1. **顺序：**
   - 先把 .13（D）和 .25（A）手上的测试做完，各做 1 次 YouTube，包括读出 Stats for nerds 并退出 YouTube。
   - 两块板都做完后，Codex 告诉用户"两块板都可以刷了"。用户同时刷两块板：.13 刷 O2，.25 刷 B。
   - 然后进入下一轮，按 0021o 的顺序和数量测，**每个镜像再加 1 次 YouTube**。
2. **YouTube 由 Codex 自己操作。** 用户最多只负责把视频切出来；Codex 能自己打开的话，用户什么都不用做。
   - **以下操作只允许在 YouTube 测试段里做**（kit 的正式测量和 settle 期间仍然完全禁止）：
     - 通过 event1 注入遥控按键：方向键、确认、返回、Home、Info 等，用来打开 YouTube、找到并播放指定视频、设置 2160p、打开 Stats for nerds、退出 YouTube；
     - 用 app_launcher 启动或结束 `com.samsung.tv.cobalt-yt`，如果能带深链接，直接打开视频 `LXb3EKWsInQ`；
     - 读取屏幕内容，用板子上能找到的只读方式都可以，例如窗口或画面截图、Stats for nerds 相关的日志，用来记下实际分辨率和丢帧数 / 总帧数；
     - 读 dlog 和 dmesg，核实解码器分辨率。
   - **仍然禁止：**
     - 读写 Factory 项；
     - 修改系统设置，YouTube 内部的画质选择和 Stats for nerds 开关除外；
     - 安装或卸载应用；
     - 改网络配置；
     - 刷机。
   - **时机限制：**
     - 只能在每个镜像的有效启动全部测完之后、改刷之前做；
     - 先用 `reboot` 重启，等 600 s；
     - 切到 HDMI1 后等 60 s，采 T0；
     - 播放 300 s，每 30 s 采一次样；
     - 结束后退出 YouTube，回到 HDMI1 或 Home；
     - 采样期间除了采样本身，不做别的操作，打开 Stats for nerds 放在 300 s 之后。
   - 用的操作方法要写进报告：注入了哪些按键、用了什么命令、截图或读数是怎么取的。
3. **不要停下来等用户。** 只有两种情况需要用户：
   - 刷机和设置向导；
   - Codex 实在没办法打开那个视频，这时请用户切一次视频。

   其他情况只有遇到停止条件才停。

## 23. v7.14（12-31 04:13）：加第三块板 192.168.108.26

1. **对比都要在同一块板上做，所以 .26 用来测一组新的、在本板内部比较的对比：.26 先测 A，再测 E，得出 ld.lld -O2 的效果（E 对 A）。** E 本来排在明天，这样今晚就能测完。
   - A、B、C 之间的对比（A 对 B、A 对 C）仍然只在 .25 上做。
   - 两块板各测了一次 A，.25 的 A 和 .26 的 A 只用来看两块板之间差多少，不进任何对比结论。
2. **.26 的做法：**
   - 先确认是 X24UL 板：BUILD_ID 以 `T-X24ULJAKUC` 开头，芯片是 MT5873。不是就停。
   - kit 是按 serial 的尾号判断板型的，.26 可能会被当成 KantSU2e 板。所以要像 .25 一样，用工作站包装器给 .26 绑定 X24UL 配置。具体做法是把 b1cb7ee 的包装器扩展到 .26，只加 serial 映射，不改其他行为；改动要写进记录，并附上 SHA。
   - USB 基线：不插 U 盘、不接 hub。
   - A 和 E 各测 2 次有效启动，各做 1 次 YouTube，由 Codex 自己完成，按第 22 节。
   - 时间都够的话，最后补做 1229.5 的冒烟检查（第 6 节）。
3. **由一个单独的 Codex 负责 .26（0021r），它只能碰 .26。** 0021e 已经做过并行检查，不同的 Codex 进程按 serial 分开目录，不会互相影响。三块板同时跑时，如果出现 sdb 互相干扰，改成错开跑，并报告。

## 24. v7.15（12-31 04:17，用户决定）：三块板同型号，.26 先测 C，再测 A 做跨板校准

用户确认三块板是同一型号，U 盘可以拔掉。但"同一块板上比"这条规则是根据数据定的：板子之间到底差多少，还没有拿同一个镜像实测过。所以改成下面这样：
1. **.26 先测 C**：不插 U 盘，2 次有效启动，加 1 次 YouTube。今晚的 A 对 C，先用 .25 上的 A 和 .26 上的 C 来比，报告里标"跨板，待校准"。
2. **.26 再测 A，做校准**：2 次有效启动，加 1 次 YouTube，用来直接测出 .25 和 .26 之间差多少：
   - 每个指标上，.26 的 A 和 .25 的 A 范围重叠，或者差值小于 A 对 C 差值的 1/3：说明两块板没有明显差别，跨板的 A 对 C 结论成立；
   - 否则：改用 .26 上 A 对 C 的同板结果，跨板数字作废。

   两种情况都在报告里写明。
3. **.25 只测 B**，C 不再放在 .25 上。.25 测完 B 后，接着测 E。
4. **.13 不变**：测 O2，Kingston U 盘继续插着。原因是 D 的 3 次有效启动是插着 U 盘测的，现在拔掉，D 就要重测。
5. **之后所有新刷的板子都不插 U 盘**。最终版 guide 会写成通用规则。

## 25. v7.16（12-31 04:23）：YouTube 测试补上 CPU

PM 复核 D 和 A 的 YouTube 数据时发现：**内存采到了**（vd_memps TOTAL、MemAvailable、Cobalt PSS，10 个点加 T0），**CPU 没有测对**。每个点的 `top -b -n 1` 都是紧跟在 `drop_caches` 后面采的，那个瞬间正是 drop_caches 引起的系统态高峰（例如 D 的 T030 有一个核的 sys 达到 86.8%，load average 是 36），而且报告里也没有汇总 CPU。所以 D 和 A 的 YouTube 播放 CPU 记为"未测"。

**从现在起，YouTube 的每个采样点改成下面的顺序：**
1. **先读 CPU，再 drop_caches**：
   - `/proc/stat`：取 cpu 总行和 cpu0–cpu3；
   - `/proc/loadavg`；
   - `cat /proc/[0-9]*/stat`：所有进程的 utime 和 stime，用来算每个进程的 CPU；
   - Cobalt 进程的 `/proc/<pid>/stat` 和各线程的 `/proc/<pid>/task/*/stat`。
2. 然后再 drop_caches，采内存，和原来一样。
3. **怎么计算**：用相邻两个采样点之间的差值，算这 30 s 窗口的数，共 10 个窗口。第 1 个窗口用 T0 的读数和 T030 的读数相减；T0 之前同样先读 CPU。算出：
   - 整机 CPU 忙碌率，以及每个核的忙碌率，忙碌时间要扣掉 drop_caches 本身花的时间；做法是记下每次 drop_caches 前后的时刻，报告里写明窗口里包含了 drop_caches；
   - Cobalt 占单核的百分比；
   - 每个窗口 CPU 占用前 5 的进程。
4. **报告**：写出每个指标在 10 个窗口里的平均值和峰值，并画曲线。
5. **D 和 A 的 YouTube CPU 补测**：放到它们做漂移检查的时候（D 在 .13 上，A 在 .25 上），按新的做法再做一次 YouTube。今晚的报告里，D 和 A 的 YouTube CPU 写"未测，漂移检查时补测"。

**另外：T0 到开始播放的间隔**：D 是 3,208 s，A 是 573 s，差别很大，会影响和 T0 的对比。以后由 Codex 自己打开视频，间隔就能固定下来（第 22 节）。

## 26. v7.17（12-31 04:27，用户决定）：三个 case，三台电视各测一个；YouTube 由 Codex 全程控制

| case | 电视 | 镜像（同一块板上比较） | 状态 |
|---|---|---|---|
| 1. O2 + 总部内核 对 O2 + LLVM 内核 | .13 | O2（b665）对 D（LLVM 内核最优配置） | D 已测完 3 次有效启动；现在测 O2 |
| 2. MLGO：Official 对 Custom 对 VD_KERNEL_DEV | .25 | B（Official）对 A（Custom） | A 已测完；现在测 B |
| 3. lld 对 ld | .26 | A（lld）对 C（GNU ld） | 两个都在 .26 上新测：先 C，后 A |

- **case 2 里的 VD_KERNEL_DEV：** 对应镜像 D2 的 QB 上次因为 wizard 的 C# 编译器被杀（exit 137）失败了，镜像没有生成，今晚测不了。需要用户现在重新提交 D2 的 QB。另外，D2 的内核配置和 D 一样（ld.lld -O2 + DCE），和 A、B 不一样，所以 VD_KERNEL_DEV 的单变量对比是 D2 对 D，要等 D2 编好以后放在 .13 上测。今晚的报告里，case 2 先写 Official 对 Custom，VD_KERNEL_DEV 那一项写"镜像重编中"。
- **case 3 的 A 和 C 都在 .26 上测**，属于同一块板上的对比。第 24 节原本把 .26 上的 A 当作"跨板校准"，这个说法取消，A 和 C 就是一对正常的对比。C 测完以后，可以先拿 .25 上的 A 写一版初步对比，标"跨板，初步"；.26 上的 A 测完后，改用同板结果。
- **E（ld.lld -O2）今晚不测**，第 24 节里".25 测完 B 后接着测 E"取消。
- **YouTube：** 用户先在每块板上登录好 YouTube。之后什么时候开始、怎么打开视频、怎么调画质、怎么读 Stats for nerds、怎么退出，都由 Codex 用模拟遥控器按键或 app_launcher 自己完成，Codex 要先自己摸索出可行的做法。时机限制按第 22 节和第 25 节。
- **D 和 A 的 YouTube 要按新方法重做：** 之前那次只算试跑。D 在 .13 上重做，A 在 .25 上重做，做完再改刷 O2 和 B。

## 27. v7.18（12-31 07:40）：case 1 改回 D 对 MODS；MODS 内核身份更正；CSSP；D2 已就绪

1. **case 1 的对照镜像改回 MODS（b253）**，O2 b665 改为可选、放到之后。原因：MODS 和 D 带同样的 32 个 shelve，x85 已有 D 对 MODS 的静态数据；O2 b665 还差 shelve、base 和 product 日期。
2. **MODS 内核身份更正：** .13 板上 `/proc/version` 为 `clang version 20.0.0git (6a84af704f57…) + GNU ld 2.43`，编译机 A1214DKG、UTS_VERSION 与 x82 一致。x82 读的是 tztv-kernel-devel 头文件里的 LINUX_COMPILER（gcc 14.2.0），和实际运行的内核不一致，以板上为准。所以 MODS = O2 + 总部 clang 20 内核 + GNU ld，case 1 即"总部 clang 20 + GNU ld 内核 对 我们的 LLVM 22 + custom MLGO + lld -O2 + DCE 内核"。报告里所有"GCC 内核"的说法一律改为"总部内核（clang 20 + GNU ld）"。
3. **应用在线更新（CSSP 127.26.12241 → 12301）：** settle 上限放宽到 8 次启动；应用版本不同只记录不停；compare.md 加"MemUsed − Netflix PSS − CSSP 进程 PSS"和全部应用版本差异表。内核侧指标照常直接对比；整机用户态内存在 case 1、2 里算初步结果，周日 D、A 在新应用版本下各重测 2 次有效启动 + 1 次 YouTube。
4. **测量期间不给 Codex 发消息**（会中断正在采的启动，那次作废）。
5. **D2（b672，RELEASE_20261231.9）已就绪，x90 核实：** utpa2k 修复在；和 D 的 .config 只差 `CONFIG_MLGO_INLINER_MODEL`（custom → VD_KERNEL_DEV）；product 包版本 0 差异。周日在 .13 上和 D 比。
6. **镜像保存：** 用户已把 A、B、C、D、D2、E、MODS、1229.5 的镜像存到 U 盘（updateX24_*），周日直接刷，不用重起 QB。

## 9. 修订记录

| 版本 | 日期 | 改动 |
|---|---|---|
| v7.17 | 2026-12-31 04:27 | 用户决定：三个 case 三台电视各测一个（.13 O2 对 D，.25 B 对 A，.26 C 对 A）；VD_KERNEL_DEV（D2）需要重编，测 D2 对 D；E 今晚不测；YouTube 由 Codex 全程控制，D 和 A 的 YouTube 重做（第 26 节） |
| v7.16 | 2026-12-31 04:23 | YouTube 测试补上 CPU：每个采样点先读 /proc/stat、loadavg 和所有进程的 stat，再 drop_caches；D 和 A 的 YouTube CPU 记为"未测"，漂移检查时补测（第 25 节） |
| v7.15 | 2026-12-31 04:17 | 用户确认三块板同型号：.26 先测 C（跨板对比 A 对 C，标"待校准"），再测 A 做校准；.25 测完 B 后测 E；.13 不变（第 24 节） |
| v7.14 | 2026-12-31 04:13 | 加第三块板 .26：测 A 再测 E（E 对 A，今晚完成），时间够就做 1229.5 冒烟检查；由单独的 Codex 负责，用包装器绑定 X24UL 配置（第 23 节） |
| v7.13 | 2026-12-31 04:03 | 用户决定：YouTube 由 Codex 自己完成（只在这个测试段里允许按键、启动应用、读屏幕）；先做完 D 和 A 的 YouTube，再同时刷两块板；新镜像每个各做 1 次 YouTube（第 22 节） |
| v7.12 | 2026-12-31 03:56 | 今天必须测完三组：B、C、O2 各测 2 次有效启动，今晚不做 YouTube，.25 测 B 后接着测 C；第 2 个 Codex 只做报告（第 21 节） |
| v7.11 | 2026-12-31 03:54 | 用户要出报告：.13 现在改刷 O2（MODS 放到明天），.25 现在改刷 B，然后刷 C（晚上跑），1229.5 放到明天（第 20 节） |
| v7.10 | 2026-12-31 03:51 | 时间紧：YouTube 每个镜像 1 次；.13 测 MODS → O2（晚上），.25 测 1229.5 → B → C（晚上）；无人值守的要求；0021l 和测量同时做（第 19 节） |
| v7.9 | 2026-12-31 02:46 | 恢复 YouTube 4K 测试（有人值守，每个镜像 2 次，在 3 次有效启动之后、改刷下一个镜像之前做；第 18 节）；v7 第 4 节把 F 写成"这一轮不做"是错的 |
| v7.8 | 2026-12-31 02:41 | D、A 各 3/3 有效；下一组 .13 测 MODS，.25 测 1229.5（冒烟）然后测 B；刷机用 U 盘的处理（第 17 节） |
| v7.7 | 2026-12-31 01:19 | P2 开窗容差 `--p2-start-slack 3.5`（kit v2.1.2-llvm）；D attempt-03 不计数；.25 拔掉 U 盘、重新定 USB 基线，A 重新计数；.13 保持 Kingston U 盘不动（第 16 节） |
| v7.6 | 2026-12-31 00:51 | .25 用包装器指定 X24UL 配置；default-actions-catalog 更新失败的判定；D attempt-02 判为有效；media-server 负载的处理（第 15 节） |
| v7.5 | 2026-12-31 00:16 | "D 状态被 SIGKILL" 的诊断日志和后面的调用栈一律只记录；kit 超长 sdb 请求的修法（v2.1.1-llvm）；D attempt-01 不计数（第 14 节） |
| v7.4 | 2026-12-31 00:00 | hid_samsung 的 Unknown symbol 和 sdbd 在 D 状态被 SIGKILL 的 Call trace 改为只记录，先测完一轮（第 13 节） |
| v7.3 | 2026-12-30 23:41 | D 卡在向导的原因是 USB hub（用户已拔掉）；第 11 节取消，恢复第 1 节的顺序；新增 USB 外设规则和向导完成检查；静态对比由 PM 用 x85 做（第 12 节） |
| v7.2 | 2026-12-30 22:53 | 用户决定先测 MODS 对 A，两块板交叉两轮（第 11 节）；第 1 节的顺序暂停，等 D 的问题查清 |
| v7.1 | 2026-12-30 22:35 | 按 x82 结果：D 在 .13、A 在 .25，两串顺序对调；MODS 的内核其实是 GCC 14.2 + GNU ld（原先写错了）；新增第 10 节内核身份表 |
| v7 | 2026-12-30 | LLVM PM：改为 .25 和 .13 两块板并行（第二块板起初写的是 .26，22:07 按用户要求改为 .13），由 LLVM 线 Codex 测（工作站 .10）；新镜像（带 14613380）；开机健康检查；这一轮不做 H 段和压力启动；1229.5 只做冒烟检查；同板对比关系 |
