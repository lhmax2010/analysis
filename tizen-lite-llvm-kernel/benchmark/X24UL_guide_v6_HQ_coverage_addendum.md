# X24UL 板测指南 v6 增补：覆盖总部要求（LLVM PM，2026-12-29）

本增补加在 guide v5.1 上，合起来就是 v6。A、B、C、MODS 和 O2（b665）都按 v6 测。v5.1 里已有的规则全部不变。

---

## 0. 总部的要求和 v6 的覆盖情况

| 总部的要求（来源） | v5.1 是否已覆盖 | v6 补什么 |
|---|---|---|
| 内核内存：text、rodata、data、MemTotal、MemUsed（总部 12-27 自己测 O2-LLVMK 时用的指标） | 部分（`Memory:` 行、MemTotal、iomem） | 第 2 节：内核运行时内存的细项 |
| 评估报告要加"内核模块效果（缩减率）"（12-28） | 部分（每个 B 采样存了逐个模块的 lsmod） | 第 3 节：模块的运行时大小 + 静态缩减率 |
| Official 和 Custom MLGO 对比，在 X24UL 上做（12-27） | 是（A 对 B） | 第 6 节：对比关系 |
| ld.lld 和 GNU ld 对比，静态 + 运行时（12-28） | 是（A 对 C） | 第 6 节 |
| LLVM 内核和 GCC 平台的兼容性（总部 12-18 的顾虑） | 没有 | 第 4 节：模块加载和内核日志检查 |
| ROUND2 报告格式：BUILD/IMAGES 表、内存、进程监控、限制、YouTube 4K 内存、开机时间、跑分、TPT | 部分 | 第 5 节：报告格式 |
| 包和镜像大小对比（12-23） | 是（第 13 节第 6 条） | 第 5 节，写进报告 |

---

## 1. 镜像和排队顺序（取代 v5.1 第 3 节表格下面的排队顺序）

-Os 暂时搁置。.13 上按下面的顺序测，每个镜像都跑完整的 v6 流程：

| 顺序 | 镜像 | manifest（md5） | base | 内核 banner 应为 |
|---|---|---|---|---|
| 1 | O2（b665/19766665） | X24UL_O2_QB.txt（7c88841c…，没有 shelve） | neon 20261119.1 | 总部产品内核：clang 20.0.0git + GNU ld 2.43 |
| 2 | A：O2 + LLVM 内核 + Custom MLGO | …CustomMLGO_obs1225_QB.txt（a980c312…） | OBS 20261225.1 | clang 22.1.8 + LLD 22.1.8 |
| 3 | MODS：O2 + 模块修复（总部内核） | X24UL_O2_MODS_bbs1223_QB.txt（31815eef…） | bbs 20261223.5 | 同 O2 |
| 4 | C：A 改用 GNU ld | …CustomMLGO_BFD_obs1225_QB.txt（10008ef4…） | OBS 20261225.1 | clang 22.1.8 + GNU ld 2.43 |
| 5 | B：A 改用 Official MLGO | …OfficialMLGO_obs1225_QB.txt（c7169f36…） | OBS 20261225.1 | 同 A，靠 BUILD_ID 区分 |
| 6 | 漂移检查：重新刷回 A | — | — | 1 次 settle + 1 次正式测量，规则同 v5.1 第 14.4 节 |

- 漂移检查用 A，因为 A 是参与对比最多的镜像。
- 每个镜像的 BUILD_ID 由 LLVM PM 在 QB 编完后提供。
- 每个镜像编完后，镜像要马上下载到 Native Server 存一份。

---

## 2. 内核运行时内存（每次 B 采样都已经存了 meminfo，这里只是规定报告里要单列哪些项）

每次启动都要报，取 5 次 B 采样的中位数和范围：
- `/proc/meminfo` 的 MemTotal、MemAvailable、Slab、SReclaimable、SUnreclaim、KernelStack、PageTables、VmallocUsed、Percpu、CmaTotal、CmaFree（读不到的项写"无此项"）；
- `/proc/iomem` 的 System RAM 区间、Kernel code、Kernel data（只记录）；
- 内核 `Memory:` 行：拆成 kernel code、rwdata、rodata、init、bss、reserved、cma-reserved 七个数。

跨镜像对比时：
- 每一项单独比较；范围有重叠的写"无法区分"；
- KernelStack 要单独点出来，它能反映不同编译器编出的内核栈用量有没有差别。

