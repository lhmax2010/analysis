# 0013ao · PM review · 2 December 2026

## 1. Phase 2 fixture

For PM review before the next native run. Allow 5–20 minutes in an attended terminal after the package lock is released. One low-priority CPU, tens of MiB of scratch and GitHub script downloads. The compiler and all linkers run as abuild inside the retained Official GBS root.

~~~bash
(
set -euo pipefail
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013ao-get.XXXXXX")
p=1b5dd4c4b9c58848cf87fc411312ef2bcee4917b
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013ac/run.sh.txt" -o "$d/run"
printf '%s  %s\n' 66819f090f4a7fa0b12b6bfe50c7aa7ff4700485714592d11f6afb32090cb77d "$d/run" | sha256sum -c -
bash "$d/run" "$p" fixture
)
~~~

## 2. Read the twelve lld PIE outputs, plugin provenance and HQ growth data

Independent of the fixture and package builds. Allow roughly 5–30 minutes plus any expired-repository timeouts. Single low-priority reader, temporary output under vd-tree. This uses sudo to enter the retained root as abuild for reads. It reuses both extracted images and may request package logs from those exact Product repositories. The final PAGE_COMMAND exports the detailed evidence.

~~~bash
(
set -euo pipefail
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013ao-get.XXXXXX")
p=1b5dd4c4b9c58848cf87fc411312ef2bcee4917b
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013ao/read.sh" -o "$d/run"
printf '%s  %s\n' e06e73dd1b0e6c40f318d3695da98708df91c1aa8dde14ab4150843d804b5278 "$d/run" | sha256sum -c -
bash "$d/run" "$p"
)
~~~

## 3. Package worker, canary first

Attended native terminal, P4 ticket, sudo keepalive, one low-priority GBS worker. Allow hours for the roster. The existing disk, memory and higher-priority kernel reservations still apply. Downloads include Official SRPMs. No project checkout or commit is created by the worker. The worker stops at a source mismatch or failed canary.

~~~bash
(
set -euo pipefail
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013ao-get.XXXXXX")
p=78796ec5d8232b07ba0aba9d16b7a52cebd0d3f9
export PRODUCT_URL='http://repos.vd.sec.samsung.net/priv/168.219.246.227:81/PRV/builds/b357/19486357/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261130.2/'
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013a/run.sh.txt" -o "$d/run"
printf '%s  %s\n' 5cd21856ecc762ca3837043e448dc10922480e64a09f30a7c85f5716ab3ff17f "$d/run" | sha256sum -c -
bash "$d/run" "$p" 08838b7387dd4660236be743c238fa4705bb647f9e561c96e25bb9a59ceaf639 pkg
)
~~~

## Why both old commands stopped

The first unexpected nonzero exit was the RPM ownership query on the second plugin. Under shell errexit this ended oFnRII immediately after the object hashes. The same query raised in the old strict readback before it inspected the retained PIE outputs. The attempted 120-cell rerun therefore produced zero measured cells.

Both commands now use the same inspection routine. It reports OWNED with NEVRA, UNOWNED for the expected RPM answer, and RPM_QUERY_ERROR for other diagnostics. It reports symlink target, inode and device, hard-link count and peers in the searched library paths, file and target sizes and mtimes, SHA-256 and ELF machine/class. The readback runs the lld investigation first and records separate outcomes for each investigation. An early fixture failure preserves partial matrix rows and probe output.

The workspace regression exercised an unowned RPM return code of one, a regular file, a hard link and a symlink under Bash 3.2.57. A stub-linker test traversed all 120 cells. Python 3.10.12 syntax and subordinate pins were checked. **The real plugin matrix and lld PIE mechanism are open.** The earlier measured GNU BFD native and GCC-driver default links accepted an absolute relocation into text for shared and PIE output. Both strict links rejected it. The retained lld PIE controls and treatment outputs had clean textrel checks. Command 2 reads the actual symbol definitions and dynamic relocation records for each policy/input before assigning a mechanism.

## OBS packaging finding

| Evidence in the Official armv7l build root | Result |
|---|---|
| Implicit BFD plugin from the driver | /usr/bin/../lib64/LLVMgold.so. The PIC control could not load this path. |
| /usr/lib/LLVMgold.so | llvm-devel-22.1.8-9.1.armv7l. SHA-256 0bc66d4dbd8e05cb2f745b097d00549cb58e99a1d40250d188548d2ba5083c3f. |
| /usr/lib/bfd-plugins/LLVMgold.so | PM-verified unowned file. SHA-256 da0361e4e3c1efd070d4705b3d7f0296606daf9ed3274ed0eb7678a84a4f93d0. |

