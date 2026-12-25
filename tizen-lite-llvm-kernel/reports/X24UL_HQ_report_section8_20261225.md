## 8. LLVM toolchain line: LLVM-built kernel on X24UL

### 8.1 Goal and status
- Goal: X24UL images whose kernel and all external kernel modules are built with LLVM (clang 22.1.8 + LLD, MLGO) on base tizen-10.1-base-standard_20261223.5, with everything else identical to the GCC images of sections 1–7.
- LLVM-kernel manifests = the HQ reference manifest of the same line + our kernel shelve 14600285 + 29 module shelves (vd_memps 14600291 is already in the common fix set). Nothing else differs: no depot line removed, package list unchanged.

| Image | Manifest base | Depot lines | md5 (depot lines) | md5 (file) | QB |
|---|---|---|---|---|---|
| O2 line, LLVM kernel (-O2) | O2 reference (2235 depot lines) | 2265 | 7d4b53d6ab3a25e7e374031c9dffe76f | b74b4b4b995880b3d8d5d93c4d5b93f7 | submitted 12-25, result pending |
| -Os line, LLVM kernel (-O2) | -Os (2243 depot lines) | 2273 | cc5b403f78f45fc67c7f648f8cc12aae | 8a16e61d82d2604ed2d400658410b4e7 | submitted 12-25, result pending |

- Board: not measured on X24UL yet; scheduled after the O2 reference (section 9). KantSU2e LLVM-kernel measurements: 8.6.

### 8.2 Kernel build
- Base: vdlinux `//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSARCH/Sysarch/bsp/vdlinux/...@14571061`; shelve **14600285** (TEST-ONLY, 28 files).
- Toolchain: clang 22.1.8 and LLD 22.1.8 from the base (llvm 22.1.8, accel clang). Verified in a local build of the shelve: compiler of the kernel objects is clang 22.1.8, `CONFIG_LD_IS_LLD=y`, `CONFIG_CC_IS_CLANG=y`; the installed tztv-kernel-devel builds external modules with `LLVM=1`, so every module of the image is built with the same clang.
- MLGO: `CONFIG_MLGO`, `CONFIG_MLGO_INLINER`, `CONFIG_MLGO_REGALLOC` (=y in the X24UL debug/perf/release defconfigs). The Makefile adds `-mllvm -enable-ml-inliner=release` / `-mllvm -regalloc-enable-advisor=release`; the Kconfig options depend on `cc-option`, so they switch off by themselves if the compiler has no model. Optimisation level unchanged: `CONFIG_CC_OPTIMIZE_FOR_PERFORMANCE` (-O2).
- What the shelve changes, and why:

| Change | Why |
|---|---|
| Port of the KantSU2e LLVM-kernel set (clang/LLD build of the kernel, MLGO Kconfig + flags) | Build the X24UL kernel with LLVM like-for-like with KantSU2e |
| Discard `.ARM.exidx*` / `.ARM.extab*` in modules (module linker script) | Unwind tables in modules are not used (frame-pointer unwinder); saves module memory (8.6) |
| drivers/soc/mediatek mtk-pm.c (3) and mtktv-cpufreq.c (2) sysfs show functions: `snprintf` → `sysfs_emit` | clang `-Wformat-truncation` errors; also a real bug in GCC builds: the output buffer was too small, so a NUL byte replaced the newline and the returned length counted it |

- Kernel identification: the X24UL product kernel reports `clang version 20.0.0git ... GNU ld (GNU Binutils) 2.43` (HQ clang 20 + GNU ld). Our LLVM kernel reports `clang version 22.1.8, LLD 22.1.8` on KantSU2e; on X24UL: unverified (board not run yet).
- Module vermagic of our kernel: `<variant> SMP preempt mod_unload ARMv7 p2v8` (verified in the local build); 0 of 266 modules in tztv-kernel-perf carry `.ARM.exidx`.
- MemTotal / System RAM vs the product kernel: X24UL unverified. KantSU2e (equivalent kernel shelve set): System RAM range identical, MemTotal +316 kB (8.6).

### 8.3 Module fix list (29 shelves, all TEST-ONLY)
Base = the package CL of the X24UL QB manifest (unchanged). "Behaviour" = whether the GCC build of the package changes behaviour (8.5).

