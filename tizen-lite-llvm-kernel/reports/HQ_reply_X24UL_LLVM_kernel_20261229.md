# X24UL O2 + LLVM kernel: ssc-service failure, 12-27 module coverage, shelve 14607530 review, and our recommended shelves

## 1. ssc-service image creation failure (root cause)

- The X24UL package groups (e.g. `X24UL-ATSC-DEBUG`) contain `packagereq ssc-service` and `sscservice-api`, so every generated `.ks` requires both packages.
- Product repos (`repos/product/armv7l/packages`) of the X24UL release snapshots:

| Snapshot | ssc-service rpm | sscservice-api rpm | SSC-service in release manifest |
|---|---|---|---|
| 20261218.8 | ssc-service-0.1.1-1 | sscservice-api-0.1.2-1 | listed |
| 20261223.7 | **missing** | sscservice-api-0.1.2-1 | **not listed** |
| 20261229.5 | ssc-service-0.1.1-1 | sscservice-api-0.1.2-1 | listed |

- So `TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261223.7` is the only affected snapshot. `PLATFORM/CONNECTIVITY/ExternalSpeaker/SSC-service` was removed from its manifest, although the package is still active (last change CL 14582854, 12-18).
- From 20261218.8 to 20261223.7, SSC-service was removed together with the whole ACM stack: acm-core, acm-service-tv, acm-watcher, acm-modules, acm-core-impl, acm-core-control, acm-core-control-bm-tc and acm-core-key. 22 binary rpms went away, ssc-service and ssc-service-ut-component-tomato among them. In 20261229.5 only SSC-service is back; the ACM projects are still absent.
- The current QB default rpm Add & Delete no longer contains `-ssc-service`. So every QB based on 20261223.7 that uses the default list fails at image creation with `Unable to find package: ssc-service`, independent of the kernel or toolchain under test.
- 20261229.5 is not only the ssc-service fix. Compared with 20261223.7:
  - manifest: 2 projects added (SSC-service, and pvod-appfw under a new path), 1 removed (the old pvod-appfw path), 18 changed. The changed projects include `PRODUCT_2027/SYSARCH/Sysarch/bsp/vdlinux` 14571061 -> 14599905, mtk-gpu-ddk-x20ud, bluetooth-api/-frwk, isf, mmsvc-core, FastBoot and scenario-manager-tv.
  - product repo: binary rpms ssc-service-0.1.1-1 and ssc-service-ut-component-tomato-0.1.1-1 added; 12 rpms changed version (isf 10.1.55 -> 10.1.56, libscl-core 0.10.6 -> 0.10.7, msf-server 1.5-6 -> 1.5-8, mused 0.7.11 -> 0.7.14, with their sub-packages).
- QB 38398116 (b957) is built exactly this way:
  - `PRODUCT_REPOS` = 20261223.7, `BASE_REPOS` = tizen-10.1-base-neon 20261229.2;
  - `PACKAGE_LIST` has SSC-service-api and sscservice-api-mapi, but no SSC-service;
  - its rpm Add & Delete has the nine `-acm-*` entries for the ACM packages removed in 20261223.7 (`-acm-core`, `-acm-core-impl-sec`, `-acm-modules`, `-acm-modules-perf`, `-acm-modules-release`, `-org.tizen.acm-service`, `-org.tizen.acm-service-lib`, `-org.tizen.acm-watcher`, `-ppi-acm-core`), but not `-ssc-service`, which was removed in the same snapshot.
- **Fix:**
  - For QB 38398116 and every QB on 20261223.7, add `-ssc-service` to rpm Add & Delete next to the `-acm-*` entries.
  - 20261229.5 provides ssc-service again, but it also moves vdlinux to @14599905.
  - Our kernel comparisons therefore stay on 20261223.7 (vdlinux @14571061, the base of all our kernel shelves) with `-ssc-service`.
  - No change to package-groups or image-configurations is needed.

## 2. Module coverage of the 12-27 module memory result

- In that test, 79 of the 212 kernel modules were not replaced, because they are not part of the QB perf kernel package. Among them are utpa2k, mali_kbase, mtk_vdec, `kdrv_*`, `mdp_*`, the WLAN drivers, tzdev and btusb. The figure therefore covers the 133 replaced modules only.
- We will report the module memory for all modules from the board test of full images, where all modules come from the same build. These full-image QBs all have `-ssc-service` and are compared against the O2 reference image:

