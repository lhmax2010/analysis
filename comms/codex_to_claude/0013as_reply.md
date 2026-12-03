# 0013as · Terminal results and replacements for PM review · 3 December

## 1. Image hardening audit

The GCC libir.so.1 has a versioned undefined reference to `__stack_chk_guard@GLIBC_2.4` supplied by ld-linux.so.3 (version index 5). Official libir.so.1 has no version requirement on that loader. This establishes the reason for the GCC dependency and raises a stack-protection question. The available readout does not measure which LLVM functions have canary checks. It does not establish an image-wide regression. [Versioned imports](../../artifacts/evidence/native-run-r0013ar-kernel-t91RYR-readback-libirloader-20261203.txt)

The previously pinned hardening scan is reusable. If it has already run, use its output directly. Otherwise run this on the native host after review. It reads the verified GCC and Official platform and PRD trees and any discovered verified Custom pair, at idle I/O priority on one worker. Allow tens of minutes and workspace for the TSVs. It executes no shipped binaries and takes no build lock. The script prints coverage errors, package counts, marker losses and a paged tables archive. The follow-up reads the two pinned libir binaries and prints matched-path parity counts and a compressed disassembly packet.

~~~bash
(
set -euo pipefail
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013as-get.XXXXXX")
cd "$d"
p=841c514df4cfb648fe765b1846dd6125d75c02f2
get() {
    curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/$1" -o "$2"
    printf '%s  %s\n' "$3" "$2" | sha256sum -c -
}
get artifacts/scripts/r0013as/hardening.py hardening.py ee5f3fec70a88e7543aebc7dc569f0a8a98715875546c71f55369dcc507a9158
get artifacts/scripts/r0013ak/owners.py.txt owners.py.txt f31cb1762b08d8dd875b3efc59316f51cb1f88d69215dfde4291002c4a2bbe4f
get artifacts/scripts/r0013as/libir_guard.py libir_guard.py 80abeeb2ae71cfb791d966f1eca841f1626449e6618895a99b3c22f938c97d9f
export LC_ALL=C PYTHONDONTWRITEBYTECODE=1
rc=0
nice -n 19 ionice -c3 python3 -Bu hardening.py | tee census.log || rc=$?
census=$(awk '$1=="WORKDIR"{print $2}' census.log)
if test -n "$census" && test -f "$census/37777148-parity.tsv"; then
    nice -n 19 ionice -c3 python3 -B libir_guard.py "$census"
fi
exit "$rc"
)
~~~

The per-ELF TSV differentiates fail references, guard-only references, definitions and missing symbols. The parity table retains both sides even when a file exists in just one image. Its columns also record fortified imports, PT_GNU_RELRO, immediate binding, and stack-guard options present in command-line sections. The dedicated loss table lists loss of a fail reference. Guard-only changes and changes to individual fortified imports remain visible in the full parity table. A stripped binary, an inlined check, a local fail helper, a thread-relative guard or a function outside the compiler’s protection heuristic can lack a dynamic guard import. Package counts describe observed markers. Code coverage needs the disassembly and the affected package's effective flags; a directory of compiler defaults alone cannot settle it.