| Package | Shelve | Problem fixed | Behaviour |
|---|---|---|---|
| SZDrv_core | 14600226 | clang: stack frame > limit (1168 B) → `noinline_for_stack` on 3 helpers; exhaustive else in szdrv_log | no (performance only) |
| dlog-tv | 14600227 | zero-length arrays → flexible array members; `(void)` prototype | no |
| modules-bt | 14600228 | spec no longer forces gcc for the modules; btusb clang errors (const casts, unused result, uninitialised value) | no (GCC code identical) |
| smart-deadlock-module | 14600229 | clang build fixes | no (GCC code identical) |
| trustzone-drivers | 14600230 | `-std=gnu99` removed; variable set but unused | no |
| tztv-adnc | 14600231 | clang build fixes | no (GCC code identical) |
| tztv-audio-amp | 14600232 | clang warnings (-Werror) | no (GCC code identical) |
| tztv-frc-tcon | 14600233 | clang warnings (-Werror) | no (GCC code identical) |
| tztv-hdmi-sw | 14600234 | self-assignments removed; frame > limit → `noinline_for_stack`; uninitialised values; prototypes; invalid UTF-8 bytes in debug printk strings | yes, minor (8.4) |
| tztv-jackident | 14600235 | clang build fixes | no (GCC code identical) |
| tztv-micom | 14600237 | clang build fixes | no (GCC code identical) |
| tztv-tuner | 14600239 | self-assignments; frames > limit (config-info structs → kmalloc, I2C buffer 1000 → sizeof(writeBuffer)+4); uninitialised return values | yes (8.4) |
| wifi-driver-rtl8852du | 14600240 | implicit fall-through; zero-length arrays; `-Wno-old-style-declaration` via `cc-disable-warning` (clang has no such option); frame > limit → `noinline_for_stack` | no (performance only) |
| wifi-drivers-RTK | 14600243 | `#elseif` → `#elif` | no (GCC code identical) |
| sim-module | 14600278 | nested functions moved to file scope; `fname[1000]` → `[256]` with 7 snprintf; format-security in the SIM_FTRACE/SIM_LOG macros (trace text unchanged); header-guard typo | no |
| tztv-ethernet-switch | 14600279 | values returned unset for unknown inputs; misleading indentation (whitespace only) | yes, minor (8.4) |
| vd_kernel-interfaces | 14600290 | clang fix in the exported header | no |
| wifi-drivers-MTK | 14600293 | OID handler casts typed; scan request frame → heap; always-true condition in mt7921 auth.c; 6 GHz branch in mt7921 rlm_domain; fall-through; parentheses | yes (8.4) |
| mdp_alsa_mtk | 14600449 | clang warnings (-Werror) | no (GCC code identical) |
| mdp_demod_mtk | 14600450 | clang errors (macro token split, missing parenthesis) | no (GCC code identical) |
| mdp_drm_mtk | 14600451 | always-true condition; typed IPI callback; header-guard typo; fall-through; self-assignment | yes (8.4) |
| mdp_hdcp_mtk | 14600452 | clang warnings (-Werror) | no (GCC code identical) |
| mdp_logo_mtk | 14600453 | clang warnings (-Werror) | no (GCC code identical); data issue reported (8.7) |
| mdp_misc_mtk | 14600454 | clang warnings (-Werror) | no (GCC code identical) |
| mdp_pq_mtk | 14600455 | clang warnings (-Werror) | no (GCC code identical) |
| mdp_tsd_mtk | 14600456 | clang warnings (-Werror) | no (GCC code identical) |
| ms_klog_mtk | 14600457 | clang warning (-Werror) | no (GCC code identical) |
| wifi-drivers-LIC | 14600459 | OID handler table typed (union, no function-pointer casts); redundant trailing `-Wall` removed (GCC warning set identical) | no (GCC code identical) |
| mdp_core_mtk | 14601030 | utopia kbuild used the toolchain gcc with clang kernel flags → `LLVM=1 CC=clang` only when the kernel is clang-built; macros splitting statement blocks; SEMOpen/AVDOpen given their real FUtopiaOpen type; ISRs typed as InterruptCb; header guard; prototypes; extra parentheses; self-assignments; frames > module limit → heap (2); pre_init redundant `-Wall` | yes, minor (8.4) |

### 8.4 Intended behaviour changes in the modules (for the owners)

| Package | File / function | Change | Reason |
|---|---|---|---|
| mdp_drm_mtk | mdp_drm_crtc.c `crtc_set_prop` (line 956, `IGNORE_REGISTERED_FUNC_CHECK`) | `(type != A) \|\| (type != B) \|\| (type != C)` → `&&` | The `\|\|` form is always true; with `&&` the three listed types skip the block, as the code intends. Please confirm. |
| wifi-drivers-MTK (mt7921) | mgmt/auth.c (CFG_SUPPORT_SUPPLICANT_SME) | `eAuthAssocSent >= AA_SENT_AUTH1 \|\| <= AA_SENT_AUTH4` → `&&` | Always true before; now `saaFsmRunEventRxAuth` runs only in the AUTH1–AUTH4 states. |
| wifi-drivers-MTK (mt7921) | mgmt/rlm_domain.c, 6 GHz branch (CFG_SUPPORT_WIFI_6G) | the 6 GHz branch called `rlmDomainGetActiveChannelCount(KAL_BAND_2GHZ)`; the band argument is corrected | Counted 2.4 GHz channels for 6 GHz. Exact new line: see the shelve (not re-checked here). |
| tztv-tuner | R842/drv_tuner_R842.c `DRV_TUNER_R842_Init` / `_Wakeup` | `ret` initialised: `R842_Success` (already initialised) / `R842_Fail` (not initialised) | One path returned an uninitialised value. |
| tztv-hdmi-sw | inv479x.c `inv479x_debug` (cases 23, 35–39): `val = 0`; ext_switch_ps196.c: `pFile = NULL`; NT68409.c debug printk strings | variables initialised; invalid UTF-8 bytes in debug strings replaced | Uninitialised values on some paths; log text only for the strings. |
| tztv-ethernet-switch | rtl8304mb `rtl8309n_qos_priSrcEnable_get` | the unknown-input path no longer returns an unset value (exact change: see the shelve) | Returned an unset value. |
| mdp_core_mtk | ms_sub_task.c `msSub_dump_input_read` (640-byte buffer); mdp_dip_utility.c `ms_dip_SetDIPWin` (`XC_ApiStatus`) | stack → kmalloc/kvmalloc, freed on every return | clang frame above the module's own `-Wframe-larger-than=768`. New path: allocation failure returns `-ENOMEM` / `MSDIP_E_APIDIP_RET_FAIL`. |
| wifi-drivers-MTK (mt7668) | mgmt/scan_fsm.c `scnSendScanReqV2` (`CMD_SCAN_REQ_V2`, 1032-byte frame) | stack → `kalMemAlloc`, as mt7921 does | New path: allocation failure logs an error and returns. |
| tztv-tuner | Si2164B / Si2151 `SiLabs_API_Config_Infos` | config structs → kmalloc | Frame above limit. Failure handling: see shelve (unverified here). |
| mdp_core_mtk | utopia TSP `OSAL_TSP_IntAttach` | typed `InterruptCb` entry calls the stored `void(void)` ISR | One extra call per TSP interrupt; same behaviour. |
| performance only | rtl8852du dbg_cmd.c `fw_log_*`, SZDrv_core szdrv_meta.c (3 functions), hdmi-sw `s_rx_nvr_edid_get` | `noinline_for_stack` | Keeps the frame of the caller below the limit; these functions are no longer inlined. |
| performance only | dlog-tv debug variant `vlog_write_internal`, `zbuffer_read` | GCC adds a stack canary | Side effect of the flexible array members; perf/release variants unchanged. |