---

## 3. 内核模块：运行时大小和缩减率

1. **运行时（板上）：** 每次 B 采样的逐个模块 lsmod，kit v2 已经在采。报告里要给出：
   - 每个模块在 3 次有效启动中的大小（5 个采样一般都一样；不一样就报范围）；
   - 已加载模块的个数和名单。不同镜像之间的名单差异要逐个列出：只在一边加载的模块，要说明原因，否则就是兼容性问题，按第 4 节处理。
2. **缩减率：**
   - 对每个两边都有的模块，算 (A − 对照) / 对照，对照分别是 O2 和 MODS，再给出合计；
   - 同样算 A 对 C、A 对 B；
   - 总部只要求一个总的缩减率，这里额外按模块列出最大的前 20 个变化，正负都列。
3. **静态（Native Server，由 LLVM PM 负责，不在板上做）：** 从各 QB 的内核和模块 rpm 统计每个 .ko 的大小（text、rodata、data、bss，以及加载后按页对齐的大小），和板上的 lsmod 结果互相核对。

---

## 4. LLVM 内核的兼容性检查（新增，只读）

每个镜像的 step 0 做一次，每次有效启动的 G 段再做一次：
1. `dmesg` 里查以下几类行，按类别计数，并保存原文：
   - `WARNING:`、`BUG:`、`Oops`、`Unable to handle`、`Kernel panic`、`Call trace`；
   - `Unknown symbol`、`disagrees about version`、`module verification failed`、`invalid module format`、`version magic`；
   - `kmemleak`、`soft lockup`、`hung task`、`rcu.*stall`。
2. 所有在 `/lib/modules/$(uname -r)/` 下、按产品配置应该自动加载的模块，要和 O2 镜像的已加载名单对比；少了的列出来。
3. `/proc/kallsyms` 的行数（只记录）：不同编译器编的内核符号数量不同是正常的，有这个数，出问题时能确认 kallsyms 可用。
4. **判定：**
   - 第 1 条第一类和第三类出现在 LLVM 内核镜像上，但在 O2 和 MODS 上没有：先停下来报告；
   - 第二类出现在任何镜像上：先停下来报告；
   - 只在所有镜像上都出现的行：只记录。

---

## 5. 报告格式（按总部 ROUND2 的结构）

每个镜像一份，最后再加一份跨镜像对比。下面每一节都要有。没测或测不了的，在"限制"里写明。

1. **BUILD/IMAGES 表：** QB 号、QB 链接、镜像 URL、BUILD_ID、manifest 名和 md5、base URL、产品 URL、build.conf、内核 shelve、内核 banner。
2. **内存：**
   - 主要内存指标（v5.1 第 10 节）；
   - MemUsed（≈ MemTotal − MemFree）；
   - MemAvailable；
   - 第 2 节的内核细项；
   - vd_memps TOTAL 行；
   - 每个进程的 PSS（前 20 个）。
3. **进程监控：**
   - 两个 P2 窗口里 CPU 前 15 的进程；
   - C 段 233–594 s 期间，前 10 个进程的 PSS 随时间的变化（按 smaps_rollup 采样）。
4. **限制：** 和总部测法的差异（隔离网络、HDMI1 空信号源、PERF 镜像），base 的差异，以及没做的项目。
5. **YouTube 4K 内存：** 按 v5.1 第 14.3 节，有人值守时做，两个对比的镜像次数相同；没做就写进"限制"。
6. **开机时间：** D-manager 的 pre_userspace、userspace、finish 三段，加上 native-home 的启动时刻（近似值）。
7. **跑分：** CoreMark、Dhrystone、Whetstone，各 3 次的中位数；micro 各 5 次的中位数，加 H 段应用启动和压力启动的结果。
8. **TPT：** 由团队工程师用 HyperUART 测，不在 kit 里做。报告里留出这一节，写明由谁测、什么时候测。
9. **内核和模块：**
   - 第 2 节的内核运行时内存；
   - 第 3 节的模块缩减率；
   - 第 4 节兼容性检查的结果。
10. **包和镜像大小：** v5.1 第 13 节第 6 条的结果：rootfs、镜像大小、变化最大的前 20 个 rpm。

---

## 6. 对比关系（跨镜像对比报告按这几组写）

