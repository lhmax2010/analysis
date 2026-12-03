# 0013au · PM review packet · 3 December 2026

## Terminal A · builds complete · Thumb-2 board gate open for review

All six object compiles passed. K1’s four executable sections in traps.o, eight in entry-armv.o and one in backtrace-clang.o matched the measured A32 control. K4 compiled the same three objects. KASAN was disabled, making the traps.o sanitizer exception inert. Compile-gate receipt `c03aaa4c46a570a00917463581783eea7a94cadce2ed7fa3b5601f8a9808990f`. Both full K1 builds exited 0 and produced the same metrics below. Fresh A32 receipt `27cab64800bbd06ebd6d185ea897ab627b0a082e37f65ef392b1a74685f39c29`. [XT5X6I transcript](../../artifacts/evidence/0013au/terminal-replay-page.txt)

| Metric | K0 A32 reference | K1 A32 receipt | K4 Thumb | K4 − K1 | K5 Thumb + outlining | K5 − K1 |
|---|---:|---:|---:|---:|---:|---:|
| .text B | 8,564,600 | 8,214,312 | 5,698,252 | −2,516,060 | 5,542,596 | −2,671,716 |
| Image B | 11,348,644 | 10,996,388 | 8,727,192 | −2,269,196 | 8,678,040 | −2,318,348 |
| zImage B | 5,326,464 | 5,449,304 | 4,965,264 | −484,040 | 5,065,608 | −383,696 |
| Outlined helpers | 0 | 20,324 | 0 | −20,324 | 13,290 | −7,034 |

Against K0, K4 saves 2,866,348 B .text, 2,621,452 B Image and 361,200 B zImage. K5 saves 3,022,004 B, 2,670,604 B and 260,856 B respectively. K5’s zImage is **100,344 B larger than K4’s** even though K5’s .text is 155,656 B smaller.

| Linked static check | K4 | K5 |
|---|---|---|
| S1 | REVIEW, 0 reachable helpers | **FAIL**, 119 reachable helpers, 64 undecoded helper instructions |
| S4 | REVIEW | REVIEW |
| S9 | PASS, one dump edge, no thunk flagged | PASS, one dump edge, no thunk flagged |
| S11 | PASS | REVIEW, 115 system-state entries |
| Patched return / entry-return | REVIEW / REVIEW | REVIEW / REVIEW |

K4’s entry object masks IRQs with `cpsid i` before choosing the return. Its fast path clears the monitor with `strex` then restores the saved state with `rfeia sp!`. The ARM boundary block loads SPSR from r5, computes `sp-4`, executes `strex r1,r2,[r0]` and returns with the exception form of LDM. The saved PSR supplies the restored T and I bits. The captured config shows TRACE_IRQFLAGS_SUPPORT, IRQSOFF_TRACER off and ARM_PAN off. The custom tails contain no trace-hardirqs call or uaccess transition. The object alone does not establish live runtime state. The linked classifier still reports the sole do_stackoverflow caller unproved in both lanes. Board flashing requires a separate PM decision. [Object disassembly and config](../../artifacts/evidence/0013au/K4-return-state.json) · [Exact patch](../../artifacts/evidence/0013au/thumb-stack.patch)

## Terminal C · protector strength

The Official LLVM root compiled identical sources with the published Clang and common flags at `-Os`. The saved cc1 commands show protector levels 1 and 2. The real CU measurements used the respective webserver build’s source, working directory and driver arguments with the selected protector appended last. Counts are ARM call relocations to the fail routine. [Decoded compiler commands, object hashes, functions and calls](../../artifacts/evidence/0013au/replay.json)

| Source | Weak .text B | Strong .text B | Δ B | Weak → strong fail sites | Newly instrumented functions |
|---|---:|---:|---:|---:|---|
| Representative scalar.c | 40 | 96 | +56 | 0 → 1 | address. The scalar-only leaf stayed clear |
| Representative buffer.c | 104 | 160 | +56 | 1 → 2 | small. The 64-byte buffer in large already qualified |
| Representative array.c | 44 | 100 | +56 | 0 → 1 | integers |
| Webserver server.c, baseline at -O0 | 23,720 | 23,808 | +88 | 2 → 3 | daemonize |
| Same server.c, treatment at -Os | 16,268 | 16,436 | +168 | 2 → 5 | daemonize and local fortified fprintf and printf wrappers |