### 8.5 GCC compatibility of the module shelves
- Method: every package with a shelve was built twice with the product GCC kernel (tztv-kernel-devel `CONFIG_CC_IS_GCC=y`, Tizen GCC 14.2.0) on base 20261223.5, X24UL build.conf @14565651: A = pristine sources (base revision of every shelved file), B = shelved content (checked byte-wise against the shelve). Compared: build result, GCC warnings, `.ko` machine code (executable sections + relocations; differences that are only layout or label renumbering are separated from real code changes).
- Result: 33 packages (the 29 shelves; vd_memps is in the fix set, the kernel is not used by GCC images). A and B build 33/33. New GCC warnings in B: 0 (mdp_logo_mtk: 4 → 0). B is identical to the shelve content for all 18 earlier shelves.
- Code: identical in 17 packages (modules-bt, smart-deadlock-module, tztv-adnc, tztv-audio-amp, tztv-frc-tcon, tztv-jackident, tztv-micom, wifi-drivers-RTK, mdp_alsa/demod/hdcp/logo/misc/pq/tsd_mtk, ms_klog_mtk, wifi-drivers-LIC; vd_kernel-interfaces ships no module). Every other difference is explained by the shelved change: the behaviour changes of 8.4, the heap buffers, `noinline_for_stack`, the typed callbacks, the sim macro (`__trace_bputs` → `__trace_bprintk`, ~100 functions), and in mdp_drm 16 functions with only string-label renumbering.
- The core-tv clang switch is not active on GCC images (it requires `CONFIG_CC_IS_CLANG=y`); utopia code identical under GCC.

### 8.6 KantSU2e LLVM-kernel measurements (12-24): four images

| # | Image | Kernel | Modules | User space | Base | Board |
|---|---|---|---|---|---|---|
| ① | GCC -Os 20261224.2 | product (HQ clang 20 + GNU ld) | GCC 14.2 | GCC -Os (build.conf @14518614) | 20261216.5 | A |
| ② | GCC O2 20261224.1 | product (HQ clang 20 + GNU ld) | GCC 14.2 | GCC O2 (build.conf @14404267) | 20261216.5 | B |
| ③ | LLVM kernel, like-for-like 20261224.4 | clang 22.1.8 + LLD, MLGO | clang 22.1.8, with unwind tables | GCC -Os (build.conf @14518614) | 20261221.2 | B |
| ④ | LLVM kernel, recommended 20261224.3 | clang 22.1.8 + LLD, MLGO | clang 22.1.8, unwind tables discarded | GCC -Os (build.conf @14518614) | 20261221.2 | A |

- Procedure: 3 valid warm-reboot boots per image; TV source fixed to HDMI1 (no signal) in every boot; network isolated during measurement; idle memory at 600–900 s (5 samples, each after `drop_caches`), systemd finish, CoreMark / Dhrystone / Whetstone ×3 and kernel micro-benchmarks ×5 per boot. Valid boots: ① 3/3, ② 3/4, ③ 3/4, ④ 3/5 (each invalid attempt is documented with its reason).
- Pairs on the same board: ① vs ④ (board A, user space identical in build options) and ② vs ③ (board B; this pair also changes user space O2 → -Os). The two boards are not compared directly. Each pair also differs in base and in 19–23 system-app versions.
- Medians of the 3 boots per image. For the benchmarks the 3-boot ranges of the two images of a pair overlap in every row except CoreMark on board B (② 3,866–4,094, ③ 4,106–4,257).

| Item | ① | ④ | ④ − ① | ② | ③ | ③ − ② |
|---|---:|---:|---:|---:|---:|---:|
| MemTotal (kB) | 807,608 | 807,924 | +316 | 807,608 | 807,924 | +316 |
| Loaded modules, lsmod total (B) | 24,764,416 (74) | 24,707,072 (74) | −57,344 | 23,408,640 (79) | 23,777,280 (79) | +368,640 |
| Kernel Slab + KernelStack + PageTables + Percpu (KiB) | — | — | −444 | — | — | +772 |
| MemAvailable at idle (KiB) | 420,124 | 424,392 | +4,268 | 340,504 | 352,644 | +12,140 |
| Idle Mem Used (KiB) | 495,412 | 486,932 | −8,480 | 566,828 | 546,228 | −20,600 |
| systemd finish (s) | 109.165 | 109.960 | +0.795 | 118.139 | 132.224 | +14.085 |
| CoreMark (iter/s) | 3,979.5 | 4,023.9 | +1.1 % | 4,068.9 | 4,181.0 | +2.8 % |
| Dhrystone (/s) | 4,832,557 | 4,738,721 | −1.9 % | 4,815,729 | 4,824,128 | +0.2 % |
| Whetstone (MWIPS) | 2,171.9 | 2,187.5 | +0.7 % | 2,148.8 | 2,212.5 | +3.0 % |
| getpid (ns) | 212.5 | 221.6 | +4.3 % | 210.6 | 225.3 | +7.0 % |
| pipe switch (µs) | 8.88 | 9.57 | +7.8 % | 8.72 | 11.28 | +29.4 % |
| fork + exit + wait (µs) | 276.0 | 276.5 | +0.2 % | 259.1 | 284.5 | +9.8 % |
| page faults (/s) | 201,964 | 181,729 | −10.0 % | 194,847 | 183,141 | −6.0 % |
| file read (MB/s) | 1,113 | 1,141 | +2.5 % | 1,169 | 1,167 | −0.2 % |

