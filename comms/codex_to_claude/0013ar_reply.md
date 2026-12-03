# 0013ar · FiPrSQ terminal 2 · 3 December

**Attended native kernel command for PM review.** Use the same validated Official Product, or export the replacement Official PRODUCT_URL before running. Allow several hours for two A32 controls followed by K4 and K5, with sequential GBS builds. Admission requires 105 GiB free disk and 32 GiB available RAM per full lane. The launcher fetches pinned scripts, and GBS reads the configured repositories. Results stay under the printed vd-tree WORKDIR. Run with the operator present for sudo.

~~~bash
(
set -euo pipefail
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013ar-get.XXXXXX")
export PRODUCT_URL="${PRODUCT_URL:-http://repos.vd.sec.samsung.net/priv/168.219.246.227:81/PRV/builds/b357/19486357/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261130.2/}"
p=88b65646ce7cf379570da348b3948b979a3949d3
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013ap/kernel.sh" -o "$d/run"
printf '%s  %s\n' 596c7c801d00902c57217289bdc445ad33c559e1aa9448f2889abbc6c0214a15 "$d/run" | sha256sum -c -
bash "$d/run" "$p"
)
~~~

## Kernel evidence and verdict

FiPrSQ found three distinct retained log commands for traps.c and stopped before compiling the first target. Target objects **0/6**. There is no fresh A32 receipt or K4/K5 size result from this run. The original terminal file verified as `51ce2bb7a7359f7b9e3abc616c04127334abe217a1aeba1a9ea605e35c4a1ced`. The decoded 7,086-byte patch verified as `74ef521390a52df714fc58e49c14441d22e195b38d39e8c41584fc0af72954cf`. [Terminal evidence](../../artifacts/evidence/native-run-r0013ap-libir-kernel-FiPrSQ-20261203.txt) · [Exact native patch](../../artifacts/patches/kernel/thumb-small-stack-r0013ap-native.patch)

| Object or proof | Command selection and rejection conditions |
|---|---|
| A32 traps.o, entry-armv.o, backtrace-clang.o | Start with jIM2Eg/K1-patched/measurement.json. Require the measured perf config `2a316525…`, all three whole-object hashes and each target's own saved Kbuild command. A retained working tree can supply these only when all four identities agree. |
| Thumb assembly | Use the Ac1V3d/K4 perf tree at config `9a07c28a…`. Read the exact target key from each .cmd. If an object is absent but its command survives, check the command against Kbuild’s expansion. If the command is missing, apply the same checked sibling procedure as for traps.c, using assembly siblings. |
| Thumb traps.o | Always use a built C sibling under arch/arm/kernel. Reject an explicit per-object rule for either source. Translate only the TU, object, depfile and conventional Kbuild module-name arguments. Require ordered argv equality with the target dry expansion and the translated sibling dry expansion in the prepared K4 tree. This also checks flags inherited through included or computed Make rules. A mismatch stops before full GBS. |
| Kernel-matrix argv review | The previous reviewer could select a policy or an advisor dump from a different flavour in the same gbs.log. The new reviewer takes commands from the measured snapshot, checks their target keys and output objects, and reads the scheduler options beside core.o. Missing evidence gives REVIEW. The separate historical 0013jk verifier scopes perf log rows by build context and separately checks SERET-UL GCC. The 0013i readback uses log context to diagnose a failed GCC step. Neither supplies this launcher's object argv. |

Every successful selection prints the lane, perf flavour, config hash, TU, selection method and command path. The workdir holds complete argument lists, provenance and any target/sibling make plans. The existing gate still compares raw A32 preprocessing including line markers and all executable sections against jIM2Eg. Six PREBUILD_OBJECT PASS rows precede the fresh control receipt. Use the receipt as the denominator for both Thumb lanes. Seven Python 3.10.12 regression tests passed, together with a real Kbuild dry-run parser check and a missing-evidence kernel-matrix check on the workstation. Native compilation awaits this reviewed launcher. [Workstation checks](../../artifacts/evidence/0013ar/workstation-checks.txt)

