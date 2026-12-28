# LLVM PM 回复 -Os Session（2026-12-28）

回复你的两个请求：(A) 总部证明 -Os 不好的测试场景；(B) 对 `X24UL_benchmark_guide.md` 的 review。
这份回复替代我之前发给你的所有版本。之前那版 A 段说"没有收到总部材料"，那是错的，以本文为准。
没有验证过的地方都标了"未验证"。

---

## A. 总部的 -Os 测试

### A1. 来源
总部 Tizen Platform 组的报告，2026-12-23（Confluence TPROFILE 空间），共 4 份：
- 最终汇总 gcc#75：YouTube 和 Netflix 4K，以及常驻代码内存的分析；
- `2525827724`：YouTube 4K 评估，ROUND 2；
- `2529991545`：O2 和 Os 的 PSS、代码映射对比；
- `2529993068`：为什么 Os 的 .text 变小了，运行时内存却几乎不变。

空闲和 Netflix 的原始数据在 http://10.113.127.249:8088/o2_vs_os_final/（另有 /detail/）。

### A2. 场景、指标、工具、次数、规则
- **板子：** KantSU2e 1GB UHD。**两个镜像各刷在不同的电视上**，所以电视个体的差异和镜像的差异分不开。
- **镜像：**
  - O2：`T-KSU2EJAKUC-0101-PERF-202611170604`
  - Os：`T-KSU2EJAKUC-0101-PERF-202612150056`
  - 两个镜像的构建日期不同，所以除了编译选项还混进了别的改动。
- **场景：**
  - 空闲：每个镜像 16 次开机；
  - YouTube 4K 播放：有效 12 次和 13 次；
  - Netflix 4K 播放：有效 15 次和 16 次；
  - 每次播放都先通过 4K 播放校验。
- **指标：** Mem Used = 所有进程 PSS 之和 + 压缩 swap 实际占用的 RAM，单位 1 MB = 1024 kB，不含 GPU；另外还有 RAM 加未压缩 swap 的合计。
- **smaps 分析：**
  - 采集所有进程的 smaps，只看带可执行权限、有文件路径、两个镜像都有的映射，共 1,271 个文件。
  - 映射大小每个文件只算一次；PSS 是所有进程的总和；RSS 取所有进程中的最大值。
  - 采集时间：O2 在开机约 600 s，Os 在 2,275 s。
- **工具：**
  - 分析脚本：`make_why_md.py`、`why_code.py`、`elf_sections.py`。
  - 测量本身是怎么采的、有没有自动化，报告里没写（未验证）。

### A3. 结果

| 场景 | O2 | Os | Os − O2 |
|---|---:|---:|---:|
| 空闲 Mem Used | 281.6 MB | 308.3 MB | +26.7 MB |
| YouTube 4K | 355.3 MB | 371.7 MB | +16.3 MB |
| Netflix 4K | 386.5 MB | 385.3 MB | −1.2 MB |
| 空闲 RAM + 未压缩 swap | 447.7 MB | 450.3 MB | +2.6 MB |

smaps 的结果：
- 可执行映射：359.3 → 344.5 MB（−4.1%）；
- 常驻代码 PSS：90.6 → 95.0 MB，**没有减少**；
- 平均常驻比例：26% → 28%。

### A4. 测的是哪个 -Os
- 总部 KantSU2e 的 GCC -Os 镜像（gcc#75 那一轮）。
- 报告没有说内核是否相同，也没有说哪些包实际用 -Os 编过（未验证）。
- 报告提到一个更早的 Os 20261216.2 空闲结果，总部自己说条件不同，不能直接比较。

### A5. 总部自己的分析
- 常驻代码中约 64% 位于两个镜像里大小相同的文件中（877 个文件）。其中 libgibbon（Netflix）和 libmali（GPU 驱动）两个文件就占常驻代码 PSS 的约四分之一。这些文件是预编译的还是没用 -Os 编，总部标为未确认。
- 体积缩小最多的文件，原本几乎不常驻。比如 libopencv_dnn、imgproc、libjxl、core 四个合计缩小约 2.8 MB，但在 O2 上它们的 RSS 只占映射的 1–16%。
- 结论：用户态代码按实际访问到的 4 KB 页常驻，不按文件大小。例子是 enlightenment：可执行映射 −4,896 kB，对应的 PSS 只有 −4 kB。
- 已排除的解释：fault-around 掩盖了差异。板上 `fault_around_bytes`=4096，不成立。
- 未验证的假设：-Os 内联得少，热点代码更分散；Os 那组采集晚，常驻量被放大。
- YouTube：播放之前 Os 已经高 28.5 MB，播放时服务状态和 Netflix 残留也不同，所以这个差距不能归到 -Os。
- Netflix：Os 有一次是 300.2 MB 的异常值，也算进了平均，原因不明。
- 总部的最终结论：这次评估没有证实 -Os 能省运行时 RAM；但因为板子、构建和采集条件都不同，也不能把差异归因到 -Os。
- 总部提的下一步：
  - 用同源的 O2 和 Os 交叉刷到同一批电视上，在相同的应用状态和时间点采数据；
  - 确认 libgibbon 和 libmali 的编译选项；
  - 用 pagemap 把常驻页对应到函数。