- Kernel `Memory:` line (same on both boards): product kernel code 8505K, rwdata 668K, rodata 1604K, init 404K, bss 1802K, reserved 21292K; LLVM kernel code 8152K, rwdata 665K, rodata 1644K, init 388K, bss 1801K, reserved 20960K → image 333 kB smaller, MemTotal +316 kB. System RAM range identical.
- ③ vs ④ (module unwind tables, board-independent): over the 72 modules loaded on both, ④ uses 225,280 B less; ③'s modules carry 249,632 B of `.ARM.exidx`.
- Reading:
  - Verified kernel effects: +316 kB MemTotal; LLVM modules without unwind tables are 57 KB smaller than the GCC modules (①→④), with unwind tables 360 KB larger (②→③).
  - Benchmarks: user-space benchmarks within ±3 % (only CoreMark on board B is separated, +2.8 % for ③); kernel micro-benchmark medians are 0–29 % worse, but the pooled per-run ranges overlap in all 8 cases, so no significant difference is shown.
  - Not attributable to the kernel (unverified): the idle Mem Used drop comes mostly from user-space PSS of apps with the same version in both images (runtime state), plus app-version differences, and for ②→③ also the O2 → -Os user-space change.
  - Boot time: systemd finish +0.8 s (①→④) and +14.1 s (②→③, where `system-delayed-target-done.service` is +14.6 s); the cause is unverified.
  - The X24UL images of this report differ only by our shelves, so the X24UL comparison is the clean one.

### 8.7 Requests to HQ teams (LLVM line)

| Owner | Item | Request |
|---|---|---|
| MediaTek (mdp_drm_mtk) | `crtc_set_prop` line 956 always-true condition | Confirm `&&` (8.4) |
| MediaTek (mdp_core_mtk, utopia) | `mhal_sc.c` crop checks `u16XSize != 0 \|\| u16XSize < 0x3fff` (and Y) are always true | Confirm the intended condition; we keep the current behaviour |
| MediaTek (mdp_core_mtk, utopia) | utopia kbuild uses the toolchain gcc with the kernel's clang flags | Select the compiler from the kernel config in the utopia build (we pass `LLVM=1 CC=clang` only for clang kernels) |
| MediaTek (mdp_core_mtk, utopia) | XC_EX callbacks (`SC_EX_InterruptCb` vs `SC_InterruptCb`, mux callback) and DIP `ms_dip_InterruptCbk` (int vs `InterruptNum`) are cast between different function types | Align the API types; our shelve keeps the casts (via `void *`) |
| MediaTek (mdp_core_mtk) | `ms_dip_SetDIPWin`: `memset(p, 0, sizeof(sizeof(T)))` clears only 4 bytes of two kvmalloc'd structs | Fix to `sizeof(T)`; we keep the current behaviour |
| MediaTek (mdp_core_mtk, utopia) | `mtk_dp_hal.c` `div` uninitialised on one path; we restored the commented-out else-if/else | Confirm |
| MediaTek (mdp_logo_mtk) | demura table values exceed `MS_U8` and are truncated by both compilers | Confirm the intended values; we keep the truncated values |
| MediaTek (wifi mt7921) | auth.c always-true condition; rlm_domain 6 GHz channel count | Confirm (8.4) |
| Tuner owner (tztv-tuner) | R842 Init/Wakeup returned uninitialised values | Confirm the chosen return values |
| vd_memps owner | bpftool in the image needs libLLVM, which base 20261223.5 does not ship; irq_storm is skipped | Build bpftool without the libLLVM dependency |
| Kernel owner (vdlinux) | module unwind-table discard, MLGO, `sysfs_emit` in mtk-pm.c / mtktv-cpufreq.c | Review shelve 14600285 for the product branch |

### 8.8 Next steps
1. QB results of the O2-line and -Os-line LLVM-kernel images; fix any failed package.
2. X24UL board measurements in the order of section 9, same procedure and kit as the O2 reference.
3. LLVM kernel built with -Os (`CONFIG_CC_OPTIMIZE_FOR_SIZE`, -Os line only): local build of the kernel and all module packages, then a separate QB.
4. Owner confirmations of 8.4 / 8.7; update the shelves accordingly.


---

## 8. LLVM 工具链线：X24UL 上用 LLVM 编译的内核

### 8.1 目标与现状
- 目标：在 base tizen-10.1-base-standard_20261223.5 上，用 LLVM（clang 22.1.8 + LLD，MLGO）编译 X24UL 的内核和所有外部内核模块，其余内容与第 1–7 节的 GCC 镜像完全相同。
- LLVM 内核清单 = 同一条线的总部参考清单 + 我们的内核 shelve 14600285 + 29 个模块 shelve（vd_memps 14600291 已在公共修改集中）。除此之外没有任何差别：没有删除 depot 行，包列表不变。

| 镜像 | 清单基础 | depot 行数 | md5（depot 行） | md5（文件） | QB |
|---|---|---|---|---|---|
| O2 线，LLVM 内核（-O2） | O2 参考（2235 行） | 2265 | 7d4b53d6ab3a25e7e374031c9dffe76f | b74b4b4b995880b3d8d5d93c4d5b93f7 | 12-25 已提交，结果待出 |
| -Os 线，LLVM 内核（-O2） | -Os（2243 行） | 2273 | cc5b403f78f45fc67c7f648f8cc12aae | 8a16e61d82d2604ed2d400658410b4e7 | 12-25 已提交，结果待出 |

