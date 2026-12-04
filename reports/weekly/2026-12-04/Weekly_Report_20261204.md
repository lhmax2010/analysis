# Tizen LLVM Adaptation — Weekly Report (4 Dec 2026)

Dec 4, 2026 · @Hao

Live doc: https://claude.ai/artifact/D2btDzibCNJeHfkKSaKSsR (backup copy, rev 27)

## Summary

The Thumb-2 kernel removes 2.5 MB of code, the webserver `-Os` fix cuts its code by 15.5%, and we found why the LLVM image lost stack protection in 596 binaries: one line in the Official LLVM build.conf, with a small measured fix cost. The GCC vs LLVM comparison goes into the director report on 10 Dec, once the board results for all five images are final.

| Method | Result this week | Verification level | Next step |
| --- | --- | --- | --- |
| Kernel Thumb-2 (K4) | `.text` −2,516,060 B and zImage −484,040 B vs the MLGO + `-moutline` kernel; 0 outlining helpers | Local build; A32 control shows the build method changes only the timestamp and build-id | 4 review items and a stack-extension test plan, then flash |
| Kernel Thumb-2 + outlining (K5) | 119 reachable helpers in boot-critical code; zImage +100,344 B vs K4 | Static gate S1 failed | **Closed, negative** |
| N5 webserver `-O0` → `-Os` | `.text` −263,168 B (−15.51%); ELF files −432,084 B across 4 ELFs | Matched package rebuild; source checked file by file against Perforce | ABI review, board runtime |
| Hardening parity (stack protector) | Root cause: Official LLVM build.conf line 210 uses `-fstack-protector`; GCC used `-fstack-protector-strong`. 5/5 sampled binaries regain the check with `-strong`, +31,838 B `.text` over 118 package ELFs | Census of 4,790 matched paths + paired rebuilds | 1 more sampled build (libgrpc); build.conf decision |
| LTO non-PIC (HQ PIC design) | Phase 1: 1 TEXTREL in the image, pre-existing. Phase 2: 168 link cells; `-z text` rejects all 6 default TEXTREL links | Image scan + linker fixtures | Phase 3 package trial (bluetooth) |
| libir duplicate install | 60,570 B saved by installing libir.so as a symlink | The two files differ only in the debug-link section | Propose to the package owner |
| OBS LLVM base | MLGO runtime objects rebuilt (models unchanged), committed as rev 13 | Diff reviewed file by file | Codegen-identity check before any QB uses it |

## 1. Kernel: MLGO, `-moutline` and Thumb-2

The Thumb-2 kernel (K4) is the largest kernel saving found so far: 2.5 MB less code than the current MLGO + `-moutline` kernel. Combining Thumb-2 with outlining (K5) failed the boot-safety gate and is closed. All sizes are from local builds of the same kernel source.

| Kernel lane | `.text` (B) | Image (B) | zImage (B) | Outlined helpers | Status |
| --- | --: | --: | --: | --: | --- |
| K1 · A32, MLGO + `-moutline` | 8,214,312 | — | 5,449,312 | 20,324 | On board as B/D |
| K4 · Thumb-2, MLGO | 5,698,252 | 8,727,192 | 4,965,264 | 0 | Built; flash gated |
| K5 · Thumb-2, MLGO + `-moutline` | 5,542,596 | 8,678,040 | 5,065,608 | 13,290 | Closed, negative |

- **K4 vs K1:** `.text` −2,516,060 B, zImage −484,040 B. The Samsung VDLinux stack-overflow code was ported to Thumb-2 (return path mirrors the upstream v6.12 exit; the ARM boundary path keeps its exclusive-monitor clear).
- **A32 control:** the same patched build with Thumb-2 off differs from the original only in the build timestamp and build-id, so the patch changes nothing for the current ARM kernel.
- **K5:** saves 155,656 B more `.text` than K4, but 119 outlined helpers are reachable from boot-critical code (gate S1) and the zImage is 100,344 B larger. Not pursued.
- **K4 flash gate (open):** (a) the linked `do_stackoverflow` caller, (b) the per-call-site interworking of `asm_store_regs_values`, (c) the S1/S4 review items, (d) a board test plan for stack extension.
- **MLGO:** customized models remain smaller than Official (C vs A Image −263,728 B). Board performance for MLGO and `-moutline` comes from the B, C and D runs next week.

## 2. User space

The webserver `-Os` fix is the first verified package result of the option work; user-space Thumb-2 and `-moutline` have pilot evidence but no image build yet, and they are next week's main goal (section 6).

