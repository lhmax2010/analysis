# U1 options · director decision pending

The standard armv7l optflags in both GCC and LLVM already include `-mthumb`. The operator's baseline reported two Product packages with a different result. **tv-viewer** had 6,602 Thumb functions and one ARM function with GCC, and 7,460 ARM functions with LLVM. **tvcontrol-notify-manager** had 619 Thumb functions with GCC and 606 ARM functions with LLVM. Use the pending Product census to rank candidates, then verify the shipped source and effective compiler arguments for each hit. [Reported baseline and census](dec12-native-review.md#u1-product-isa-census)

## 12 December Product census

| Population | Linked ARM ELFs | Classified ARM bytes | Classified Thumb bytes | Unknown executable bytes |
| --- | ---: | ---: | ---: | ---: |
| GCC G 37564293 | 6,391 | 383,038,492 | 698,517,088 | 55,949,702 |
| Official LLVM 38075781 | 6,362 | 417,670,540 | 612,148,934 | 50,101,516 |

The Product repository census reported **108** matches that are mainly Thumb under GCC and mainly ARM under LLVM, plus **175** classified mainly ARM in both. It counted available RPMs. Four RPMs in each lane had partial ELF coverage, and one GCC RPM was held. The Product census uses classified code bytes. The separate installed-image census estimates A32 across platform and prd. [Product top flips](dec12-receipt-u1.md) · [Installed-image census](dec12-receipt-perf.md)

