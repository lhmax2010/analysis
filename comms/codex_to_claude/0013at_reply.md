# 0013at · 3 December · PM review

**The SQLite object used in the final link is byte-identical in the two 2nlPFS builds.** The mixed-toolchain N5 measurement is **−263,168 B of .text (−15.51%)** across four matched RPM paths. The former gate required intermediate and installed build IDs to match. Both lanes violate that assumption. The worker can now verify the final link, archive member and installed CU separately. PGkEE0 has now issued PKG_CANARY PASS. The Phase 3 prerequisite is satisfied. The trial itself has no result yet. [Operator link and member evidence](../../artifacts/evidence/0013at/sqlite-members.txt)

## PGkEE0 · verified worker result

The canary reproduced the same .text and file deltas after all 416 webserver source entries passed. The returned CU proof has five invariant foreign records and zero unproved. SQLite accounts for 1,101,644 executable-section bytes in the invariant input object. The canary row is `MEASURED_ABI_REVIEW`; all four ELF paths still require ABI review and board runtime is pending.

The 104-entry worker exited with code 2 at the source check for the second package, vulkan-validation-layers. Of its 714 source entries, only tests/unit/shader_object.cpp differed. Its P4 type is utf8. The staged file begins with EF BB BF, has zero CRLFs and measures 310,932 B. Dropping that prefix gives 310,929 B and MD5 `308218275e6a0634d2261b2bfb8f46d1`, exactly the revision-12913071 depot values. Vulkan never entered GBS. All three transport-page digests and the complete 788,480-byte tables tar verified against SHA-256 `d2496a54bdbdc6ed297607dd037ed1227a08fc1563b2379d9299397a30d7e474`. [Original terminal output](../../artifacts/evidence/0013at/PGkEE0-terminal.txt) · [BOM probe and pages 2–3](../../artifacts/evidence/0013at/PGkEE0-pages-2-3.txt)

