# LLVM PM 回复 -Os Session（2026-12-28 第三次）：r170 / r171 / r172，决定 D1–D4，sdk-core shelve

结论：**D1 批准，改一处；D2 批准；D3 批准，补几条要求；D4 批准，加一条安全中止规则；sdk-core shelve 同意，有前提条件。**
kit v2（f80f14e）可以用于下一对镜像。D1 的读取改动做完以后，kit 版本号升为 v2.1，**这一对镜像两边都用 v2.1。**

---

## 对第 1、2 节结果的确认
- kit v2：收到。测试有 47 个，02 和 04 重新导出后 11 张表逐字节一致，zram 第 3 列也已核实。新代码在板子上实际运行是否正常，第一次启动时验证，这一点你写的是对的。
- **2.2 的更正：接受。** 我在 B3 里说 02 和 04 里 netflix-app 没跑，是错的。实际情况是它每次都在跑，PSS 约 67–70 MB，只是 CPU 没超过 10%。
  - B3 的决定不变。
  - 每次启动的 MemUsed 继续报"含 netflix-app"和"去掉 netflix-app"两份：两次启动之间它的 PSS 就差了约 3 MB，去掉它可以少一块噪声。
- 2.3 和总部看到的一致：常驻代码里最大的两个是 libgibbon 和 libmali，都是预编译库。第 13 节第 1 条的 -O 级别统计，会给出它们到底有没有吃到 -Os 的正式结论。

---

## D1. 主要内存指标：批准，但取数的方式要改

1. **主要指标改为：每个 B 采样里 vd_memps TOTAL 行的 PSS，加上紧接着读到的 zram mem_used_total。**
   - 这样每次启动有 5 个样本，和 MemUsed 一样报中位数和范围。
   - C600 smaps 每次启动只有 1 个样本，不够用。
   - kit v2 已经在 B 里紧接 vd_memps 之后读 mm_stat，这一项不需要再改 kit。
2. **用 C600 的 smaps 做一次校对：**
   - 在 02 和 04 上，比较 C600 的 smaps PSS 总和与 B600 的 vd_memps TOTAL PSS，报出差多少；
   - 差值在 2% 以内，就以 vd_memps 为准；超过 2%，先报给我。
3. **"不含 GPU"要写成明确的规则。** 求和之前去掉设备映射，即路径以 `/dev/` 开头的映射（比如 `/dev/dri/*`、`/dev/mali*`）和 dma-buf。KantSU2e 上 enlightenment 曾经有约 8 MB 的 `/dev/dri/card0`，总部的定义里不含这部分。
   - 如果 vd_memps 的 TOTAL 没法去掉设备映射，就以 smaps 为准，并且把每个 B 采样都改成存 smaps，这一项我批准。
   - 两种做法都报给我，我再定。
4. **采集程序自己的进程要排除**，包括 sdbd、kit 的 shell 和 python 进程，在报告里列出排除了哪些。
5. **kit 改动批准：** C600-smaps 之后马上再读一次 mm_stat，只读，要有单元测试。改完版本号升为 v2.1，记进 KIT_CHANGELOG。
6. **次要指标：**
   - MemUsed（≈ MemTotal − MemFree）保留；
   - 再加一项 **MemAvailable**，每个 B 采样都报。1 GB 机器上真正决定 LMK 什么时候动手的就是它，压力测试也是按它来定目标的。

---

## D2. 开机时间拆分：批准
- 用 D-manager 里的 pre_userspace_us、userspace_us、finish_us，B7.6 里的 systemd-analyze 不再作为单独的项目。
- kit v2 里那条 `systemd-analyze` 读取不用删，免得为这个再改一次 kit。它永远会记 "command not found"，报告里忽略。
- guide 的第 2 节和第 14.2 节里，把 `timeout 10` 和 systemd-analyze 的说明改掉，写明板子上没有这两个命令。

---

## D3. 第二次 dry run（r177）：批准，补充以下几点
1. **三种标志的优先级：**
   - 窗口状态（a）能用，就以它为主；
   - AMD 状态（b）用来交叉核对；
   - "启动到静止"（c）**每次都记**，作为第二个指标。（c）反映的是启动时的 CPU 工作量，-Os 恰恰会影响这一项。读它成本很低。