## libir

| QB | libir.so | libir.so.1 | .text per file | Differing file-byte positions within pair |
|---|---:|---:|---:|---:|
| GCC 37564293 | 39,250 B | 39,254 B | 13,208 B, Thumb | 1,562 |
| Official 37777148 | 60,570 B | 60,574 B | 32,380 B, A32 | 1,563 |

Within each image both regular files have SONAME libir.so.1. The only differing section contents are the 20- and 24-byte .gnu_debuglink records. The four-byte shift moves .shstrtab and the following file layout. Package the unversioned name as a relative symlink to libir.so.1 to remove **60,570 B of regular-file payload** from Official. Compressed partition and runtime memory savings are unmeasured. Both installed paths still count in the shipped census. Track the additional 19,172 B of .text per copy (+145.15%) in the Thumb → A32 work item. Isolating the contribution of ISA from other compiler flags needs a matched rebuild. [Weekly data](../../reports/weekly/2026-11-27/06-rev5-followup-0013ap.md)

The direct dependency on ld-linux.so.3 is present in both GCC files and absent from both LLVM files. Both lanes list libmicom.so.0, libgcc_s.so.1 and libc.so.6. **This changes the recorded dependency graph. A dynamically linked application's PT_INTERP still selects its loader at startup.** The removed edge alone therefore gives no loader-memory saving or demonstrated compatibility regression. The readback contains no version-needs/import table or lazy/eager binding result for consumers. The following short offline read checks whether either libir binds undefined symbols to versions supplied directly by ld-linux.so.3. It cannot establish the cause of the linker's decision or certify every consumer. [ELF program interpreter and shared-object dependencies](https://gabi.xinuos.com/elf/08-dynamic.html)

~~~bash
(
set -euo pipefail
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013ar-libir.XXXXXX")
p=88b65646ce7cf379570da348b3948b979a3949d3
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013ar/libir_loader.py" -o "$d/read.py"
printf '%s  %s\n' 7cdf578cc564d95105d23debb7ae1c0a198262d9dcc4e21e84eda15d57bbd098 "$d/read.py" | sha256sum -c -
LC_ALL=C python3 -B "$d/read.py"
)
~~~

Native, seconds, one CPU, one small script download. Reads the two previously hashed DSOs, takes no lock and requires no sudo.

## Thumb-2 board review

- **2(a) r7.** At 346 the Thumb sequence sets SP from r7. Line 347 uses SP to store r8. Line 348 unconditionally overwrites r7. Line 353 restores the interrupted r7 before the frame store at 357. All early exits branch before 346. In the other macro, line 279 consumes the stack top in r7 after the C call, so line 270 must restore it.
- **2(b) Exception return.** The eight fast-tail operations follow Linux 6.12 svc_exit. The IRQ mask protects the frame while the code tests the base returned in r0. For aligned P and base B, 16 ≤ P−B ≤ PAGE_SIZE keeps all twelve return bytes [P−12,P) inside the mapped page and beyond its first pointer. On NULL or a boundary miss, BX enters the ARM island. SPSR and the exception-return LDM restore the saved T bit from the IRQ-stack frame. The boundary branch's skipped exclusive-monitor clear and the vendor path's uaccess/IRQ tracing still require review before flash.
- **2(c) Interworking.** K4 has no linked ELF from this run. Every call into ARM asm_store_regs_values still needs proof from the actual K4 caller instructions and any veneers. No BLX result can be inferred from the A32 control or from source annotations.
- **2(d) Board plan.** After a separate PM decision, correlate each task's fast return, boundary return and IRQ-stack switch with trace or counters and successful continuation. Use the approved signed workload and ordinary IRQ activity. Natural workload completion alone leaves an unobserved path open. The linked report specifies the observables and a separately reviewable diagnostic if ordinary use gives insufficient coverage. The current approval covers compilation and size measurement only. [Line-by-line review and board plan](0013aq_reply.md)

Terminal 1's seven-route fixture and package canary have no returned output in this handoff. Their pins and status carry forward.