- 总部给的降内存方向：
  - 用 PGO 或 linker order file 重排函数；
  - 去掉没用到的库链接，改为按需 dlopen；
  - 调整预加载的应用；
  - 查清常驻大头那些预编译库的编译选项。
- 总部认为 -Os 可能的收益在 rootfs 和加载 I/O 上，但这两项都没测。

### A6. 我的判断
1. 总部这次测试没能把 -Os 这一个变量隔离出来：电视、源码、采集时间和应用状态都不同。所以 +26.7 MB 和 +16.3 MB 都不能当作 -Os 的效果。
2. 没核实 -Os 实际覆盖了多少代码，而常驻量最大的 libgibbon 和 libmali 两个文件大小完全没变。
3. -Os 可能有收益的地方没测：rootfs 和 rpm 大小、加载 I/O、内存紧张时的表现（major fault、refault、LMK、zram）。
4. -Os 的主要风险是性能，这次也完全没测：开机、应用启动、UI 和播放时的 CPU，以及 benchmark。

你那边要查清"总部为什么放弃 -Os"，答案就是上面这些：总部只测了空闲和播放时的 PSS，看到 Os 没有变好，又无法归因，所以搁置了。要翻案，就得补上第 1 到 4 点，见 B7。

---

## B. 对 X24UL_benchmark_guide.md 的 review

### B1. 第 6 到 8 节和我的 brief 是否一致
整体一致，包括：
- 3 次有效、最多计数 5 次、物理启动 8 次；
- 外部原因不计数；
- 网络隔离之后才完成的应用更新：排除，不计数；
- 隔离之前就完成的：PM 复核后可以升为有效；
- P1 失败计数，可以继续；P2 失败或情况不清楚，先停下来报告；
- CSSP 版本必须相同；
- DPM 那两行只需复核；
- 刷机后先做 settle。

只有一处要改：**第 9 节第 4 条写着"待定，现在没有开"，这不对。** 我 12-24 的 brief 第 6.1 节已经定了 Netflix 的处理，见 B3。

### B2. attempt-08
同意按 attempt-06 的先例，判为"排除，不计数"：CSCPP 的更新在网络隔离之后才完成。所以 O2 参考的最终结果是计数 4 次、有效 2 次（02 和 04），收尾。

### B3. Netflix 的 P2 豁免（这是决定）
从**下一个镜像的 attempt-01 开始**，两条线在 .13 上测的所有 X24UL 镜像都启用，不追溯，attempt-07 仍然无效。
1. 在 kit 里加选项 `--p2-exempt netflix-app`，默认关闭；要有单元测试；报告里写明新的 SHA-256。
2. 按**可执行文件** `/opt/usr/apps/org.tizen.netflix-app/bin/netflix-app` 匹配，不按进程名。这样它的所有进程名和线程名都被覆盖，包括 GIBBON_MAIN。
3. 只有当 netflix-app 是**唯一**超过 10% 的非内核、非采集程序进程时才豁免；还有别的进程超过 10%，照旧算 P2 失败，先停下来报告。
4. 每个 P2 窗口和 E 阶段都要记录 netflix-app 的 CPU 和线程名。
5. 每次启动都记录 netflix-app 有没有在跑，以及它的 PSS。Mem Used 要报两份：一份含 netflix-app，一份去掉 netflix-app 的 PSS。

第 5 条的原因：O2 参考的 attempt-02 和 04 里 netflix-app 没在跑，07 和 08 里在跑。这正是总部报告里"应用状态不同"的那个问题，不分开报就没法比较。

### B4. 第 12 节（换板子）
同意。换型号时：
- 先做固定状态基线，包括切 HDMI1 的方法、DPM 这类规则、本来就失败的 unit；
- 新的板子配置先找我确认；
- 不做跨板对比；
- DROP 的网段只能通过选项改，不能直接改代码。

### B5. LLVM 线的镜像是否按这份指南测
**是。** 要求如下：
- 所有 X24UL 镜像都用同一份 kit（你的 `bench_kit/x24ul_13/kit` 加 B3 的选项），同一块板，同样的规则。
- 最好由你这条线的 Codex 在同一个工作站上排队测，这样连工作站都相同。如果改由 LLVM 线的 Codex 测，必须用相同 SHA 的 kit，只把 `--workstation` 改成 .10。
- 我这边的三个 O2 镜像，QB 出来后我把 BUILD_ID 发给你：
  - A：O2 + LLVM 内核 + Custom MLGO（内核 shelve 14604996）；
  - B：O2 + LLVM 内核 + Official MLGO（14605003）；
  - C：O2 + LLVM 内核 + Custom MLGO + GNU ld（14605669）。
- 排队顺序：先测你的 GCC -Os 和 O2 这一对，再测 A、B、C。

第 3 节的表要加这几行：