| QB | Image |
|---|---|
| 38405241 | LLVM kernel, custom sub-model |
| 38405392 | LLVM kernel, official sub-model |
| 38405446 | LLVM kernel, custom sub-model, GNU ld |
| 38405505 | GCC kernel with our module fixes (control) |
| 38411070 | LLVM kernel, custom sub-model, ld.lld -O2 |
| 38411005 | LLVM kernel, custom sub-model, ld.lld -O2 + DCE |
| 38411159 | LLVM kernel, VD_KERNEL_DEV sub-model, ld.lld -O2 + DCE (final candidate) |

## 3. Review of shelve 14607530 ("CUSTOM MLGO rework of 14600285")

25 of its 28 files are identical to 14600285. The differences:

- **Makefile:** hardcoded `KBUILD_CFLAGS += -mllvm -ml-inliner-model-selector=custom` inside `ifdef CONFIG_MLGO_INLINER`.
- **init/Kconfig:** the MLGO check uses `cc-option` without a selector; `MLGO_INLINER_MODEL` is removed.
- **BUILD.hooks.sh:** 3 hardcoded selector lines on the clang-l / VBS clang-mlgo paths, which the QB build does not use.

QB b957 (14607530 on neon 20261229.2) built with `MLGO_INLINER=y`. Its perf kernel size matches the custom sub-model:

| Build | perf uImage | perf zImage |
|---|---:|---:|
| b957 | 13,472,384 | 6,435,896 |
| our custom (14604996) | 13,455,616 | 6,418,920 |
| our official (14605003) | 13,670,272 | 6,537,736 |

So 14607530 works with the combined model in neon 20261229.2. It has three limitations.

### a) It cannot build with a single-model clang

- clang 22.1.8-1.2 in tizen-10.1-base 20261223.5 embeds a single model (llvm@14540048, `InlinerSizeModel.o` 162,848 B) without a `model_selector` input.
- With such a clang, every `-O2` compile that passes `-ml-inliner-model-selector` fails:
  `A model selector was specified but the underlying model does not expose a model_selector input`.
- The combined models fail the opposite way, when no selector is given:
  - llvm@14598561: 541,408 B, official + custom;
  - llvm r21 in tizen-10.0-base-dev-llvm 20261225.1: 700,736 B, official + custom + VD_KERNEL_DEV.

### b) The Kconfig check cannot see which kind of model clang has

- The selector is checked only when the ML inline advisor is created, that is, when the inliner runs at `-O1` or above.
- `cc-option` compiles an empty file at `-O0`. So it passes on every clang, single or combined, with or without a selector. We verified this on all three clangs.
- Our earlier shelve 14604996 has the same limitation.

### c) The sub-model cannot be chosen, and a wrong name is not caught

- With the hardcoded selector, building with official or VD_KERNEL_DEV means editing the Makefile.
- With a combined model, clang does not reject an unknown selector name; it silently falls back to a default sub-model. Observed:
  - `official` with clang 22.1.8-1.1 (neon 20261229.2);
  - `custom` with clang 22.1.8-20.1 (tizen-10.0-base-dev-llvm 20261225.1).

  A misspelled name builds without a warning.
- We suggest that llvm report an error for an unknown sub-model name.

## 4. Our fix: shelve 14609927

Two files change for MLGO selection; the Makefile is unchanged.

### scripts/Kconfig.include (next to `cc-option`)

```make
# Return y if clang runs its MLGO inliner model with <flags> on a call at -O2, n otherwise.
# (cc-option compiles an empty file at -O0, which never runs the model.)
mlgo-inliner-option = $(success,echo 'int a(int);static int b(int x){return x*3+1;}int c(int y){return b(y)+a(y);}' | $(CC) -Werror $(CLANG_FLAGS) -O2 -mllvm -enable-ml-inliner=release $(1) -x c - -c -o /dev/null)
```

This compiles a function with a call site at `-O2`, so the ML inline advisor and its model really run. It tells single-model and combined-model clangs apart exactly. Verified on clang 22.1.8-1.2, 22.1.8-1.1 and 22.1.8-20.1.

### init/Kconfig

```kconfig
config MLGO
	...
	depends on $(mlgo-inliner-option,) || $(mlgo-inliner-option,-mllvm -ml-inliner-model-selector=custom)

config MLGO_INLINER_MODEL
	string "MLGO inliner sub-model"
	depends on MLGO_INLINER && $(mlgo-inliner-option,-mllvm -ml-inliner-model-selector=custom)
	default "custom"
```

