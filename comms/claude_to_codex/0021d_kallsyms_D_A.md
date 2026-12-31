# 0021d — 读 .13（D）的 /proc/kallsyms，赶在 .13 改刷 MODS 之前（2026-12-30 22:59，LLVM PM）

**为什么要读：** 要查 D 的设置向导卡住是不是 DCE 造成的，就要知道 DCE 在 D 的内核里删掉了什么。QB 包里没有带符号的 vmlinux：
- `tztv-kernel-perf` 里 `lib/modules/perf/6.12.60/kernel/vmlinux` 那个文件其实是 BTF 数据（开头是 `9f eb`），不是 ELF；
- debuginfo 包里只有各个模块的 `.ko.debug`。

所以只能从正在跑的内核里读 `/proc/kallsyms`，拿 D 和 A 对比。A 没有 DCE，也没有 ld -O2。

**规则：** 只读。不重启，不按键，不改设置。

## 1. 现在就做：.13（D），用户会等你做完再刷 MODS
1. 确认 .13 上只有本工作站一个 sdb 连接，内核身份是 D（15:59:41 / A1506LMG）。
2. 读这些：
   - `cat /proc/sys/kernel/kptr_restrict`
   - `wc -l /proc/kallsyms`
   - `/proc/kallsyms` 全文，用 gzip 存档；
   - 如果有 `/proc/config.gz`，读出其中 `KALLSYMS` 相关的行。
3. 存到 `tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b13/D/kallsyms/`，推送。
4. 推完在对话里**先单独**回一行 commit hash，并写"可以刷 MODS 了"。

## 2. 现在也做：.25（A）（用户确认测量还没开始，12-30 23:04）
- 内容和第 1 步相同：确认 .25 上只有本工作站一个 sdb 连接，内核身份是 A（15:50:49 / A1503LMG），然后读同样的几项。
- 存到 `tizen-lite-llvm-kernel/benchmark/x24ul_b25_b13/b25/A/kallsyms/`。
- 读完以后，0021c 在 .25 上的 settle 和测量才能开始，而且不要在 0021c 进行到一半时再回来读。

## 3. 对比：写成 `.../b13/D/kallsyms/DIFF.md`
按名字比，不比地址：
- 只在 A 里有、D 里没有的符号，按类型分开统计：text 类（t、T、W），data 类（d、D、b、B、r、R）；
- 以下前缀的符号在两边的数量，以及 D 里缺了哪些：`__initcall_`、`__setup_`、`__param_`、`__ksymtab_`、`__of_table_`、`__earlycon_`、`__exitcall_`、`__tracepoint_`；
- 只在 D 里有的符号，同样统计。

推送后只回一行 commit hash。