| Method | Result | Verification | Status |
| --- | --- | --- | --- |
| N5 `-O0` → `-Os`, org.tizen.webserver | `.text` 1,696,540 → 1,433,372 B (−15.51%); ELF files −432,084 B; 4 ELFs incl. unit tests | Matched rebuild; 416 source entries checked against Perforce | ABI review and board runtime open |
| N1 Thumb-2 user space | AVControl `.text` −40.1% (27 Nov). 480 ARM-mode files in the Official image | File measurement + static gates C1–C8 | Image QB next week |
| R5 `-moutline` user space | 2 packages: `.text` −16.5%, unwind tables +21.6% (11 Nov sample) | Sample builds | Image QB next week |
| libir duplicate | libir.so and libir.so.1 differ only in `.gnu_debuglink`; a symlink saves 60,570 B | File comparison | Ready to propose |
| R7 RELR | Estimated −18.0 MB of relocation tables over 4,793 ELFs | Static estimate; glibc 2.40 supports RELR | 3-package trial |
| N4 LTO (80 packages), R1–R4, R6 | No new measurement | — | After the package worker is stable |

The webserver finding matters beyond its size: the Official build compiles 129 of its 134 Clang commands at `-O0`, and its bundled SQLite is built by GCC at `-O0 -g3` in both builds. The package worker also gained three source-check fixes this week (P4 path escapes, UTF-8 BOM, symlink targets), so the ranked `-O` level and LTO builds can now run.

## 3. Memory and stability: LTO non-PIC fallback

The shipped image has only one text relocation, and adding `-z text` to the link would reject every new one our fixtures can produce. Text relocations turn shared code pages into private dirty memory, which matters on a 1 GB board.

| Phase | Scope | Result | Status |
| --- | --- | --- | --- |
| 1 · Image scan | 4,793 ELFs in the Official image | 1 TEXTREL (bt-service, also in GCC), 26 read-only dynamic relocations, 0 local-exec TLS in DSOs — identical to GCC | Closed |
| 2 · Linker fixtures | 7 routes, 168 cells, 84 default/strict pairs | 6 default links produce TEXTREL; `-z text` rejects all 6. lld PIE uses copy relocations instead | Closed |
| 3 · Package trial | bluetooth-frwk-service with `-z text` | Source check passes; the package compiles in `%prep` (no `%build` section), which needed a new trial method. The unmodified build reproduces the image's TEXTREL; with -z text the link is rejected, as intended. The input that carries the relocation is not yet identified | Open |

**Toolchain defect found:** the Clang driver's implicit LTO plugin path (`/usr/bin/../lib64/LLVMgold.so`) does not exist in the build root, and the BFD plugin symlink points to an x86-64 plugin installed by the cross-acceleration package. GNU ld therefore loads no LLVM plugin and links native code only. This needs a fix in the toolchain packaging.

**Finding:** because bt-service compiles in `%prep`, it does not receive the distro flags: all 59 bt-service compiles run at -O2 with -fPIC/-fPIE and no stack protector, instead of the distro -Os and -fstack-protector. The objects are already PIC, so the TEXTREL comes from another link input; the next step finds it from the link map.

## 4. Hardening parity with GCC

The LLVM image lost the stack-protector check in 596 binaries because the Official LLVM build.conf (line 210) sets `-fstack-protector`, while the GCC build.conf (line 382) sets `-fstack-protector-strong`. The fix is a one-line build.conf change; its measured cost is small.

| Check | Result |
| --- | --- |
| Census, 4,790 matched paths GCC → LLVM | 596 binaries lost the stack-fail reference; 77 gained it |
| Mechanism (server.c) | `-O0`: 2 → 3 protected functions, +88 B; `-Os`: 2 → 5, +168 B |
| Sampled loss paths rebuilt with `-strong` | 5/5 measured regain the check (pathchk +200 B, tac +272 B, libroot-app-parser +72 B, libgstjoin +108 B, pam_warn +36 B); 1 pending (libgrpc) |
| Package `.text` cost of `-strong` | +31,838 B over 118 ELFs in coreutils, app-context-mgr-parser, nnstreamer-misc and pam-modules-extra |
| RELRO / BIND_NOW / FORTIFY, matched paths | RELRO 28 lost, 23 gained; BIND_NOW 2 lost; FORTIFY 34 lost, 179 gained — cause attribution open |

The compiler wrapper was ruled out as the cause: `gcc-force-options` is identical in both build roots. **Decision needed:** change build.conf line 210 to `-fstack-protector-strong`. Image-wide cost is not yet estimated.

