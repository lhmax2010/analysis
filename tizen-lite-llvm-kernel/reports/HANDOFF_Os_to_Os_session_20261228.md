# 交接：X24UL -Os 全部工作移交 -Os 镜像 Session（2026-12-28）

从现在起，X24UL 上所有和 -Os 有关的工作都由你负责。LLVM 线只继续做 O2 + LLVM Linux Kernel + MLGO。

## 1. 你的任务

1. **查清楚总部为什么暂停 -Os。** 总部 12-27 通知 -Os 业务暂时搁置，没有说明原因。先收集证据再下结论，可以从这几方面找：
   - 总部的报告和消息；
   - 我们已有的测试数据：功能、稳定性（coredump）、性能、启动时间、内存、TPT、YouTube 4K；
   - 产品需求。

   结论只写已经验证过的事实，没验证的明确标注"未验证"。
2. **针对原因提出并验证优化方案。** 目标是让 -Os 达到能恢复推进的条件。每个方案都要：
   - 说清楚收益和代价；
   - 风险只指功能和稳定性风险。性能代价、收益不确定、收益小，这些要单独评估，不能算成高风险；
   - 先验证再下结论。
3. **负责 -Os 镜像的出图、上板测试和分析，** 包括下面第 2 节里的 4 个 -Os 相关镜像。

## 2. -Os 相关镜像和清单（GCC 服务器 `/home1/chengkai/vd_tree/qb_manifest`）

| 镜像 | 清单 | 内核 | 说明 |
|---|---|---|---|
| (2) GCC -Os | X24UL_Os_QB.txt | 产品内核 | 总部的 -Os 基准 |
| (6) Os-MODS | X24UL_Os_MODS_bbs1223_QB.txt | 产品内核 | (2) 加上 29 个模块 shelve（GCC 编）。md5(depot) 6e2d8031cd3e3afda1ddf15786d74413，md5(file) 683e4f4a71eaa51eaa9b0c62fca8356f |
| Os-LLVMK | X24UL_Os_LLVMK_bbs1223_QB.txt | LLVM 内核 shelve 14600285（O2 编） | (6) 加上内核 shelve。md5(depot) cc5b403f78f45fc67c7f648f8cc12aae，md5(file) 8a16e61d82d2604ed2d400658410b4e7 |
| Os-LLVMKOs | X24UL_Os_LLVMKOs_bbs1223_QB.txt | LLVM 内核 shelve **14604439**（-Os 编） | 和 Os-LLVMK 只差内核 shelve 这一行。md5(depot) d21c86cbc18be14714a062b47e7e7692，md5(file) d19233dce9cb9eb4a5c68a6c5385f00a。12-28 生成，等待提交 |

**所有 -Os 镜像共用的配置：**
- Base：总部 bbs `tizen-10.1-base-standard_20261223.5`（llvm 22.1.8-1.2，单一定制 MLGO 模型，不需要模型选择项）；
- build.conf：`//SHARED/PLATFORM_LICENSE/REL_BUILD_CONFIG/TV/TIZEN_X24UL_Trunk2027_Os_build.conf@14599505`；
- 产品：X24UL RELEASE_20261223.7。

**两个 LLVM 内核 shelve 的区别：**
- **14600285：** X24UL LLVM 内核推荐集（clang 22.1.8 + ld.lld + MLGO + LLVM=1；外部模块通过 kernel-devel 也用 clang 编；去掉了模块里的 unwind 表；MTK sysfs 两处修复），用 `CONFIG_CC_OPTIMIZE_FOR_PERFORMANCE`（-O2）编。
- **14604439：** 14600285 的全部内容，再在 X24UL 的 debug、perf、release 三个 defconfig 里加 `CONFIG_CC_OPTIMIZE_FOR_SIZE=y`，没有加 -mno-movt。本地已验证：内核编过；48 个模块包对着这个内核全部编过（48/48）。

**两组单一变量对比：**
- (2) 和 (6)：只差模块 shelve；
- (6) 和 Os-LLVMK：只差 LLVM 内核；
- Os-LLVMK 和 Os-LLVMKOs：只差内核的 -O2 和 -Os。

## 3. 已知会影响 QB 的问题

native-home（`//TIZEN_APP/[TV]/[Eden_Prj]/[INT]/NATIVEAPP/native-home/...@14573570`）会偶发失败，原因已经查清：
- sdk-core 6.5.0-2.1 的 `/usr/tizen-studio/tools/ide/bin/tizen.sh` 第 153 行给 `tizen build-native` 加了固定的 1200 秒超时；
- O2 构建在 QB 上要 21 分钟，-Os 要 19 分 49 秒，只比上限少 11 秒，所以 -Os 也可能超时；
- 失败时对这个包单独重编，或者重新提交 QB 即可。

英文分析报告（可以直接发给总部）在 LLVM 线仓库：`tizen-lite-llvm-kernel/reports/native-home_QB_build_failure_analysis.md`。

## 4. 上板测试规则（和之前一样）

- 都在 .13（X24UL）同一块板上测，不同板子之间的数据不直接比；
- 刷完镜像先等稳定；断网，信号源切到空的 HDMI；
- 每次取内存数据前先执行 `echo 3 > /proc/sys/vm/drop_caches`；
- 每个镜像要 3 次有效启动；
- 外部原因导致的无效测试不计次数。

## 5. 边界

- 只做 TEST-ONLY shelve，不 submit，一个包路径只能有一个 shelve。build.conf 不能 shelve。
- 修改 OBS 要先经过用户同意。
- 产品源码和含产品代码的脚本不能传到 GitHub。
- 改动的代码必须同时能用 GCC 和 clang 编过。
- 如果需要改内核 vdlinux 或那 29 个模块的代码，在 14600285、14604439 或对应的模块 shelve 基础上做自己的 shelve，并告诉 LLVM 线。LLVM 线的 O2 和 MLGO 镜像正在用 14604996、14605003、14605669 这三个 shelve，不要去改它们。
- 给总部的内容用英文，只写验证过的数据。不能出现：仓库名和路径、本地或服务器路径、板子 IP、工具或 agent 名、内部文件名和任务编号。