The recorded GCC wrapper appends `-fstack-protector-strong`; the tested LLVM optflags contain `-fstack-protector`. Missing CFLAGS and the difference between those policies are two hypotheses for soc-ir-interface. The retained producer/flag data have not identified the effective flags for that package. Keep the HQ hardening conclusion open until the native census and target-specific evidence return. [Wrapper and optflags](0007_reply.md) · [GCC instrumentation options](https://gcc.gnu.org/onlinedocs/gcc/Instrumentation-Options.html)

## 2. Package canary

**Clang delivery passed the two independent observations. The ZynOHK worker stopped on its rule requiring every non-assembler CU to identify as Clang.** This is a demonstrated harness defect, including in the untreated baseline. The input proof covered 416 staged files, both builds completed, and both measurements cover the same four RPM/ELF paths. The five GCC C records need input attribution before certifying the package-wide result. [Source and lane evidence](../../artifacts/evidence/native-run-r0013ap-fixture-L9iaOT-pkg-ZynOHK-20261203.txt) · [Operator producer and argv counts](../../artifacts/evidence/0013as/operator-producers.txt)

| Evidence | Baseline | Treatment |
|---|---:|---:|
| Non-probe C/C++ driver invocations | 129 at `-O0`, 5 with no explicit level | 134 at `-Os` |
| Clang DWARF producer records | 77 at `-O0` | 77 with `-O0 -Os` in that order |
| GCC C producer records | 4 at `-O2 -O2`, 1 at `-O0` | Same groups and counts |
| GNU assembler producer records | 10 | 10 |
| Recorded compile / final link invocations, including probes | 195 / 107 | 194 / 106 |
| Missing debug providers / unresolved response flags | 0 / 0 | 0 / 0 |
| Shipped .text over four paths | 1,696,540 B | 1,433,372 B |

The measured change is **−263,168 B (−15.51%)**, provisional. The ABI comparator also flagged all four paths. The source gate records a checked-in ARM libsqlite3.a and sqlite3.o. The GCC 14.2.0 Cortex-A8 C17 record is a plausible bundled input, but neither a producer string nor its count identifies the object. The Official webserver build log is unavailable. [Per-lane result](../../artifacts/evidence/0013as/operator-pages.txt)

**Retained canary review first.** This is a read-only check of ZynOHK, writing the per-ELF packet in a new temp directory. No GBS, P4, sudo or lock; minutes on one worker. The first packet page is printable with the command in its output.

~~~bash
(
set -euo pipefail
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013as-get.XXXXXX")
cd "$d"
p=841c514df4cfb648fe765b1846dd6125d75c02f2
get() {
    curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/$1" -o "$2"
    printf '%s  %s\n' "$3" "$2" | sha256sum -c -
}
get artifacts/scripts/r0013as/n5.py n5.py 2cf14245f9344af37ec01cfaf4b9193bb124503c001be8bd110c134b8c3ce889
LC_ALL=C nice -n 19 ionice -c3 python3 -B n5.py /home1/chengkai/vd-tree/workspace/temp/pm0013-pkg.ZynOHK/000-N5-org.tizen.webserver
)
~~~

**Replacement package worker.** Per path, the reader checks the named CU, directory and producer in the measured ELF’s debug provider. Clang CUs and applicable driver invocations must end at the treatment level. Assembler scope must match across lanes. Each other C CU must match the same identified linker input bytes in both lanes. Unresolved provenance, a scope change, or a changed final option keeps the row on hold. A relative or implicit library input that the reader cannot bind remains visible in the packet. Only a passing worker canary unlocks further packages and Phase 3.

Attended native terminal. Same single low-priority worker, product validation, P4 ticket and manifest gates, sudo keepalive, admission and pkg lock. Allow hours for the roster and the existing 60 GiB free-space floor. Set PRODUCT_URL to a freshly approved Official Product when the previous publication expires.

~~~bash
(
set -euo pipefail
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013as-get.XXXXXX")
cd "$d"
p=841c514df4cfb648fe765b1846dd6125d75c02f2
get() {
    curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/$1" -o "$2"
    printf '%s  %s\n' "$3" "$2" | sha256sum -c -
}
export PRODUCT_URL="${PRODUCT_URL:-http://repos.vd.sec.samsung.net/priv/168.219.246.227:81/PRV/builds/b357/19486357/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261130.2/}"
get artifacts/scripts/r0013a/run.sh.txt run 5cd21856ecc762ca3837043e448dc10922480e64a09f30a7c85f5716ab3ff17f
bash run "$p" 2244083e457422c97d633cd433d99e9fbb8b48e48ce646efa40d366a5af45d52 pkg
)
~~~

## 3. Kernel compile gate

The current returned run is **t91RYR**. Its three jIM2Eg K1 perf-object selections passed comparison against the recorded A32 executable sections (traps 4, entry-armv 8, backtrace-clang 1). All three used perf config `2a316525…`. K4 stopped at Makefile line 23 before its first object. Gate total **3/6**. No fresh full A32 receipt, K4/K5 sizes, IRQ/uaccess object verdict or linked BLX/veneer evidence was produced. FiPrSQ was the earlier 0/6 run. [Terminal 2](../../artifacts/evidence/native-run-r0013ar-kernel-t91RYR-readback-libirloader-20261203.txt)

**Replacement attended kernel command.** The selector reports each matching per-object rule, controlling .config lines and status. Disabled sanitizer/coverage rules permit comparison with the generated Kbuild target and sibling commands. Active instrumentation, direct CFLAGS/AFLAGS overrides and unexplained differences still halt selection. The Thumb-only ARM return island now clears the local exclusive monitor with the dummy STREX at SP−4 before restoring the IRQ frame. The fast Thumb path retains its existing clear. The A32 preprocessor and executable-section gates run again on these exact bytes. Eight selector tests and two mixed-producer tests passed on Python 3.10.12. The build/size approval for the earlier pin and the previous A32 object result are historical; the replacement pin awaits PM review. [Two-instruction diff](../../artifacts/patches/kernel/thumb-small-stack-r0013as-delta.patch) · [Complete patch](../../artifacts/patches/kernel/thumb-small-stack-r0013as.patch)

One attended terminal and six or fewer cores. Each full lane admits at 105 GiB free storage and 32 GiB available RAM. Allow several hours for two controls, their fresh receipt, then K4 and K5. The launcher fetches pinned scripts and uses the validated Official Product.

~~~bash
(
set -euo pipefail
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013as-get.XXXXXX")
cd "$d"
p=841c514df4cfb648fe765b1846dd6125d75c02f2
get() {
    curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/$1" -o "$2"
    printf '%s  %s\n' "$3" "$2" | sha256sum -c -
}
export PRODUCT_URL="${PRODUCT_URL:-http://repos.vd.sec.samsung.net/priv/168.219.246.227:81/PRV/builds/b357/19486357/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261130.2/}"
get artifacts/scripts/r0013ap/kernel.sh run d38d5df28dfd44fbf350d74a39e13f4a68365accfaf11a15c0117016e1beb7f5
bash run "$p"
)
~~~

The object gate writes K4 return-path disassembly, relocations and relevant config rows before the full builds. On completion, use the linked K4 caller/body and veneer evidence with the exact printed WORKDIR. Verify the state switch at each caller of asm_store_regs_values and any veneer before board review. The board flash remains on hold; there are no new A lifecycle or B board observations in these readbacks. [Board review and path coverage plan](0013aq_reply.md)

## 4. FatLTO fixture L9iaOT

168 measured or explicitly skipped policy cells form **84 default/strict pairs**. Of those, 19 rejected both links with a qualified control, 34 were unavailable, and six accepted a default TEXTREL that `-z text` rejected. The other 25 pairs linked under both policies, including the autoload PIC controls that selected native code. The two newly demonstrated strict rejections were **llvm-plugin-bfd-dir, abs, shared and PIE**. Both selected IR. GNU-native and gcc-driver supply the other four. [Full matrix](../../artifacts/evidence/0013as/phase2.tsv) · [Link diagnostics archive](../../artifacts/evidence/0013as/L9iaOT-results.tar.gz)

Each cell below gives default/strict. I and N mean a successful clean IR or native link, T means a successful link with TEXTREL, x means the linker rejected the input, and s means the fixture skipped it after an unqualified PIC control.

| Route | Output | pic | abs | writable | rel | mov | tls |
|---|---|---|---|---|---|---|---|
| llvm-stock-bfd | shared | x/x | s/s | s/s | s/s | s/s | s/s |
| llvm-stock-bfd | pie | x/x | s/s | s/s | s/s | s/s | s/s |
| llvm-autoload-bfd | shared | N/N | s/s | s/s | s/s | s/s | s/s |
| llvm-autoload-bfd | pie | N/N | s/s | s/s | s/s | s/s | s/s |
| llvm-plugin-lib | shared | x/x | s/s | s/s | s/s | s/s | s/s |
| llvm-plugin-lib | pie | x/x | s/s | s/s | s/s | s/s | s/s |
| llvm-plugin-bfd-dir | shared | I/I | T/x | I/I | x/x | x/x | x/x |
| llvm-plugin-bfd-dir | pie | I/I | T/x | I/I | x/x | x/x | I/I |
| gnu-native | shared | N/N | T/x | N/N | x/x | x/x | x/x |
| gnu-native | pie | N/N | T/x | N/N | x/x | x/x | N/N |
| lld-native | shared | N/N | x/x | N/N | x/x | x/x | x/x |
| lld-native | pie | N/N | N/N | N/N | N/N | N/N | N/N |
| gcc-driver | shared | N/N | T/x | N/N | x/x | x/x | x/x |
| gcc-driver | pie | N/N | T/x | N/N | x/x | x/x | N/N |

| Unavailable pairs | Outputs | Inputs | Observed reason |
|---:|---|---|---|
| 12 stock BFD | shared and PIE | pic, abs, writable, rel, mov, tls | The implicit /usr/bin/../lib64/LLVMgold.so was absent. Both PIC policies failed for each output. |
| 12 explicit /usr/lib plugin | shared and PIE | pic, abs, writable, rel, mov, tls | The ARM ELF32 plugin could not load in accelerated x86-64 BFD. |
| 10 autoload | shared and PIE | abs, writable, rel, mov, tls | Both PIC policies linked and executed for each output, but the sentinel proved native selection. Dependent cells were skipped. |

On the accepted accelerator-plugin route, the linker named the failing relocation. Shared rel used R_ARM_REL32 against external pm_data, mov used R_ARM_MOVW_ABS_NC, and local-exec R_ARM_TLS_LE32 was disallowed in a shared object. PIE TLS linked. In the lld PIE results, abs/rel/mov previously verified as copy relocations still passed `-z text`. Copy-relocation policy remains a separate measurement.

**BFD autoload result.** The verbose driver line shows the wrapper’s input. The before/after pair shows that it removed the explicit missing plugin and its CPU plugin option. PID 2914872 then ran /usr/bin/ld.bfd. Its loader trace contains no mapped LLVMgold, and the output identified the native sentinel. The previous “mentions” check matched the echoed incoming argv. The “no LLVMgold” line came from the independent gnu-native trace. The formatter now distinguishes each real linker PID from the driver and shell. The qualified explicit route used the x86-64 plugin behind the accelerator’s bfd-plugins symlink. Omitting the driver option alone lost IR selection in this fixture. [Exact post-strip argv, line 245](../../artifacts/evidence/0013as/llvm-autoload-bfd-default-shared-pic.log#L245)

## Evidence integrity

- `f7ed51fb024e83f6919443426fd001a80099ea09663d8b5a6c12f303e076bda0` [native-run-r0013ap-fixture-L9iaOT-pkg-ZynOHK-20261203.txt](../../artifacts/evidence/native-run-r0013ap-fixture-L9iaOT-pkg-ZynOHK-20261203.txt)
- `6c0e76701e6d83b1459f3587739d9d3ed37da16a1f5ac326c27d4fb4f36020b0` [native-run-r0013ar-kernel-t91RYR-readback-libirloader-20261203.txt](../../artifacts/evidence/native-run-r0013ar-kernel-t91RYR-readback-libirloader-20261203.txt)
- `ab5c56be35faff836f6c51bf7ed0616702d24b218b2687237a42f0a03c80a6d0` [L9iaOT-results.tar.gz](../../artifacts/evidence/0013as/L9iaOT-results.tar.gz)
- `c11344b661b1cbfe640b877953c6f598ad1dca2146a9ef3d5853abef7537f35b` [operator-pages.txt](../../artifacts/evidence/0013as/operator-pages.txt)
- `6b89b16090d7439ad120a1b1e458bc4476f4c452ce8bc957b5166e24fcc8a2a5` [operator-producers.txt](../../artifacts/evidence/0013as/operator-producers.txt)