- 板子：X24UL 上还没有测，排在 O2 参考之后（见第 9 节）。KantSU2e 上 LLVM 内核的测量结果见 8.6。

### 8.2 内核构建
- 基础：vdlinux `//TIZEN/[MP_T101_2027_TRUNK]/[Trunk_2027_MP_Prj]/[INT]/PRODUCT_2027/SYSARCH/Sysarch/bsp/vdlinux/...@14571061`；shelve **14600285**（TEST-ONLY，28 个文件）。
- 工具链：base 自带的 clang 22.1.8 和 LLD 22.1.8（llvm 22.1.8，accel clang）。本地编译该 shelve 已验证：内核目标文件的编译器是 clang 22.1.8，`CONFIG_LD_IS_LLD=y`，`CONFIG_CC_IS_CLANG=y`；安装的 tztv-kernel-devel 用 `LLVM=1` 编译外部模块，所以镜像里所有模块都用同一个 clang 编译。
- MLGO：`CONFIG_MLGO`、`CONFIG_MLGO_INLINER`、`CONFIG_MLGO_REGALLOC`（X24UL 的 debug/perf/release defconfig 中为 y）。Makefile 加上 `-mllvm -enable-ml-inliner=release` / `-mllvm -regalloc-enable-advisor=release`；这些 Kconfig 选项依赖 `cc-option`，编译器没有模型时会自动关闭。优化级别不变：`CONFIG_CC_OPTIMIZE_FOR_PERFORMANCE`（-O2）。
- shelve 改了什么、为什么：

| 修改 | 原因 |
|---|---|
| 移植 KantSU2e 的 LLVM 内核修改集（用 clang/LLD 编译内核，MLGO 的 Kconfig 和编译选项） | 与 KantSU2e 一致地用 LLVM 编译 X24UL 内核 |
| 模块里丢弃 `.ARM.exidx*` / `.ARM.extab*`（模块链接脚本） | 模块里的展开表用不到（用的是帧指针展开）；节省模块内存（见 8.6） |
| drivers/soc/mediatek 的 mtk-pm.c（3 处）和 mtktv-cpufreq.c（2 处）sysfs show 函数：`snprintf` → `sysfs_emit` | clang 报 `-Wformat-truncation` 错误；在 GCC 编译中也是真实 bug：输出缓冲区太小，换行符被 NUL 字节替代，返回的长度还把它算了进去 |

- 内核标识：X24UL 产品内核显示 `clang version 20.0.0git ... GNU ld (GNU Binutils) 2.43`（总部的 clang 20 + GNU ld）。我们的 LLVM 内核在 KantSU2e 上显示 `clang version 22.1.8, LLD 22.1.8`；在 X24UL 上：未验证（还没上板）。
- 我们内核的模块 vermagic：`<variant> SMP preempt mod_unload ARMv7 p2v8`（本地构建已验证）；tztv-kernel-perf 的 266 个模块中带 `.ARM.exidx` 的为 0。
- 与产品内核相比的 MemTotal / System RAM：X24UL 未验证。KantSU2e（对应的内核 shelve）：System RAM 范围完全相同，MemTotal +316 kB（见 8.6）。

### 8.3 模块修改清单（29 个 shelve，全部 TEST-ONLY）
基础 = X24UL QB 清单里该包的 CL（不变）。"行为"= 该包的 GCC 构建行为是否改变（见 8.5）。