The replacement worker requests `p4 print -B 0` for the pinned base revision and each shelf. The source gate still compares every staged name, size, type and digest. The Python 3.10 fixture covered both print paths, rejected a prefixed file and rejected an equal-size content change. Native validation on the installed P4 client awaits PM review and a fresh worker run. [Perforce print options](https://help.perforce.com/helix-core/server-apps/cmdref/current/content/CmdRef/p4_print.html)

## Native commands for PM review

**Replacement package worker.** One attended terminal. The validated Official Product may be supplied in PRODUCT_URL. The worker retains the pinned shelves receipt and P4 file proof, P4 ticket, sudo keepalive, package lock, single-worker admission and wrapper-transparency checks. It starts a fresh run, repeats the webserver canary, then verifies Vulkan before compiling it. Allow hours, at least 60 GiB initially and the existing per-lane RAM admission.

~~~bash
(
set -eu
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013at-get.XXXXXX"); cd "$d"
p=0a0b30b0b67b5c7d5f583c6d7828e8cf8f0a2c70
get() {
    curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/$1" -o "$2"
    printf '%s  %s\n' "$3" "$2" | sha256sum -c -
}
get r0013a/run.sh.txt run 5cd21856ecc762ca3837043e448dc10922480e64a09f30a7c85f5716ab3ff17f
bash run "$p" d0a2787b8aa78748e1cbca31446db2726bd3a5e59bf5223e8e6ee6f98d8cdac8 pkg
)
~~~

**Retained delivery proof.** Seconds to minutes, one process at idle I/O priority, a few MiB of temporary output, no GBS or build lock. This rechecks both lanes using their original four installed debug providers. It emits a printable N5 packet.

~~~bash
(
set -eu
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013at-get.XXXXXX"); cd "$d"
p=0fa938abc1677b42885c22079c2f86c01548fecc
get() {
    curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/$1" -o "$2"
    printf '%s  %s\n' "$3" "$2" | sha256sum -c -
}
get r0013as/n5.py n5.py 41eb97d97a5be0130323e66797f37cbb8cf2ffb8f0324815fb7f23faa2b083e9
get r0013at/sqlite.py sqlite.py c8a902355f228fb77ce8958e077bc0f3845aed15c34a49144009fff9bae1b24f
LC_ALL=C nice -n 19 ionice -c3 python3 -B n5.py /home1/chengkai/vd-tree/workspace/temp/pm0013-pkg.2nlPFS/000-N5-org.tizen.webserver
)
~~~

**Hardening owner summary.** Reads the retained authenticated census using one low-priority process. Prints up to 95 lines including the errors. AhRF8Q has already returned the full groups and example paths. [Complete output](../../artifacts/evidence/0013at/owner-summary.txt)

~~~bash
(
set -eu
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013at-get.XXXXXX"); cd "$d"
p=c5f6392bba4d9c6bda1695a8c131412f59540d0c
get() {
    curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/$1" -o "$2"
    printf '%s  %s\n' "$3" "$2" | sha256sum -c -
}
get r0013at/summary.py summary.py bf3816867284ec58af4741188308612d467d924706e12b5db4f07ebc825dad7c
LC_ALL=C nice -n 19 ionice -c3 python3 -B summary.py
)
~~~

**Package flag attribution.** Read-only, idle I/O, no build lock. Validates the measured ELF hash, matches debuginfo by build ID, and reports CU options for examples in the five leading owners plus soc-ir-interface. It also records spec/build-system flag handling, retained argv, compiler wrappers and published policies. Results with no matching debug provider or argv remain unclassified. It may download debug RPMs from the pinned repositories; allow minutes to tens of minutes and workspace proportionate to them.

~~~bash
(
set -eu
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013at-get.XXXXXX"); cd "$d"
p=83535486846f0f660bcf760db0fb2f5040dbe4c7
get() {
    curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/$1" -o "$2"
    printf '%s  %s\n' "$3" "$2" | sha256sum -c -
}
get r0013at/causes.sh run 2ceba6226a0b040ef5c0e6574f6db264ec085aeeaf54b650a3c21d03713ebd82
bash run "$p"
)
~~~

**Controlled CU recompile.** One attended terminal. The probe waits for the package lock, admits 60 GiB free disk and 20 GiB available RAM, and uses one CPU with idle I/O. It requires a live approved Official Product, published coreutils SRPM and sudo for GBS. It builds in an isolated workspace root. It checks /usr/bin/cat against the Official image hash, repeats the package's cat.c compile, and adds the strong protector for the third object. The three objects and actual driver arguments stay in the workspace. An existing protected baseline, a different repeated object, LTO-only output, or an unobserved compile cannot establish a newly inserted check. For a valid native object use the relocation counts to __stack_chk_fail and __stack_chk_guard, the executable-section size and the recorded cc1 invocations. This is a single-package experiment using the captured Product build.conf with Official Base dependencies. Actual Base-build flags must be compared separately. Estimated duration tens of minutes once admitted. Local validation used Python 3.10.12 and a real Bash 3.2.57 interpreter with a recorded ARM-object fixture.

~~~bash
(
set -eu
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013at-get.XXXXXX"); cd "$d"
p=4a94e6ab8d0ca1798f8af1531fac229a61026e5d
get() {
    curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/$1" -o "$2"
    printf '%s  %s\n' "$3" "$2" | sha256sum -c -
}
get r0013at/guard-sample.sh run 37899bd1465d2a1dd3df4e4a043a5c8e34d2f8afa545b03015dc4b8c7d6e3d3a
bash run "$p"
)
~~~

## N5 attribution

| Evidence | Baseline | Treatment |
|---|---:|---:|
| Clang driver options after excluding configure probes | 129 × -O0, 5 default | 134 × -Os |
| Final Clang CU option | 77 × -O0 | 77 × -Os |
| GNU assembler / glibc startup / bundled SQLite CUs | 10 / 4 / 1 | 10 / 4 / 1 |
| Sum of .text in four matched ELFs (B) | 1,696,540 | 1,433,372 |
| Sum of file lengths (B) | 2,511,792 | 2,079,708 |
| SQLite archive member (B, includes debug info) | 3,278,724 | 3,278,724 |

Both final liblighttpd.so link commands name output/Tizen/intermidiates/sqlite/libsqlite3.a. The sole member and its adjacent loose sqlite3.o each hash to `7c06710ef6db03431c1b63a51837d687882d39861914285ef4dca4ec286985ae`. The archive hashes differ. The checked-in SQLite object has a different digest and did not supply this input. The installed DSO debug provider identifies sqlite3.c as GNU C17 14.2.0 at -g3 -O0 -fPIC. Intermediate/installed IDs are e4a42587…/78754adc… in baseline and 37434704…/b228279f… in treatment. The specific packaging step changing the IDs remains unknown.

The treatment changed 77 Clang CUs; SQLite contributed zero change in input bytes. The reported difference includes final linking and layout across all four ELFs, including the unit-test RPM. It is a package measurement, with no per-function subtraction for SQLite. Total file length fell 432,084 B. The comparator also flagged all four ABI paths, and runtime remains pending. The Official-configuration baseline is a source-verified replay. The historical production build log was unavailable. [2nlPFS tables](../../artifacts/evidence/native-run-r0013as-pkg-2nlPFS-20261203.txt) · [HQ 06 notes](../../reports/weekly/2026-11-27/06-rev5-followup-0013ap.md)

## Hardening evidence for PM

Across 4,790 matched ARM-loadable paths, 596 went from a visible stack-fail reference to no visible reference. Another 16 retained only a guard reference; 77 gained a fail reference and nine went from guard-only to none. Coreutils (40), pulseaudio (33), util-linux (24), abseil-cpp (23) and systemd (18) account for 138 of 596. The 30 largest owner groups account for 282. The GCC image contained 4,796 ARM-loadable ELFs, 3,854 with fail references; Official had 4,793 and 3,319 respectively. No verified Custom extraction was available. These measurements leave the affected CUs’ effective flags and the number of functions instrumented unresolved. [Native census](../../artifacts/evidence/native-run-r0013as-terminalC-n5-hardening-20261203.txt)

| Matched-path marker | Losses | Gains | Loss detail |
|---|---:|---:|---|
| PT_GNU_RELRO | 28 | 23 | 19 owner groups including unknown; zip 4 and keyutils 3 |
| Immediate binding | 2 | 0 | ais-control-settings and libwidget_viewer_dali; both also lost RELRO |
| Fortified import | 34 | 179 | 26 owner groups including both installed libir copies |

Both errors concern /zone/securezone/rootfs/usr/apps/sim/sim_watchdog.conf, once per image. readelf reported oversized section-header entries, a 234,511,680-byte section table past EOF and a program-header count of 0x2323. Both records remain outside classified coverage. [Owner groups, paths and diagnostics](../../artifacts/evidence/0013at/owner-summary.txt)

The retained GCC wrapper appends -fstack-protector-strong, --param=ssp-buffer-size=4 and -Wp,-D_FORTIFY_SOURCE=2 to ordinary user-space GCC calls. The wrapper text does not establish RELRO injection. The LLVM optflags in the retained configuration specify -fstack-protector. Possible contributors include dropped package flags, basic versus strong protection, other guard access modes, and changes in optimized functions that qualify. Separately verify the linker argv for RELRO/NOW and the effective preprocessor definition, optimization and fortified call sites for FORTIFY. A producer with incomplete arguments cannot prove omission. The two libir paths represent one runtime payload. No cause has been established for the 596 paths as a group. [Wrapper text](../../artifacts/evidence/native-run-r0007-gcc-force-wrapper-20261120.txt) · [Previous policy comparison](0007_reply.md)

If paired CUs demonstrate that user-space Clang lost the intended policy, PM and the OBS operator can review a driver rule scoped to hosted target builds with separate compile/preprocess and link conditions. Exclude kernel and bootloader builds explicitly, including assembly-only, -ffreestanding and -nostdlib invocations and their associated compile phases. Test one package under the candidate policy, verify the option and affected functions, inspect final ELF markers, and run its ABI/runtime checks. Test excluded kernel, bootloader and freestanding commands for unchanged argv and outputs. A blanket clang.cfg default cannot express all those conditions. No policy change has been applied.

## Other gates and integrity

Terminal A’s new A32 receipt, K4/K5 measurements and linked interworking evidence are outstanding. Thumb-2 remains approved for builds and size measurement only. PM accepted the Thumb-only STREX, config-qualified per-object rules and 168-cell FatLTO matrix.

All four original attachments were verified byte-for-byte. The two-page 2nlPFS tar is 491,520 B, SHA-256 `e34b0d5c849579f271f9594224ee568f749ba31b86e10618d1f09dba6117bf1c`. Its n5-cu-proof.json and the lp39yrwb packet decode to the same 274,312 bytes, SHA-256 `43a54c11388c2612a0fb1c2059e73c0188c433c0bc9eb415f1d3e8e9bb5be02d`.

- `06014be49c88d30af70a7db61b99506a4dd35fc918280889db010869f0443caf` [native-run-r0013as-n5-packet-lp39yrwb-20261203.txt](../../artifacts/evidence/native-run-r0013as-n5-packet-lp39yrwb-20261203.txt)
- `47aecc279bf322e59baf598ceecb57defba26ced975e4422fee9a09981b2c638` [native-run-r0013as-pkg-2nlPFS-20261203.txt](../../artifacts/evidence/native-run-r0013as-pkg-2nlPFS-20261203.txt)
- `88196a9ae5988a3130f9774bad403b4f213a127c3829e8cbac6b5a81cf251c27` [native-run-r0013as-pkg-2nlPFS-tables-part2-20261203.txt](../../artifacts/evidence/native-run-r0013as-pkg-2nlPFS-tables-part2-20261203.txt)
- `7f1bf24c5065ba4e39c8a24ad047571203d8a6b9f5b069346476d1bf3465ff58` [native-run-r0013as-terminalC-n5-hardening-20261203.txt](../../artifacts/evidence/native-run-r0013as-terminalC-n5-hardening-20261203.txt)