## 5. HQ tables

Four of the five HQ tables have new data this week; the LTO table (05) is unchanged because no ranked package build has run yet. The updates below are this week's revisions.

| HQ table | Last revision | This week | Still open |
| --- | --- | --- | --- |
| MLGO kernel comparison | 4 Dec | K4/K5 Thumb-2 lanes added (section 1); G vs A–D comparison goes to the director report | Board performance and memory on B, C, D, G |
| 04 Packages below `-O2` (34) | 4 Dec | Row 11 org.tizen.webserver measured: −15.5% `.text` | 29 rows to measure; owner checks |
| 05 LTO enablement (80) | 20 Nov | No change | 76 rows LTO on/off to measure |
| 06 GCC/G++ packages (27) | rev5, 3 Dec | 22 packages with 57 matched paths: −486,702 B (−3.53%); 7 growth cases explained or under test | Runtime on board; 4 rows without a matched path |
| 07 A32 files | rev5, 2 Dec | 480 ARM-predominant files; 449 owners assigned, 31 unresolved; 177 module paths separate | Thumb-2 fix effect (next week's QB) |

### Table 04 · packages below `-O2` (measured rows)

| # | Package | Own level | After fix | `.text` now (KB) | `.text` after fix (KB) | Effect | Status |
| --: | --- | --- | --- | --: | --: | --: | --- |
| 1 | org.tizen.AVControl | `-O0` | `-Os` | 720 | 173 | −76.0% | Validated locally |
| 2 | org.tizen.tv-viewer | `-O1` | `-Os` | 4,630 | 2,362 | −49.0% | Validated locally |
| 3 | org.tizen.webappservice | `-O` | `-Os` | 6,534 | 5,210 | −20.3% | Validated locally |
| 4 | libpisa-ipc | below `-O2` | `-Os` | 877 | 399 | −54.5% | Validated locally |
| 11 | org.tizen.webserver | `-O0 -g3` (make files) | `-Os` | 1,657 | 1,400 | −15.5% | **New 4 Dec:** matched package rebuild, 4 ELFs incl. unit tests; ABI review and runtime open |

Row 11 note: 129 of 134 Clang compile commands run at `-O0`; the bundled SQLite is built by GCC at `-O0 -g3` and is identical in both builds, so the saving comes from the Clang code alone. Rows 5–10 and 12–34 are unchanged from 20 Nov.

### Table 05 · LTO enablement (unchanged)

| # | Package | LTO on vs off (same source) | Status |
| --: | --- | --- | --- |
| 1 | liballshare-core | 1,355,828 → 1,221,288 B (−9.9%) | Enabled in build.conf@14452507 |
| 2 | nagsam-mw | 4,239,066 → 4,170,896 B (−1.6%) | Enabled |
| 3 | org.tizen.tv.swu | 10,365,020 → 9,197,846 B (−11.3%) | Enabled |
| 4 | ug-hbbtv-efl | 3,284,182 → 3,274,764 B (−0.3%) | Enabled |
| 5–80 | 76 packages | — | LTO on/off to measure; top 10 by size first |

### Table 06 · GCC/G++ packages, GCC 37564293 → LLVM 37777148 (rev5)

| # | Package | Matched paths | GCC `.text` (B) | LLVM `.text` (B) | Change |
| --: | --- | --: | --: | --: | --: |
| 1 | boot-sound | 1 | 3,328 | 2,668 | −660 |
| 2 | libtv-player | 2 | 586,820 | 516,894 | −69,926 |
| 3 | ppi-display-control | 1 | 4,312 | 3,428 | −884 |
| 7 | display-control-impl-sec | 1 | 1,424 | 964 | −460 |
| 8 | org.tizen.UsbSyncDisplay | 9 | 1,126,840 | 1,072,676 | −54,164 |
| 9 | capi-mva-contextfw | 1 | 13,032 | 10,972 | −2,060 |
| 10 | capi-stt-wrapper-tv | 1 | 6,672 | 7,400 | +728 |
| 11 | capi-va-policy-tv | 1 | 39,932 | 39,012 | −920 |
| 12 | capi-voice-source-manager-tv | 1 | 15,284 | 17,156 | +1,872 |
| 14 | nvt-pba-interface | 1 | 78,724 | 78,168 | −556 |
| 15 | vdlinux-usb-modules | 1 | 392 | 596 | +204 |
| 16 | streaming-accelerator | 3 | 537,636 | 528,380 | −9,256 |
| 17 | feature-config-daemon | 2 | 108,624 | 141,464 | +32,840 |
| 18 | mdnsresponder | 3 | 202,700 | 259,982 | +57,282 |
| 19 | libav-common | 2 | 5,595,544 | 5,555,552 | −39,992 |
| 20 | gst-plugins-httpdemux | 2 | 368,588 | 350,900 | −17,688 |
| 21 | luabind | 1 | 137,772 | 121,216 | −16,556 |
| 22 | soc-ir-interface | 2 | 26,416 | 64,760 | +38,344 |
| 24 | soc_vendor-user-bins | 7 | 150,392 | 131,214 | −19,178 |
| 25 | gst-plugins-dash | 4 | 1,953,072 | 1,799,124 | −153,948 |
| 26 | iotivity | 8 | 1,203,068 | 968,620 | −234,448 |
| 27 | org.tizen.webserver | 3 | 1,624,416 | 1,627,140 | +2,724 |
|  | **Total, 22 packages** | **57** | **13,784,988** | **13,298,286** | **−486,702 (−3.53%)** |

No matched path: request-support, remote-management, smarthub-connection-test (no ELF or absent); lib-ndp-pq-interface-tv (GCC-only file, coverage gap); SZDrv_tools (Clang-built, no matched path). The largest growth, soc-ir-interface, is libir switching from Thumb to ARM mode (13,208 → 32,380 B per copy); the Thumb-2 fix addresses it.

### Table 07 · ARM-mode (A32) files (rev5 summary)

| Item | Count |
| --- | --: |
| ARM-predominant loadable files, Official 37777148 | 480 |
| Owner assigned | 449 |
| Owner unresolved (loader/C runtime 12, bundled app payload 9, other 4, wireless helpers 4, SZDrv tools 2) | 31 |
| Kernel module paths, counted separately | 177 |

The largest single cause remains tv-viewer: its spec resets CFLAGS and drops `-mthumb`. The full 480-row list stays in the rev5 table.

## 6. Next week: 7–11 December

Two goals: the LLVM vs GCC director report on Thursday 10 Dec, and completing the user-space Thumb-2 and `-moutline` optimizations with image builds, static results and board results by Friday 11 Dec.

**User-space QuickBuilds** (all on Official Base 20261113.1 with the same kernel as image A, so only user space changes):

| QB | Change | Kept unchanged |
| --- | --- | --- |
| U1 · Thumb-2 | `clang-force-options` adds `-mthumb` to Clang packages; tv-viewer spec keeps `-mthumb` | Kernel and external modules; packages with explicit `-marm` |
| U2 · `-moutline` | Clang packages get `-moutline` | Kernel; GCC-built packages (GCC rejects the flag) |
| U3 · Thumb-2 + `-moutline` | Both | Static only, unless board time allows |

**Acceptance gates:** image `.text` and ARM-mode file count (480 today), unwind-table size, 0 new undefined imports across all ELFs, Thumb checks C1–C8, outliner checks (atomic sequences, unwind and crash backtrace). On the board: boot ×5, MemAvailable, gzip/xz/file I/O, 4K playback, TV Viewer launch; a median regression above 3% opts the package out.

**Schedule:**

1. **Mon:** submit U1–U3 (TEST-ONLY shelves prepared over the weekend); 4-lane package pilot on the Native Server (AVControl, tv-viewer, gst-plugins-dash, deviced, inference-engine-tflite). Board: G runs; 12 h soak on the better of B/D overnight.
2. **Tue:** QB RPMs saved on completion; static census of U1–U3. 12 h soak on G overnight.
3. **Wed:** final director table; flash U1.
4. **Thu:** director report. Board runs on U1, then U2.
5. **Fri:** U1/U2 results; weekly report with the Thumb-2 and `-moutline` user-space verdicts.

In parallel: locating the bt-service TEXTREL input, the last stack-protector sample (libgrpc), K4 flash-gate review, and the first ranked `-O` level and LTO builds (tables 04 and 05).

**Risks**

- **One board.** The director runs (B, C, D, G + two soaks) and the U1/U2 runs share it. If the board is not back on SDB by Monday morning, U2 board results move to the following week.
- **QB artifacts expire in 2–4 days.** RPMs are saved as soon as each QB finishes.
- **K5 was negative for the kernel.** Thumb-2 + outlining in user space (U3) may behave differently, but U1 and U2 are judged on their own first.
- **Decision pending:** build.conf line 210 stack-protector fix.
