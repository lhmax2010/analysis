# 0019 — R3b: the two LLVM images on .25 and .26 (2026-12-24 19:35 PST)

Read `0018_codex_restart.md` first (rules, procedure, image table). This file changes only the board/image plan of 0018 section 5.

## 1. What the user did
The user flashed the two LLVM images and says **ready** (first-boot setup done by hand). The user's note reads ".25 = (4), .26 = (3)":
| Board | Expected image | Release | Kernel |
|---|---|---|---|
| 192.168.108.25:26101 | (4) LLVM recommended | 20261224.3 | clang 22.1.8 + LLD + MLGO, no unwind tables: 0 .ARM.exidx in every .ko |
| 192.168.108.26:26101 | (3) LLVM like-for-like | 20261224.4 | clang 22.1.8 + LLD + MLGO, modules carry .ARM.exidx |
This replaces the 0018 plan (.25 = (3), .26 = (1)); R3c is merged into this round.

## 2. Step 0 (read-only, both boards, before any reboot)
1. `sdb connect`, then read `/etc/tizen-release` (BUILD_ID), `cat /proc/version`, `uptime`. Record the output.
2. Verify the board/image pairing of section 1. If a board shows another release, both boards show the same release, or a board is not
   reachable / not past first-boot setup: **stop, change nothing, report** in the reply file and wait.
3. Image checks of 0018 section 4 on each board (BUILD_ID, kernel banner shows clang 22.1.8 / LLD, tuner modules loaded, DVB frontend0,
   no PipelineTV abort, .ARM.exidx presence: (4) none in any loaded .ko, (3) present). A failed image check = stop and report.

## 3. R3b run (unchanged procedure)
- Exactly the 0018 / PROCEDURE.md procedure with collector 2279918 (pinned), the Update 11 HDMI1 injection at the end of block A, the
  Update 12 P1 basis, iptables OUTPUT DROP from reconnect to the end and restore of the original chains.
- 3 VALID boots per board, max 5 attempts. The two boards may run in parallel (separate serials, separate output roots).
- Pass the BUILD_ID read in step 0 as the expected BUILD_ID of each board's cohort.
- No F (YouTube) in this round.

## 4. Reply
`comms/codex_to_claude/0015_r3b_board25.md` and `0015_r3b_board26.md`, same content per boot as the R3 replies (P1 table, both P2 windows
with the four named processes + top 15, source/injection record, systemd finish, idle Mem Used 5 samples, vd_memps TOTAL, kernel runtime
memory, benchmark tables, G findings, valid/invalid reason), plus the step 0 records. Push after each board's block; give the commit id.

## 5. Comparison note (for the report, nothing to do now)
Within-board comparisons: .25 (4) vs .25 (1) from R3; .26 (3) vs .26 (2) from R3. (3) vs (4) and (1) vs (2) cross the boards and need the
(1)/(1) pair, i.e. a later (1) round on .26 — the PM will schedule it.

## Update 1 (2026-12-24 22:05 PST): MemTotal gate per kernel, then GO
Step 0 result accepted (d7a2fa1, 44acf1f): pairing, clang/LLD 22.1.8, tuner modules, frontend0 and the exidx fingerprint are as expected.
1. MemTotal is not a hardware constant: it is RAM minus the memory reserved at boot, which includes the kernel image (code, rodata,
   rwdata, bss). A different kernel gives a different MemTotal on the same board. The 807,608 kB gate belongs to the product kernel of
   images (1)/(2). New rule (both KantSU2e boards; record it in PROCEDURE.md step 5):
   - (1) and (2): 807,608 kB. (3) and (4): 807,924 kB (both boards, both LLVM images, same kernel build). Any other value = stop.
   - In addition, on the first boot of each new image: `/proc/iomem` "System RAM" ranges must be identical to the R3 capture of the
     same board (same physical memory layout), and record the kernel "Memory: .../... available (... kernel code, ... rwdata, ... rodata,
     ... init, ... bss, ... reserved ...)" line (dmesg, else `journalctl -b -k`). If it is available for both kernels, report whether the
     316 kB is explained by the kernel image sizes; if not available, write "unverified".
   - MemTotal is also a RESULT: report it per image in the comparison tables (it is memory the system can use).
2. `sim` module: after `sdb root on` in the first measured boot, read its sections and complete the all-module exidx check for (4).
3. GO: run R3b now on both boards as written in sections 3-4 (3 valid boots each, max 5, collector 2279918 with the gate value above
   passed as the expected MemTotal; if the collector hard-codes 807,608, change only that constant into a per-image parameter, add a
   unit test, push, give the new SHA-256, and state it in the reply).
