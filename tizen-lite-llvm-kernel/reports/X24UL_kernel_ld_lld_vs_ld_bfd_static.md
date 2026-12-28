# X24UL LLVM kernel: ld.lld vs GNU ld (ld.bfd), static comparison

## 1. Setup

Two kernels were built from the same source with the same compiler. The only difference is the linker.

| Item | Both builds |
|---|---|
| Kernel source | vdlinux `@14571061` + LLVM kernel changes (shelve 14600285) + MLGO model selection |
| Compiler | clang 22.1.8, integrated assembler, `LLVM=1` (tizen-10.0-base-dev-llvm-standard_20261225.1) |
| MLGO | inliner model "custom" + register-allocation advisor (`CONFIG_MLGO_INLINER_MODEL="custom"`, `CONFIG_MLGO_REGALLOC=y`) |
| Optimization | `CONFIG_CC_OPTIMIZE_FOR_PERFORMANCE` (-O2) |
| Product / build.conf | X24UL RELEASE_20261223.7 / TIZEN_X24UL_build.conf@14565651 |

| | ld.lld build | GNU ld build |
|---|---|---|
| Linker | ld.lld 22.1.8 (`LD = $(LLVM_PREFIX)ld.lld`) | GNU ld 2.43 (`LD = $(CROSS_COMPILE)ld.bfd`); top Makefile LD line only |
| `.config` (debug / perf / release) | `CONFIG_LD_IS_LLD=y` | `CONFIG_LD_IS_BFD=y`, `CONFIG_LD_VERSION=24300` |
| vmlinux `.comment` | `clang version 22.1.8`, `Linker: LLD 22.1.8` | `clang version 22.1.8` |
| External modules (kernel-devel) | linked with ld.lld | linked with GNU ld |

Shelves: ld.lld kernel 14604996, GNU ld kernel 14605669. The two shelves differ only in the top Makefile LD line.

## 2. vmlinux: allocated sections (bytes)

In all three configurations, only two sections differ between the linkers: `.rodata` and `__ksymtab_strings`. Every other allocated section has the same size in both builds, including `.text`, `.data`, `.bss`, `.init.*`, `__ksymtab`, `__ksymtab_gpl`, `.data..percpu`, `__bug_table` and `__param`.

### perf

| Section | ld.lld | GNU ld | GNU ld − ld.lld |
|---|---:|---:|---:|
| .text | 9,404,272 | 9,404,272 | 0 |
| .rodata | 2,470,829 | 2,444,877 | −25,952 |
| __ksymtab_strings | 229,900 | 220,673 | −9,227 |
| .data | 775,352 | 775,352 | 0 |
| .bss (NOBITS) | 4,041,112 | 4,041,112 | 0 |
| Loaded image (PROGBITS) | 13,438,025 | 13,402,846 | **−35,179 (−0.26%)** |

### debug and release

| Config | Section | ld.lld | GNU ld | GNU ld − ld.lld |
|---|---|---:|---:|---:|
| debug | .rodata | 3,867,329 | 3,833,409 | −33,920 |
| debug | __ksymtab_strings | 233,783 | 224,395 | −9,388 |
| debug | Loaded image (PROGBITS) | 16,352,852 | 16,309,544 | −43,308 (−0.26%) |
| release | .rodata | 1,370,021 | 1,347,813 | −22,208 |
| release | __ksymtab_strings | 226,872 | 217,673 | −9,199 |
| release | Loaded image (PROGBITS) | 11,265,009 | 11,233,602 | −31,407 (−0.28%) |

`.text` is identical in all three configurations: debug 10,486,780, perf 9,404,272, release 8,500,784.

## 3. Kernel images (perf)

| Image | ld.lld | GNU ld | GNU ld − ld.lld |
|---|---:|---:|---:|
| uImage (uncompressed kernel) | 13,455,616 | 13,422,848 | −32,768 (−0.24%) |
| zImage (compressed) | 6,418,920 | 6,246,016 | −172,904 (−2.69%) |

## 4. In-tree kernel modules (perf, 266 .ko)

| | ld.lld | GNU ld | GNU ld − ld.lld |
|---|---:|---:|---:|
| Executable code (SHF_EXECINSTR) | 6,451,072 | 6,451,338 | +266 |
| Loaded bytes (allocated PROGBITS sections, without .init*) | 9,614,916 | 9,652,892 | **+37,976 (+0.39%)** |

## 5. Findings

1. **The linker does not change the generated code.** `.text` is byte-for-byte the same size in debug, perf and release. Code generation comes entirely from clang 22.1.8 and the MLGO model.
2. **In vmlinux, GNU ld is 31 to 43 KB smaller,** about 0.26%. The whole difference is in the two merged-string sections, `.rodata` and `__ksymtab_strings`. This matches a documented linker behaviour: GNU ld also merges strings that are the tail of another string, while ld.lld merges only identical strings unless it is run with `-O2`.
3. **In the in-tree modules, GNU ld is 38 KB larger** in loaded bytes (+0.39%), with the same code size.
4. **Net static effect:** vmlinux −35 KB and in-tree modules +38 KB with GNU ld, so the two linkers are equivalent in static memory for this kernel.
5. **The compressed zImage is 2.7% smaller with GNU ld.** This affects flash size and the kernel load and decompress time at boot, not the memory used after boot.

## 6. Runtime comparison

Two images are built for the runtime comparison. They differ only in the kernel linker:

| Image | Kernel shelve |
|---|---|
| X24UL O2, LLVM kernel, Custom MLGO, ld.lld | 14604996 |
| X24UL O2, LLVM kernel, Custom MLGO, GNU ld | 14605669 |

Both are measured on the same board: MemTotal, the kernel `Memory:` line, loaded-module total (`lsmod`), idle memory, boot time and benchmarks.