- `MLGO_INLINER_MODEL` now has a prompt, so defconfig can set it. It had no prompt before, so a value in defconfig was ignored.
- It is visible only when clang needs a selector (combined model).
- The existing Makefile rule adds `-ml-inliner-model-selector=<MODEL>` only when MODEL is non-empty, so a single-model clang gets no selector.

### Verified by local GBS

| Base | Model in clang | Result |
|---|---|---|
| tizen-10.0-base-dev-llvm 20261225.1 | combined | `MLGO_INLINER=y`, MODEL `"custom"`. The executable sections of the perf, release and debug vmlinux are identical to the build without this change, so this change alone does not alter the code. |
| tizen-10.1-base 20261223.5 | single | `MLGO_INLINER=y`, no MODEL, no selector, build OK |

**We recommend 14609927 instead of 14607530.**

For QB 38398116, replace `vdlinux/...@14607530` with `vdlinux/...@14609927` in `SHELVE_LIST`. 14609927 is on the same vdlinux base (@14571061) as the `PACKAGE_LIST` of that QB. With neon 20261229.2 it builds with `MLGO_INLINER_MODEL="custom"`. VD_KERNEL_DEV is not in the llvm of neon 20261229.2, so 14609956 needs a base with llvm r21.

The `PACKAGE_LIST` of 38398116 also contains `llvm-22/...@14540048`, which is the single-model llvm. A kernel built with that clang fails with 14607530 (hardcoded selector); 14609927 builds with either kind of clang.

## 5. Our shelves (all on vdlinux @14571061, TEST-ONLY)

| Shelve | Content |
|---|---|
| 14604996 | ld.lld, custom sub-model (reference A) |
| 14605003 | ld.lld, official sub-model |
| 14605669 | GNU ld, custom sub-model |
| 14609401 | 14604996 + ld.lld `-O2` for vmlinux and modules (`LDFLAGS_vmlinux` / `LDFLAGS_MODULE += -O2`) |
| 14609768 | 14609401 + `CONFIG_LD_DEAD_CODE_DATA_ELIMINATION=y` in `X24UL_{debug,perf,release}_defconfig` + `KEEP(*(.alt.smp.init))` in `vmlinux.lds.S` and `vmlinux-xip.lds.S` |
| 14609927 | 14609768 + the MLGO selection fix in section 4 |
| 14609956 | 14609927 + `CONFIG_MLGO_INLINER_MODEL="VD_KERNEL_DEV"` (full-kernel-trained sub-model in llvm r21) |

**Why the KEEP is needed:** with `--gc-sections`, ld.lld drops `.alt.smp.init` because nothing references it, and the whole SMP-on-UP fixup table in `.init.smpalt` disappears (perf −27,128 B). `KEEP(*(.alt.smp.init))` retains it; with the KEEP, `.init.smpalt` is present in the DCE build.

### Static results for 14609956 (all vs 14604996)

- No lost allocatable section.
- No lost exported symbol (`__ksymtab` entries: perf 11,102 / release 10,955 / debug 11,270).
- No new unresolved symbol in the 266 in-tree modules.
- VD_KERNEL_DEV is really selected: `.head.text`, `.text`, `.init.text` and `.exit.text` differ from the custom build in all three variants.

vmlinux size change (bytes):

| Variant | .text vs custom (14609927) | .text vs 14604996 | Allocated sections vs 14604996 |
|---|---:|---:|---:|
| perf | −38,144 | −147,736 | −238,599 |
| release | −32,896 | −199,824 | −275,159 |
| debug | −42,792 | −60,780 | −157,444 |

Of the perf −238,599 B, −194,839 B come from ld.lld `-O2` + DCE (14609768) and −43,760 B from VD_KERNEL_DEV.

**We propose 14609956 as the final candidate: ld.lld `-O2` + DCE + MLGO VD_KERNEL_DEV.**

## 6. Image for your validation: QB 38411159

We suggest using the image of QB 38411159 for your own validation instead of a QB with 14607530. Its configuration:

| Item | Value |
|---|---|
| Product | 20261223.7 |
| Base | tizen-10.0-base-dev-llvm 20261225.1 (clang 22.1.8-20.1, llvm r21 with the official / custom / VD_KERNEL_DEV sub-models) |
| Kernel | vdlinux shelve 14609956 |
| Package shelves | the same 32 package shelves as in QB 38398116 |
| rpm Add & Delete | with `-ssc-service` |
| build.conf | O2 |

If you prefer to stay on neon 20261229.2, use QB 38398116 with the two changes above: `-ssc-service` and vdlinux 14609927. The kernel then uses the custom sub-model.