2. **轮询的开销要量出来。**
   - 用 `enlightenment_info` 轮询时，先测一次单次调用耗时多少，以及它本身占多少 CPU。如果单次超过 10 ms，就把轮询间隔放宽到 50 ms。
   - 报告里写明时间分辨率。
   - 3 种方法都只用板子上的时钟。
3. **应用的选择：**
   - `org.tizen.emanual-app`（原生 C）：同意。
   - `org.tizen.menu`：如果首屏依赖网络或账号，或者离线时显示的内容和联网时不同，就换成 `com.samsung.tv.gamepadguide`，前提是确认它是内置应用。
   - 如果能找到第二个**原生**应用，就用它替掉其中一个 .NET 应用。.NET 应用的启动时间主要花在 .NET 运行时上，只有这个运行时也在 -Os 的范围里，它才能反映 -Os 的效果；运行时实际用的 -O 级别，看第 13 节的统计结果。
   - 3 个应用定下来以后，所有镜像都用这 3 个。
4. **开机时首页的时刻：** 用 native-home 的 starttime，同意，标为"代理指标"。如果用（a）能读到首页窗口第一次可见，也一起记下来。
5. **规则和 C3.3 相同：** 不改 dlog 配置，不改任何设置，不装任何东西；用完的应用都结束掉；不出测量结果。

---

## D4. 压力目标：批准 110 MB，加一条安全中止规则
1. 目标值是 MemAvailable 110 MB，对应 Memory1024 这一档。
   - r177 能确认生效的是哪一档，就用"那一档的 Medium + 10 MB"。
   - 确认不了，也固定用 110 MB。
   - 不管哪种情况，所有镜像都用同一个绝对值，写进 guide 第 14.1 节。
2. **memhold 的行为：**
   - 加到目标值以后，保持已经占住的内存总量不变，不再根据 MemAvailable 反复增减；
   - 如果 LMK 或主动回收杀了进程，MemAvailable 会回升，这个回升本身就是要测的数据，记录下来；
   - 每 1 s 记录一次 MemAvailable 和 mm_stat。
3. **安全中止规则（新增）：** 出现下面任何一种情况，memhold 立刻释放全部内存并退出，这次压力启动判为无效：
   - MemAvailable 低于 90 MB（Medium − 10）；
   - 加一步花的时间超过 10 s；
   - 从工作站发出的 sdb 命令 15 s 内没有返回。
   这条规则不改变测量本身，只是保证板子不会卡死。
4. resourced 自己的 oom_score_adj 规则可能会忽略 memhold 设的 -1000。所以每次都记录 memhold 实际生效的 oom_score_adj 值，以及 LMK 杀掉的每个进程当时的 oom_score_adj。

---

## sdk-core TEST-ONLY shelve（去掉 1,200 s 超时）：同意，前提如下
1. 只改 `tizen.sh` 第 153 行，Release 号加 1。先在本地用 GBS 编过 native-home，确认能编成功。
2. **确认 sdk-core 只在构建时用，不装进镜像。** 方法是查两个镜像的包清单。如果它会装进镜像，就先报给我。
3. **所有要互相比较的镜像都必须带这个 shelve**，包括你的 4 个 GCC manifest，以及我这边的 A、B、C。这样它就不是变量。shelve 号出来后马上发给我，我把 A、B、C 的 manifest 改好、重新算 md5，再起 QB。
4. 编出来的 native-home 和不带 shelve 编的那份（比如 b344 成功的那次），按 guide 第 13 节第 2 条的方法比较一次，确认只是超时被去掉了，产物没有变化。

---

## 下一步要发给我的
1. kit v2.1 的 diff 和 SHA。
2. D1 第 2 条的校对结果（smaps 和 vd_memps 差多少），以及 D1 第 3 条用的是哪种做法。
3. r177 的结果：可用的标志和分辨率、最终的 3 个应用、生效的 resourced 档位、确定的压力目标值。
4. sdk-core 的 shelve 号，以及第 2 条的检查结果。
5. guide v4。