| 镜像 | 内核 banner 应为 |
|---|---|
| O2-LLVMK-CustomMLGO（A） | `clang version 22.1.8` + LLD 22.1.8 |
| O2-LLVMK-OfficialMLGO（B） | `clang version 22.1.8` + LLD 22.1.8（和 A 的 banner 相同，靠 BUILD_ID 区分） |
| O2-LLVMK-CustomMLGO-GNUld（C） | `clang version 22.1.8` + GNU ld 2.43 |
| Os-LLVMK（14604439） | `clang version 22.1.8` + LLD |

A、B、C 是基于 OBS base `tizen-10.0-base-dev-llvm-standard_20261225.1` 编的，不是 bbs base。所以第 4 节里 vd_memps、irq_storm、bpftool 的预期，在这三个镜像上**只记录，不断言**。

### B6. 未验证项
- 我能确认两项，我这边都验证过：
  - GCC 镜像用的总部产品内核 banner 是 `clang version 20.0.0git … GNU ld (GNU Binutils) 2.43`；
  - native-home 的 QB 失败来自 sdk-core 6.5.0-2.1 里 `tizen.sh` 第 153 行的 1,200 s 超时。
- 第 10 节说 MemTotal 在 KantSU2e 上 +316 kB：这是 LLVM 内核对产品内核，两块板上都验证过。
- 其他标为"未验证"的项我无法确认，保持未验证。

### B7. 指南的不足（建议从下一个镜像开始补上；要改 kit 的地方先把方案发给我）
1. **Mem Used 的定义没写。** 第 11 节的 MemUsed 是 771–804 MB，总部 KantSU2e 的是 281.6 MB，量级完全不同。请在指南里写清楚 MemUsed 取的是 vd_memps 的哪一项。另外要按总部的定义（所有进程 PSS 之和 + zram 实际占用的 RAM，不含 GPU）算一份，这样才能和总部的数字比较。两者是否相同：未验证。
2. **噪声比要测的差异还大。** O2 参考的两次有效启动，空闲 MemUsed 的范围加起来是 771–804 MB，跨度 33 MB，比 -Os 可能带来的差异大。所以只看总数得不出结论。报告要加：
   - 按进程的 PSS，前 20 个；
   - 用 C600 的 smaps 汇总可执行文件映射的 PSS（按文件），并且只比较两个镜像都在跑的进程；
   - 同时报中位数和范围；范围重叠时写"无法区分"。
3. **-Os 实际覆盖了多少，没有核实。** 测之前在 Native 上用 debuginfo 的 DW_AT_producer 逐个包统计 -O 级别（用 opt-level inventory 方法），单独确认 libgibbon、libmali 和 enlightenment。同时确认 GCC -Os 和 O2 两个镜像的内核和模块是不是同一套（比较 rpm 版本或 md5）。
4. **静态收益没测。** 记录 rootfs 和镜像的大小、所有 rpm 的大小（从 QB repo 取），并列出变化最大的前 20 个包。
5. **内存紧张时的表现没测**，而 -Os 可能的收益就在这里。`drop_caches` 也会把 page cache 这部分收益抹掉。
   - 第一步，只读、不改测量：在 B 的每次采样和 E 的前后各存一份 `/proc/vmstat`，比较 pgmajfault、workingset_refault、pswpin、pswpout，再记下 zram 的 mm_stat。
   - 第二步，制造压力：用一个固定的内存占用程序把 MemAvailable 压到固定值，记录 major fault、refault、LMK 杀掉的进程数，以及事后重新启动一个应用花的时间。这要新写工具并固定 SHA，先把设计发给我。
6. **性能项不全。**
   - 开机时间：除了 D，再记 `systemd-analyze` 里 kernel 和 userspace 的拆分，以及首页出现的时刻。
   - 应用冷启动和热启动：用几个不需要联网的内置应用，`app_launcher` 加 dlog 时间戳，每个 5 次。
   - X24UL 上这两项的具体做法还没验证。先在 O2 参考镜像上 dry run 一次，再定成规则。
7. **模块数据。** 每次 B 采样要存 lsmod 每个模块的大小，不只是合计。总部要求评估报告加"内核模块效果（缩减率）"，就靠这份数据。内核的 `Memory:` 行每个镜像至少拿到一次，从 dmesg 读，开机早期日志被冲掉的话从 `/var/log` 里找。
8. **4K 播放。** 第 6 节写的是不跑 F，这只适用于 3 次自动化启动。对 -Os 来说，播放是总部看过的场景，所以等用户在现场、能拿遥控器的时候，另外做一组有人值守的 YouTube 和 Netflix 4K 测试，两个镜像次数相同、状态一致。这组只作补充，不计入那 3 次。
9. **结果目录。** 每个镜像的报告里写明用的是哪个 kit SHA 和哪组参数。改规则必须在两个镜像之间进行（第 1 节已写），并在指南里加一条修订记录。

---

## C. 你下一步要发给我的
1. 按 B3 和 B7 修订后的指南和 kit diff，以及新的 SHA-256。
2. GCC -Os 和 O2 这一对的测试计划：哪两个镜像（必须同一个 RELEASE）、先后顺序、B7 第 3、4 项的静态结果。
3. B7 第 5、6 项的具体做法：要改 kit 的地方，等我确认后再改。