In both real builds, the weak sites were server_main and server_oneshot_init. The measured object cost was **+0.37% at -O0 and +1.03% at -Os**. buffer.c and Tizen/main.cpp each had two candidate argv records and were excluded. In the retained N5 DWARF in each lane, 68 of 77 Clang CU records explicitly specify strong (62 liblighttpd, two webserver, four libwebconv). The other nine omit an explicit protector. An actual default change could leave the explicitly strong CUs unchanged. [Terminal summary](../../artifacts/evidence/0013au/terminal-replay.txt) · [N5 CU evidence](../../artifacts/evidence/native-run-r0013as-n5-packet-lp39yrwb-20261203.txt)

**PM finding.** GCC build.conf line 382 selects strong. The Official build.conf selects basic protection for Clang at line 210 and strong for GCC at line 217. Line 459 composes the common flags. The two roots have the same GCC-only force script. The representative replay demonstrates a mechanism for losing protection in address-taken scalars and small arrays, and the real CU demonstrates a size and coverage effect. The retained debuginfo search yielded no matched per-CU flags for the sampled losing image binaries. Those binaries’ individual flag delivery and qualifying functions remain unresolved. The wrapper hypothesis is withdrawn. [Verified cause transcript](../../artifacts/evidence/native-run-r0013at-guardsample-causes-20261203.txt)

**Image impact.** The 596 paths that lost a fail reference form the recovery population. A count between zero and 596 is compatible with the evidence. The actual webserver sample had a fail reference at both levels, so using its new sites as recovered ELFs would give a false estimate. For scale only, a scenario in which all 596 paths newly instrument exactly one function at 56 B would add 33,376 B in that cohort. This excludes new checks in already protected ELFs, differences in section layout and linker folding. An expected recovery count and image-wide .text delta await matched linked measurements. The sample command below draws six paths each from the 596 and the other 4,197 Official paths, before rebuild outcomes are known. It weights by stratum size and reports incomplete coverage if a draw lacks qualified evidence. Package measurements keep the published build.conf untouched and exercise the optional Clang flag macro in a private measurement spec. Packages that discard optflags are part of the sample. No OBS change is requested.

## RELRO, immediate binding and FORTIFY

Both build configurations explicitly request `-Wl,-z,relro,--as-needed` and `-Wp,-D_FORTIFY_SOURCE=2`. Neither quoted common line requests `-z now`. Protector strength selects canaries independently of these linker and header mechanisms. The hash-qualified readback covered **62 distinct paths**. [All path pairs and import changes](../../artifacts/evidence/0013au/terminal-paths.txt)

| Marker | What the paired images establish | What remains unresolved |
|---|---|---|
| GNU_RELRO, 28 losses | 27 have PT_DYNAMIC on both sides. glibc_post_upgrade has none on either side. Both sides’ static/dynamic classification is unchanged | Effective final linker, flags, linker script and eligible sections per package |
| BIND_NOW, 2 losses | libaudio_ctrl_setting.so.0.0.0 and libwidget_viewer_dali.so.1.4.12 are dynamic in both builds and lose both RELRO and NOW | Source of immediate binding in GCC and its absence in LLVM |
| Fortified import, 34 losses | All 34 are dynamic in both builds. 26 import at least one ordinary counterpart on LLVM. The remaining eight show no ordinary spelling for the removed checks. Both libir copies switch to ordinary memcpy, realpath and strncat imports | Whether the affected calls had level 2 active, the effective optimization level, and whether the compiler inlined, proved or omitted each check |

The ordinary import shows that the symbol exists somewhere in the ELF. Matching call sites would require source or disassembly attribution. The common policy rules alone cannot distinguish overridden flags from linker layout and compiler/header differences.

## Native commands for PM review

All commands run from the native operator terminal. Only the workstation publishes scripts. The active worker uses `0a0b30b`; the alternatives below start fresh jobs. Only one package job may hold the package lock. Keep the validated PRODUCT_URL from the approved run or supply a validated new Official Product on Base 20261113.1.

**Conditional legacy P4 fallback.** Only use after a staging error specifically rejects `p4 print -B 0`. The default approved run stops at staging. In the fallback, a regular fstat `utf8` or `utf8+...` file qualifies only if exactly three bytes oversized, beginning EF BB BF, and its remaining bytes match the fstat size and MD5. Correct files, symlinks and other file types are preserved. The full filename, digest, size and mode gate then runs. The fallback passed fixtures for executable UTF-8, existing BOMs, binary/text, incorrect payloads and unchanged canonical bytes.

