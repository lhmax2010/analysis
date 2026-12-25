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