| 对比 | 能看出什么 | 两边不同的地方 |
|---|---|---|
| A 对 MODS | LLVM 内核本身的效果（主要结论） | 内核编译器、链接器和 MLGO 模型；base（OBS 1225.1 对 bbs 1223.5） |
| A 对 O2 | 全部效果（内核加模块修复） | 内核，29 个模块修复，3 个 shelve，base（对 neon 1119.1） |
| MODS 对 O2 | 只看模块修复的效果 | 32 个 shelve，base |
| A 对 C | ld.lld 对 GNU ld（静态和运行时） | 只差顶层 Makefile 里的 LD |
| A 对 B | Custom 对 Official MLGO | 只差 init/Kconfig 里选的模型 |

base 的差异在报告的"限制"里写明。按照之前定的规则，对比时 base 主要提供工具链和基础库，要紧的差别只有 LLVM，其他基础库的小差别可以忽略。

---

## 7. 对 v5.1 条文的调整（对照 -Os 线最新的 v5.1 核对过；有冲突时以本节为准）

1. **第 3 节第 3 条"一对镜像要用同一个 base"：** 这一轮由 LLVM PM 决定放开。O2（b665）用 neon 1119.1，MODS 用 bbs 1223.5，A、B、C 用 OBS 1225.1；第 6 节的表里已经写明每组对比在 base 上的差别。真正只差一个变量的是 A 对 B 和 A 对 C 这两组。
2. **第 3 节第 5 条的 banner 表：** 加一行"O2（b665，X24UL_O2_QB.txt）：BUILD_ID 刷机后读取，banner 和 O2 参考 20261225.3 相同，即总部产品内核 `clang version 20.0.0git … GNU ld (GNU Binutils) 2.43`"。O2 参考 20261225.3 那一组只作为历史记录。
3. **第 4 节 step 0 里 vd_memps、irq_storm、bpftool 的预期：** 只有 MODS（bbs 1223.5）按原规则判定。O2（neon 1119.1）和 A、B、C（OBS 1225.1）都只记录，不作为判定条件。
4. **第 13 节静态对比**，按这一轮的镜像调整：
   - 第 1 条（-O 级别统计）：这一轮所有镜像都是 O2，用户态的包完全相同（2232 行 PACKAGE 一致），**不做**。
   - 第 2 条第 1、2 项（内核本体和树内模块必须一致）：只用于 **MODS 对 O2**，两边都是总部内核 vdlinux@14571061，必须一致。A、B、C 的内核本来就和它们不同，不比较这一条。
   - 第 2 条第 3 项（树外模块）：MODS 对 O2 时，差异只能来自那 29 个模块修复 shelve 改动的包，其余的树外模块必须一致。
   - 第 3 条（包差异）：每个镜像对 O2 列出差异。预期只有 shelve 涉及的包，以及 base 不同带来的差异；base 带来的差异单独列一张表。
   - 第 4 条（llvm-22@14540048）：所有 manifest 的 PACKAGE 里都有这一行，而且写进 QB 的 base 包 CL 不会生效（12-28 用户确认），所以**不做**。
   - 第 5 条（放行条件）：只保留"MODS 对 O2，第 2 条第 1、2 项不通过，就先停下来，不上板"。
   - 第 6 条（静态收益）：照做，每个镜像对 O2 都做。
5. **第 14.1 节压力启动：** 总部没有要求这一项。memhold 如果在第一个镜像（O2 b665）开测前已经完成，包括 SHA 写进 KIT_CHANGELOG 和板上 dry run 都通过，那么所有镜像都做 3 次压力启动；如果来不及，**这一轮所有镜像都不做**，写进"限制"，不能只给部分镜像做。
6. **第 14.4 节漂移检查：** 由本增补第 1 节第 6 行代替，即最后重新刷回 A，做 1 次 settle 加 1 次正式测量。判定规则不变：结果落在 A 那组的范围之外，报告写"有漂移"，受影响的对比写"无法区分"，并先找 LLVM PM。
7. **谁来测：** 用已经装好 kit v2.1 的那个 Codex 工作站来测，目前是 GCC -Os 线的 .11，参数照 v5.1 第 6 节。每个镜像测完，结果都交给 LLVM PM。
8. **第 15 节修订记录：** 加一行"v6 | 2026-12-29 | LLVM PM：总部要求的覆盖（本增补第 0 到 6 节），以及对 v5.1 的调整（第 7 节）"。