```bash
(
set -eu
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013au-legacy.XXXXXX"); cd "$d"
p=aadec89a8378fdd8851f5880f09a414610861b75
curl -fsSL --retry 4 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013a/run.sh.txt" -o run
printf '%s  run\n' 5cd21856ecc762ca3837043e448dc10922480e64a09f30a7c85f5716ab3ff17f | sha256sum -c -
P4_UTF8_FALLBACK=1 bash run "$p" 6bbfc1731db78f01c87b1e9b8f4a08f4fbca701eb9cac3bb5e6376b72ffdd8d0 pkg
)
```

**Phase 3.** Run one source pair after the approved worker releases its lock. The command starts with bluetooth-frwk-service, the observed TEXTREL owner. The hashed PGkEE0 archive gates entry. Baseline and strict lanes use the same source. The strict lane expands the trial link macro for Clang final links and appends `-z text` to intercepted direct final linker calls. Keep response files, absolute tool paths that bypass capture, static archives without a selected consumer, and unmatched installed outputs under review. Check the final link argv, producer argv, selected object or member, relocation, target section and installed ELF before attributing a failure. Track PIE COPY exposures separately. The wrapper emits per-source diagnostics and the terminal page export, even for partial builds. A source-gate failure stops earlier. [Trial instrumentation](../../artifacts/scripts/r0013au/phase3.py.txt)

```bash
(
set -eu
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013au-trial.XXXXXX"); cd "$d"
p=651b1a50d234dba46b1e96bc916bb80eddd6461a
curl -fsSL --retry 4 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013a/run.sh.txt" -o run
printf '%s  run\n' 5cd21856ecc762ca3837043e448dc10922480e64a09f30a7c85f5716ab3ff17f | sha256sum -c -
PM13_PHASE3_PACKAGE=bluetooth-frwk-service bash run "$p" dee79eecfa5afc5a1ef271dfa799dc98a11282b229676bf4b72545e5aa5abf46 pkg
)
```

Remaining inventory arguments are nnstreamer-devel-static, nnstreamer-single-devel-static, tensorflow2-lite-devel, ci-data-devel, vd-tpk-backend-smoke-tomato, compiler-rt, glibc-devel, gcc, gst-ffmpeg and capi-base-common-devel-static. For providers whose RPM contains only archives, the consumer link and selected member remain required evidence. Experimental build roots are retained for attribution. Use the shared 60 GiB admission floor and allow for two private roots for each pair. Runtime depends on source and dependencies, from minutes to hours per source.

**Read-only impact draw and estimate.** One CPU, local census reads, seconds, no sudo or GBS. For each sampled owner, use the trial launcher above with `PM13_SSP_PACKAGE=<sampled owner>` in place of `PM13_PHASE3_PACKAGE=...`. The same launcher accepts org.tizen.webserver as an additional descriptive package sample. Re-running the draw reads completed pairs. It compares the baseline .text bytes and fail marker with the exact Official ELF, counts paths once and weights only complete strata. The mechanism replay has no package-to-image identity prerequisite.

```bash
(
set -eu
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013au-impact.XXXXXX"); cd "$d"
p=651b1a50d234dba46b1e96bc916bb80eddd6461a
for f in r0013at/summary.py r0013au/impact.py; do curl -fsSL --retry 4 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/$f" -o "${f##*/}"; done
printf '%s\n' 'bf3816867284ec58af4741188308612d467d924706e12b5db4f07ebc825dad7c  summary.py' '051a595bc23cba21d389c4a5e38fb4c2f5781fdbd39bcfa7de5fb1ad94c2f7cd  impact.py' | sha256sum -c -
LC_ALL=C TMPDIR="$d" nice -n 19 ionice -c3 python3 -Bu impact.py
)
```

**N5 and receipt.** PM accepted the four-ELF package result including its unit-test RPM, −263,168 B .text (−15.51%) and −432,084 B file size. SQLite object SHA-256 starts `7c06710e` and its bytes match across lanes. ABI and runtime remain open. The original 6,226-byte review attachment SHA-256 is `8056bf4613eb82a0749551c5c48192c9ad4e9ba7f12e202fb008c8282ef7622e`. The 46,911-byte compiler JSON, 23,395-byte return-state JSON and 7,144-byte patch were decoded and verified on the workstation. [Archived terminal evidence](../../artifacts/evidence/0013au/)