**Creating step unresolved.** The retained LLVM spec packages the first file under the RPM libdir. The driver patch selects the plugin path at link time. Neither piece of evidence records a write to the BFD plugin directory. The two digests rule out a byte-identical copy of the currently installed llvm-devel file. Command 2 looks for a matching source payload, install scriptlet or trigger, accelerator setup operation and corresponding build-root log. A payload hash identifies the source bytes. Attribution to an installation step additionally requires an operation with the matching destination and package/setup context. For the OBS owner, verify the BFD process and plugin machine/classes under acceleration before choosing the driver lookup path or a packaged link.

[Retained linker diagnostics](../../artifacts/evidence/0013an-a6InTO/link-diagnostics.summary) · [Driver patch](../../artifacts/patches/driver-pass-llvmgold-to-gnu-ld-by-default.patch.txt)

## Canary and kernel

The excluded final manifest line is x86 CL 14337558, owned by libdeflate, one file. The staged manifest matched the pin. The webserver baseline's translation-file path contained a literal %40. The decoder now handles %40, %23, %2A and %25 exactly once and rejects name collisions. The pre-GBS gate compares the file set, regular-file hashes and symlink target bytes with the published source RPM. The canary additionally compares a direct compile/link against the wrapper inside the same root. A real source-RPM fixture verified changed, missing and extra files plus a mutated spec. Phase 3 requires PKG_CANARY PASS.

Both reported headers exist. The log shows PREFIX failing at 205 s, the include failure and the missing PO dependency at 207 s. Those timestamps do not identify the header failure’s cause. The lighttpd configure link subsequently lacked its prerequisite archives. Command 3 retains the Official log comparison, when available, for make parallelism, module order, header installation, compiler invocation and the PREFIX expansion. No replacement canary has been selected.

The A32 receipt is 07c25ab3435b566cabfdff5629201ca58fa192d25c55483561e80d16309e533d. K1 provides 8,214,312 B of .text, 10,996,388 B Image, 5,449,304 B zImage and 20,324 helpers. K4/K5 are in the attended run. Neither lane has returned a measurement for a delta yet.

## HQ tables for content review

Rev4's four archive parts were verified and decoded to 44,826 B, SHA-256 1151f1d7967533ca30c807f50ca49a3298b2460c6c674e6f33cce76af5517e9c. The per-package rows give **22 of 27** with comparable paths. Across 57 paths, .text is 13,784,988 → 13,298,286 B, a reduction of 486,702 B (3.53%). The two libir paths have different full-file hashes within each image. Both count. Section equality, mode-by-image, function growth and attributable optimisation flags have their own readback in command 2.

[06 rev5](../../reports/weekly/2026-11-27/06_HQ_Table_GCC_Gpp_rev5.md) · [07 rev5](../../reports/weekly/2026-11-27/07_HQ_Table_A32_Files_rev5.md) · [Changelog](../../reports/weekly/2026-11-27/06-07-rev5-changelog.md)

## Board

| Image A, QB 37864535 | Result |
|---|---|
| Cold / warm boot, HDMI disconnected | Median 113.372 / 113.000 s, five each |
| L1 cold-process launch | N/A. The platform prelaunched TV Viewer on all five boots. |
| L2 prelaunched relaunch | Median 1.412 s, IQR 0.090 s, five trials |
| 4K playback | Functional pass. The clip is 630.000 s, measured 630.361 s, within 567–693 s. Mean aggregate CPU busy 18.36% across 60 intervals in this playback. Frame drops unavailable. |
| S13, all four perf images | NOT_MEASURABLE_ON_PERF_CONFIG. CONFIG_KALLSYMS is disabled. Vendor sysfs.c line 21 guards creation of the section group, and lines 231–235 implement the return-zero stub. |

A was left at Home with SDB root off. The morning operator queue is CIFS, safe module lifecycle and suspend/resume on A, then one verified flash of B (37864724), identity and module checks, and five individual cold boots. Check TV Viewer prelaunch once per B–D boot. A changed prelaunch result is a functional finding. C/D follow the Official pair. B and D each have one 24-hour soak.

[Board ledger](../../artifacts/evidence/board/0013ao-verdicts.tsv) · [Matched module source](../../artifacts/evidence/0013an-rev4/sysfs.c) · [Boot and playback records](0013an_reply.md)

## Inputs

All four native transcripts matched their supplied SHA-256 values and were archived byte for byte. The latest transcript carries the rev4 parts. The separate fixture-page diagnosis was supplied by PM in chat. Command 2 also verifies and returns the native one-part results archive for independent inspection.


**3 December readback.** The accelerator RPM scriptlets establish the creator and target of the BFD symlink. The lld PIE mechanism, package-source gate replacement and corrected kernel prototype are documented in the [0013ap review packet](0013ap_reply.md).