| 包 | Shelve | 修复的问题 | 行为 |
|---|---|---|---|
| SZDrv_core | 14600226 | clang：栈帧超限（1168 B）→ 3 个辅助函数加 `noinline_for_stack`；szdrv_log 中补全 else | 无（仅性能） |
| dlog-tv | 14600227 | 零长度数组 → 柔性数组成员；`(void)` 原型 | 无 |
| modules-bt | 14600228 | spec 不再强制模块用 gcc；btusb 的 clang 错误（const 强转、未使用的返回值、未初始化的值） | 无（GCC 代码一致） |
| smart-deadlock-module | 14600229 | clang 编译修复 | 无（GCC 代码一致） |
| trustzone-drivers | 14600230 | 去掉 `-std=gnu99`；赋值后未使用的变量 | 无 |
| tztv-adnc | 14600231 | clang 编译修复 | 无（GCC 代码一致） |
| tztv-audio-amp | 14600232 | clang 警告（-Werror） | 无（GCC 代码一致） |
| tztv-frc-tcon | 14600233 | clang 警告（-Werror） | 无（GCC 代码一致） |
| tztv-hdmi-sw | 14600234 | 去掉自赋值；栈帧超限 → `noinline_for_stack`；未初始化的值；原型；调试 printk 字符串里的非法 UTF-8 字节 | 有，较小（见 8.4） |
| tztv-jackident | 14600235 | clang 编译修复 | 无（GCC 代码一致） |
| tztv-micom | 14600237 | clang 编译修复 | 无（GCC 代码一致） |
| tztv-tuner | 14600239 | 自赋值；栈帧超限（配置信息结构 → kmalloc，I2C 缓冲区 1000 → sizeof(writeBuffer)+4）；未初始化的返回值 | 有（见 8.4） |
| wifi-driver-rtl8852du | 14600240 | 隐式 fall-through；零长度数组；`-Wno-old-style-declaration` 改用 `cc-disable-warning`（clang 没有这个选项）；栈帧超限 → `noinline_for_stack` | 无（仅性能） |
| wifi-drivers-RTK | 14600243 | `#elseif` → `#elif` | 无（GCC 代码一致） |
| sim-module | 14600278 | 嵌套函数移到文件作用域；`fname[1000]` → `[256]`，7 处 snprintf；SIM_FTRACE/SIM_LOG 宏的 format-security（跟踪文本不变）；头文件保护宏拼写错误 | 无 |
| tztv-ethernet-switch | 14600279 | 未知输入时返回未赋值的值；误导性缩进（只改空白） | 有，较小（见 8.4） |
| vd_kernel-interfaces | 14600290 | 导出头文件的 clang 修复 | 无 |
| wifi-drivers-MTK | 14600293 | OID 处理函数改为正确类型；扫描请求的大栈帧 → 堆；mt7921 auth.c 永远为真的条件；mt7921 rlm_domain 的 6 GHz 分支；fall-through；括号 | 有（见 8.4） |
| mdp_alsa_mtk | 14600449 | clang 警告（-Werror） | 无（GCC 代码一致） |
| mdp_demod_mtk | 14600450 | clang 错误（宏拆分了记号、缺括号） | 无（GCC 代码一致） |
| mdp_drm_mtk | 14600451 | 永远为真的条件；带类型的 IPI 回调；头文件保护宏拼写错误；fall-through；自赋值 | 有（见 8.4） |
| mdp_hdcp_mtk | 14600452 | clang 警告（-Werror） | 无（GCC 代码一致） |
| mdp_logo_mtk | 14600453 | clang 警告（-Werror） | 无（GCC 代码一致）；数据问题已报告（见 8.7） |
| mdp_misc_mtk | 14600454 | clang 警告（-Werror） | 无（GCC 代码一致） |
| mdp_pq_mtk | 14600455 | clang 警告（-Werror） | 无（GCC 代码一致） |
| mdp_tsd_mtk | 14600456 | clang 警告（-Werror） | 无（GCC 代码一致） |
| ms_klog_mtk | 14600457 | clang 警告（-Werror） | 无（GCC 代码一致） |
| wifi-drivers-LIC | 14600459 | OID 处理函数表改为正确类型（union，不再强转函数指针）；去掉多余的尾部 `-Wall`（GCC 警告设置完全相同） | 无（GCC 代码一致） |
| mdp_core_mtk | 14601030 | utopia 的 kbuild 用工具链 gcc 配 clang 内核的编译选项 → 仅当内核由 clang 编译时传 `LLVM=1 CC=clang`；拆分语句块的宏；SEMOpen/AVDOpen 改为真实的 FUtopiaOpen 类型；中断处理函数改为 InterruptCb 类型；头文件保护宏；原型；多余括号；自赋值；超过模块栈帧上限 → 堆（2 处）；pre_init 多余的 `-Wall` | 有，较小（见 8.4） |

### 8.4 模块中有意的行为修改（供各 owner 确认）

| 包 | 文件 / 函数 | 修改 | 原因 |
|---|---|---|---|
| mdp_drm_mtk | mdp_drm_crtc.c `crtc_set_prop`（第 956 行，`IGNORE_REGISTERED_FUNC_CHECK`） | `(type != A) \|\| (type != B) \|\| (type != C)` → `&&` | `\|\|` 写法永远为真；改成 `&&` 后，列出的三种类型跳过这段代码，符合代码本意。请确认。 |
| wifi-drivers-MTK（mt7921） | mgmt/auth.c（CFG_SUPPORT_SUPPLICANT_SME） | `eAuthAssocSent >= AA_SENT_AUTH1 \|\| <= AA_SENT_AUTH4` → `&&` | 原来永远为真；现在只在 AUTH1–AUTH4 状态下调用 `saaFsmRunEventRxAuth`。 |
| wifi-drivers-MTK（mt7921） | mgmt/rlm_domain.c，6 GHz 分支（CFG_SUPPORT_WIFI_6G） | 6 GHz 分支调用的是 `rlmDomainGetActiveChannelCount(KAL_BAND_2GHZ)`；改正了频段参数 | 原来 6 GHz 统计的是 2.4 GHz 的信道数。改后的具体写法：见 shelve（本次未逐行复核）。 |
| tztv-tuner | R842/drv_tuner_R842.c `DRV_TUNER_R842_Init` / `_Wakeup` | `ret` 赋初值：`R842_Success`（已初始化）/ `R842_Fail`（未初始化） | 有一条路径返回未初始化的值。 |
| tztv-hdmi-sw | inv479x.c `inv479x_debug`（case 23、35–39）：`val = 0`；ext_switch_ps196.c：`pFile = NULL`；NT68409.c 的调试 printk 字符串 | 变量赋初值；替换调试字符串里的非法 UTF-8 字节 | 某些路径上值未初始化；字符串只影响日志文本。 |
| tztv-ethernet-switch | rtl8304mb `rtl8309n_qos_priSrcEnable_get` | 未知输入的路径不再返回未赋值的值（具体修改见 shelve） | 原来返回未赋值的值。 |
| mdp_core_mtk | ms_sub_task.c `msSub_dump_input_read`（640 字节缓冲区）；mdp_dip_utility.c `ms_dip_SetDIPWin`（`XC_ApiStatus`） | 栈 → kmalloc/kvmalloc，每个返回点都释放 | clang 下栈帧超过模块自己设的 `-Wframe-larger-than=768`。新增路径：申请失败时返回 `-ENOMEM` / `MSDIP_E_APIDIP_RET_FAIL`。 |
| wifi-drivers-MTK（mt7668） | mgmt/scan_fsm.c `scnSendScanReqV2`（`CMD_SCAN_REQ_V2`，1032 字节栈帧） | 栈 → `kalMemAlloc`，与 mt7921 的做法一致 | 新增路径：申请失败时打印错误并返回。 |
| tztv-tuner | Si2164B / Si2151 `SiLabs_API_Config_Infos` | 配置结构 → kmalloc | 栈帧超限。失败处理：见 shelve（本次未验证）。 |
| mdp_core_mtk | utopia TSP `OSAL_TSP_IntAttach` | 带类型的 `InterruptCb` 入口函数调用保存的 `void(void)` 中断处理函数 | 每次 TSP 中断多一次函数调用；行为不变。 |
| 仅影响性能 | rtl8852du dbg_cmd.c `fw_log_*`、SZDrv_core szdrv_meta.c（3 个函数）、hdmi-sw `s_rx_nvr_edid_get` | `noinline_for_stack` | 让调用者的栈帧低于上限；这些函数不再被内联。 |
| 仅影响性能 | dlog-tv debug 版 `vlog_write_internal`、`zbuffer_read` | GCC 加了栈保护检查 | 柔性数组成员带来的副作用；perf/release 版不变。 |