The first installed join confirmed eight exact ELF paths across five Product packages: org.tizen.tv-viewer, pkgmgr-extension, soc-ir-interface, vdlinux-usb-modules and vdlinux-usb-modules-perf. One path is shared. Their unique-path totals are **4,968,752 classified ARM bytes** and **4,962,294 B historical A32 estimate**. A further 70 packages had paths with different ELF hashes, and 33 had no expected path. The full installed-impact and provider accounting awaits the redeployed-byte search. The earlier driver probe stopped with `No source package found`. Shipped ELF accounting needs no driver probe. [14 December installed join](dec14-receipt-summary.md#installed-u1-join)

## Options

| | A · Per-package build-option fixes | B · Thumb default in LLVM Base Clang |
| --- | --- | --- |
| Files changed | Each confirmed source package's RPM spec, CMake or Makefile, or package toolchain file at the point where it drops the standard optflags. Record one evidence and control pair per change. | LLVM Base `llvm.spec` adds armv7l `-mthumb` to the generated `clang.cfg`. Installed `clang++.cfg` follows the existing symlink. The existing `clang-force-options` mechanism could deliver the default for an audited set of builds, using its prep/build hooks and exclusions. |
| Packages affected | Selected user-space packages with confirmed missing optflags and ARM output. Test one ISA change at a time where adding the full optflags would also change optimization, hardening, or LTO. | Every armv7l Clang compile that loads the modified default config and leaves its ISA unspecified. That includes possible Base packages, modules, and generated-code tools. Standard-optflags Thumb compiles should retain their mode. Inventory which native and accelerator drivers actually load the config. |
| Explicit ISA settings | Preserve package and source overrides. Put any restored default before explicit `-marm` or `-mthumb` and verify the final compiler arguments. Authored assembly directives retain their semantics. | Clang reads the default config before explicit driver arguments. On the tested driver, explicit `-marm` and `-mthumb` select ARM and Thumb, respectively. Verify this for prefixed and cross drivers, response files, and assembler paths. |
| Risks and open questions | How many packages really drop the flags? Who owns each override? Restoring the whole optflags can change more than the ISA. Multiple package-specific recipes may drift as packages are rebased. | How many Clang invocations inherit the config, including kernel and module builds? Which exclusions depend on a bare driver default? A config-level default reaches more code than the Product flip list. Verify explicit non-armv7l targets, bootstrap compilers, JIT/FFI and accelerator paths. A force-options path additionally needs parity between prep/build hooks, exemptions, and cleanup. |
| Controlled comparison | Pair each changed package against the same shipped source, LLVM Base, toolchain, optimization level, SSP, LTO and MLGO inputs. Recheck its consumers and any overlapping exclusions. | Compare the same Product source set against the same Base build inputs with only the driver default changed. Record Base and Product scope, package argv, build IDs, and image-level ELF, unwind and section-size changes. Recheck every affected package family and the exclusion cohort. |

## C1–C8 verification

| Gate | What to recheck for either option | Scope |
| --- | --- | --- |
| C1 · ARM-only source | Inline and explicit assembly, instruction widths, jump tables, returns and actual per-TU ISA flags. | A · each changed package. B · affected image and Base populations. |
| C2 · Interworking | ARM ↔ Thumb branches, entry state, returns, prepended thunks and prebuilt callers/providers. | A · changed ELF dependencies and consumers. B · full affected cross-ISA boundary set. |
| C3 · ABI | SONAME, imports/exports, symbol versions and binding/types, object/TLS sizes, NEEDED and newly undefined imports. Review function-size changes. | A · matched package and consumers. B · matched installed ELF paths including changed Base libraries. |
| C4 · Frame and unwind | Frame walkers, r11 assumptions, exidx/extab and symbolic unwind coverage. Preserve a candidate for later runtime validation. | A · affected consumers and paths. B · affected image and Base libraries. |
| C5 · Generated code | JIT generators, FFI trampolines, generated flags and callbacks. Check emitted ISA and native boundaries. | A · if a selected package participates. B · audit all participating toolchains. |
| C6 · Exclusions | Kernel, external modules, bootloader, TEE, firmware and explicitly ARM source. Compare build argv, triples, mapping symbols and protected outputs. | A · confirm unchanged inputs and overlapping units. B · verify all known exemptions. |
| C7 · Thumb IT | Count mapped multi-slot IT blocks and 32-bit instructions inside IT. Record unknown coverage and keep the later ITD/board gate. | A · changed ELF paths. B · full affected roster. |
| C8 · Alignment | Screen Thumb LDRD/STRD/LDM/STM sites. Keep the later matched alignment-counter and SIGBUS checks. | A · changed ELF paths. B · full affected roster. |

The AVControl pilot measured **736,944 → 441,362 B** of `.text` (**−40.1%**), with corresponding mapped A32 of **693,820 → 88 B**. Re-run the same matched AVControl comparison if it falls in the treatment. For A, use it as a package comparison if that package qualifies, or check it as an unchanged control. For B, use it as one control for the driver-default policy and measure the change across the installed image. The AVControl result is a file measurement. [Pilot result and C1–C8 plan](../../weekly/2026-11-27/draft-data.md#thumb-2-acceptance-plan--official-qb-37777148)

## TEST-ONLY Base packaging prototype

The diff targets the retained Tizen 10.0 Base Dev LLVM `llvm.spec` with SHA-256 `c3a1f3c4363683f6142678d60d6518c50c69dfc1ecd2a7fc0b4cbf3d708b9378`. It leaves the existing target, resource directory and file-offset defaults in place and appends `-mthumb` only in the armv7l packaging condition. The patch applied in a private copy with `patch --dry-run --batch --fuzz=0 -p1`, then with the same options for the actual test copy. [TEST-ONLY diff](../../../artifacts/patches/0013bh-night/u1-thumb-default-test-only.patch) · [Retained packaging section](../../../artifacts/patches/active-llvm.spec-part-02.txt)

The workstation test used local Clang **18.1.3** with a private `clang.cfg` containing `-target armv7l-tizen-linux-gnueabi` and `-D_FILE_OFFSET_BITS=64`. It compiled `int probe(int x) { return x + 1; }` using `clang -c probe.c`, then repeated it after adding the prototype's `-mthumb` line. The freestanding source required no Tizen sysroot. [Workstation ELF mapping-symbol evidence](../../../artifacts/evidence/0013bh/dec12-14/u1-clang-default.txt)

| Driver invocation | ELF code mapping | Function entry |
| --- | --- | --- |
| Plain `clang -c`, reference config | `$a.0` · ARM | Even |
| Plain `clang -c`, prototype config | `$t.0` · Thumb | Odd |
| Prototype `clang -marm -c` | `$a.0` · ARM | Even |
| Prototype `clang -mthumb -c` | `$t.0` · Thumb | Odd |
| Prototype `clang++ -c`, shared config symlink | `$t.0` · Thumb | Odd |

The production LLVM Base build, driver variants and image-level checks remain for review if the director selects B. Prototype only.