### 8.5 模块 shelve 的 GCC 兼容性
- 方法：每个有 shelve 的包都用产品 GCC 内核（tztv-kernel-devel `CONFIG_CC_IS_GCC=y`，Tizen GCC 14.2.0）在 base 20261223.5、X24UL build.conf @14565651 上编译两遍：A = 原始代码（每个 shelve 文件的基础版本），B = shelve 内容（与 shelve 逐字节核对）。对比：编译结果、GCC 警告、`.ko` 机器码（可执行段 + 重定位；只是布局或标号重新编号的差异与真正的代码变化分开统计）。
- 结果：33 个包（29 个 shelve；vd_memps 在修改集中，GCC 镜像不用这个内核）。A 和 B 都是 33/33 编过。B 中新增的 GCC 警告：0（mdp_logo_mtk：4 → 0）。早期 18 个 shelve 的 B 与 shelve 内容全部一致。
- 代码：17 个包完全一致（modules-bt、smart-deadlock-module、tztv-adnc、tztv-audio-amp、tztv-frc-tcon、tztv-jackident、tztv-micom、wifi-drivers-RTK、mdp_alsa/demod/hdcp/logo/misc/pq/tsd_mtk、ms_klog_mtk、wifi-drivers-LIC；vd_kernel-interfaces 不含模块）。其余所有差异都能由 shelve 的修改解释：8.4 的行为修改、改到堆上的缓冲区、`noinline_for_stack`、带类型的回调、sim 的宏（`__trace_bputs` → `__trace_bprintk`，约 100 个函数），以及 mdp_drm 中 16 个只是字符串标号重新编号的函数。
- core-tv 的 clang 开关在 GCC 镜像上不生效（需要 `CONFIG_CC_IS_CLANG=y`）；GCC 下 utopia 代码完全一致。

### 8.6 KantSU2e 上 LLVM 内核的测量结果（12-24）：四个镜像

| # | 镜像 | 内核 | 模块 | 用户态 | Base | 板子 |
|---|---|---|---|---|---|---|
| ① | GCC -Os 20261224.2 | 产品内核（总部 clang 20 + GNU ld） | GCC 14.2 | GCC -Os（build.conf @14518614） | 20261216.5 | A |
| ② | GCC O2 20261224.1 | 产品内核（总部 clang 20 + GNU ld） | GCC 14.2 | GCC O2（build.conf @14404267） | 20261216.5 | B |
| ③ | LLVM 内核，同等配置版 20261224.4 | clang 22.1.8 + LLD，MLGO | clang 22.1.8，带展开表 | GCC -Os（build.conf @14518614） | 20261221.2 | B |
| ④ | LLVM 内核，推荐版 20261224.3 | clang 22.1.8 + LLD，MLGO | clang 22.1.8，去掉展开表 | GCC -Os（build.conf @14518614） | 20261221.2 | A |

- 方法：每个镜像 3 次有效的热重启开机；每次开机都把信号源固定为 HDMI1（无信号）；测量期间隔离网络；600–900 秒的空闲内存（共 5 次采样，每次先 `drop_caches`）、systemd 完成时间，每次开机 CoreMark / Dhrystone / Whetstone 各 3 次、内核微基准各 5 次。有效开机：① 3/3，② 3/4，③ 3/4，④ 3/5（每次无效的开机及其原因都有记录）。
- 同一块板子上的对比：① 对 ④（板子 A，用户态编译选项相同）和 ② 对 ③（板子 B；这一对的用户态同时从 O2 变成了 -Os）。两块板子之间不直接比较。每一对之间 base 也不同，还有 19–23 个系统应用版本不同。
- 表中为每个镜像 3 次开机的中位数。跑分各行里，同一对两个镜像的 3 次开机范围都有重叠，只有板子 B 的 CoreMark 例外（② 3,866–4,094，③ 4,106–4,257）。

| 项目 | ① | ④ | ④ − ① | ② | ③ | ③ − ② |
|---|---:|---:|---:|---:|---:|---:|
| MemTotal（kB） | 807,608 | 807,924 | +316 | 807,608 | 807,924 | +316 |
| 已加载模块，lsmod 合计（B） | 24,764,416（74） | 24,707,072（74） | −57,344 | 23,408,640（79） | 23,777,280（79） | +368,640 |
| 内核 Slab + KernelStack + PageTables + Percpu（KiB） | — | — | −444 | — | — | +772 |
| 空闲时 MemAvailable（KiB） | 420,124 | 424,392 | +4,268 | 340,504 | 352,644 | +12,140 |
| 空闲内存使用（KiB） | 495,412 | 486,932 | −8,480 | 566,828 | 546,228 | −20,600 |
| systemd 完成时间（s） | 109.165 | 109.960 | +0.795 | 118.139 | 132.224 | +14.085 |
| CoreMark（iter/s） | 3,979.5 | 4,023.9 | +1.1 % | 4,068.9 | 4,181.0 | +2.8 % |
| Dhrystone（/s） | 4,832,557 | 4,738,721 | −1.9 % | 4,815,729 | 4,824,128 | +0.2 % |
| Whetstone（MWIPS） | 2,171.9 | 2,187.5 | +0.7 % | 2,148.8 | 2,212.5 | +3.0 % |
| getpid（ns） | 212.5 | 221.6 | +4.3 % | 210.6 | 225.3 | +7.0 % |
| 管道切换（µs） | 8.88 | 9.57 | +7.8 % | 8.72 | 11.28 | +29.4 % |
| fork + exit + wait（µs） | 276.0 | 276.5 | +0.2 % | 259.1 | 284.5 | +9.8 % |
| 缺页（/s） | 201,964 | 181,729 | −10.0 % | 194,847 | 183,141 | −6.0 % |
| 文件读取（MB/s） | 1,113 | 1,141 | +2.5 % | 1,169 | 1,167 | −0.2 % |

- 内核 `Memory:` 行（两块板子相同）：产品内核 code 8505K，rwdata 668K，rodata 1604K，init 404K，bss 1802K，reserved 21292K；LLVM 内核 code 8152K，rwdata 665K，rodata 1644K，init 388K，bss 1801K，reserved 20960K → 镜像小 333 kB，MemTotal +316 kB。System RAM 范围完全相同。
- ③ 对 ④（模块展开表，与板子无关）：两边都加载的 72 个模块中，④ 少用 225,280 B；③ 的模块带 249,632 B 的 `.ARM.exidx`。
- 解读：
  - 已验证的内核效果：MemTotal +316 kB；去掉展开表的 LLVM 模块比 GCC 模块小 57 KB（①→④），带展开表时大 360 KB（②→③）。
  - 跑分：用户态跑分在 ±3 % 以内（只有板子 B 的 CoreMark 两边分开，③ 高 2.8 %）；内核微基准中位数差 0–29 %，但 8 组按单次运行合并的范围全部重叠，没有显示出显著差异。
  - 不能归因到内核（未验证）：空闲内存使用的下降主要来自两个镜像中版本相同的应用的用户态 PSS（运行状态不同），加上应用版本的差异；②→③ 还包括用户态 O2 → -Os 的变化。
  - 开机时间：systemd 完成时间 +0.8 s（①→④）和 +14.1 s（②→③，其中 `system-delayed-target-done.service` +14.6 s）；原因未验证。
  - 本报告的 X24UL 镜像之间只差我们的 shelve，所以 X24UL 上的对比才是干净的对比。

### 8.7 对总部各团队的请求（LLVM 线）

| Owner | 项目 | 请求 |
|---|---|---|
| MediaTek（mdp_drm_mtk） | `crtc_set_prop` 第 956 行永远为真的条件 | 确认改为 `&&`（见 8.4） |
| MediaTek（mdp_core_mtk，utopia） | `mhal_sc.c` 的 crop 判断 `u16XSize != 0 \|\| u16XSize < 0x3fff`（Y 同样）永远为真 | 确认原本想要的条件；我们保持现有行为 |
| MediaTek（mdp_core_mtk，utopia） | utopia 的 kbuild 用工具链 gcc 配内核的 clang 编译选项 | 在 utopia 构建里按内核配置选择编译器（我们只在 clang 内核时传 `LLVM=1 CC=clang`） |
| MediaTek（mdp_core_mtk，utopia） | XC_EX 回调（`SC_EX_InterruptCb` 对 `SC_InterruptCb`、mux 回调）和 DIP 的 `ms_dip_InterruptCbk`（int 对 `InterruptNum`）在不同函数类型之间强转 | 统一接口类型；我们的 shelve 保留了强转（经 `void *`） |
| MediaTek（mdp_core_mtk） | `ms_dip_SetDIPWin`：`memset(p, 0, sizeof(sizeof(T)))` 只清零了两个 kvmalloc 结构的 4 个字节 | 改为 `sizeof(T)`；我们保持现有行为 |
| MediaTek（mdp_core_mtk，utopia） | `mtk_dp_hal.c` 的 `div` 在一条路径上未初始化；我们恢复了被注释掉的 else-if/else | 请确认 |
| MediaTek（mdp_logo_mtk） | demura 表的数值超出 `MS_U8`，两种编译器都会截断 | 确认原本想要的数值；我们保持截断后的值 |
| MediaTek（wifi mt7921） | auth.c 永远为真的条件；rlm_domain 的 6 GHz 信道数 | 请确认（见 8.4） |
| Tuner owner（tztv-tuner） | R842 Init/Wakeup 返回未初始化的值 | 确认所选的返回值 |
| vd_memps owner | 镜像里的 bpftool 依赖 libLLVM，而 base 20261223.5 不提供；irq_storm 因此被跳过 | 编译不依赖 libLLVM 的 bpftool |
| 内核 owner（vdlinux） | 模块展开表丢弃、MLGO、mtk-pm.c / mtktv-cpufreq.c 中的 `sysfs_emit` | 评审 shelve 14600285，用于产品分支 |

### 8.8 下一步
1. O2 线和 -Os 线 LLVM 内核镜像的 QB 结果；修复失败的包（如有）。
2. 按第 9 节的顺序在 X24UL 板子上测量，方法和工具与 O2 参考相同。
3. 用 -Os 编译的 LLVM 内核（`CONFIG_CC_OPTIMIZE_FOR_SIZE`，只配 -Os 线）：本地编译内核和所有模块包，然后单独提交 QB。
4. 各 owner 确认 8.4 / 8.7；据此更新 shelve。
