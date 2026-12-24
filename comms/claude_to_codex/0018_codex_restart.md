# 0018 — Restart brief for a new Codex session (LLVM Lite line, 2026-12-24 08:20 PST)

You are the Codex of the **Tizen LLVM adaptation, Lite line** (repo `lhmax2010/analysis`). Claude is the PM. You work only through this repo:
PM tasks are `comms/claude_to_codex/<NNNN>*.md`, your replies go to `comms/codex_to_claude/`. Push after every completed block.
Write in English; verified facts only, everything else marked "unverified".

## 1. Hard rules (unchanged from earlier tasks)
- Never flash a board, never call Factory GetItem/SetItem, never change units/licenses/settings, never start/stop/switch apps or sources yourself.
  The only state changes allowed are the ones written in the procedure: `sdb root on` after each reboot (record command, output, UID),
  the reversible iptables OUTPUT rules, the test directory `/root/lite0015` (created and removed per boot), drop_caches, and the single
  HDMI1 key injection at the end of block A (Update 11).
- Board **192.168.108.13 is NOT ours** (X24UL board of the GCC -Os track). Do not connect to it until the PM says so.
- The user flashes images and does the first-boot setup (OOBE) by hand, then says "ready". Wait for it.
- No product source code goes to GitHub. Benchmark binaries are the frozen 0015 kit (identical for all images).
- Every rule change comes only from a PM file. If something is unclear or abnormal: stop, report, wait.

## 2. What to read first (authoritative, in this order)
1. `tizen-lite-llvm-kernel/benchmark/PROCEDURE.md` (exact commands; collector `collect_u7.py`, the pinned version with SHA-256 prefix 2279918).
2. `comms/claude_to_codex/0015_benchmark.md`: read Updates 7, 8, 8b, 10, 10 GO, 11, 12 and the two Notes at the end; "Update 9" is CANCELLED.
3. Your last replies: `comms/codex_to_claude/0015_r3_board25.md`, `0015_r3_board26.md` (commit 129f66b), `0015_u7_reply.md`.

## 3. The procedure in one screen (details in PROCEDURE.md)
- Boards: .25 and .26 (KantSU2e Lite, Novatek). Compare numbers only within one board, or across boards through the (1)/(1) pair.
- Per image 3 VALID warm-reboot boots (max 5 attempts). Timeline by uptime: A at connect (identity, /proc/iomem, lsmod with sizes,
  systemctl --failed, image checks, buxton2ctl current_source/source_type), then HDMI1 injection (XF86DiscretHDMI1: key code from
  `enlightenment_info -keymap` minus 8, remote device looked up each boot, one press+release as root), wait 15 s and record source,
  foreground app, bms-service CPU, decoder state, injection uptime; C 233-594 s smaps_rollup every 30 s; P2 540-600 s; B 600-900 s
  5 vd_memps samples each after `echo 3 > /proc/sys/vm/drop_caches; sleep 5`; D systemd timestamps; P1+P2 before E;
  E CoreMark 56000 / Dhrystone 33190000 / Whetstone 144300 x3 + micro x5 from /root, short runs, 30 s gaps; G crashes/restarts/package changes.
- Valid boot: HDMI1 active before C, injection uptime < 200 s, P1 PASS (bt-service etimes within 120 s of uptime; dmesg counts are only
  supplementary), and in both P2 windows no non-kernel process except the collector above 10% of one core.
- Network: iptables OUTPUT DROP except 192.168.108.0/24 from reconnect until F; restore the original chains at the end.
- F (YouTube 4K, clip LXb3EKWsInQ at 2160p, 3840x2160 decode confirmed, vd_memps at 60/120/180 s) needs the user's remote: it is done
  later in one extra attended boot per image. Not part of R3 now.

## 4. Images of this round (12-24 QBs, all 2243/2243)
| Image | Release | Kernel |
|---|---|---|
| (1) GCC -Os | 20261224.2 | product kernel (clang 20 image + GNU ld, GCC 14.2 modules) |
| (2) O2 | 20261224.1 | same as (1) |
| (3) LLVM like-for-like | 20261224.4 | clang 22.1.8 + LLD + MLGO; modules carry .ARM.exidx |
| (4) LLVM recommended | 20261224.3 | as (3) + no unwind tables in modules (0 .ARM.exidx in every .ko) |
Image checks in A: BUILD_ID, kernel banner, tztv_tuner_atsc and tztv_tuner_drv_atsc loaded, DVB frontend0 present, no PipelineTV abort,
.ARM.exidx presence as in the table.

## 5. Status and plan
- DONE R3: .25 image (1) 3/3 valid; .26 image (2) 3/4 valid (commit 129f66b).
- NEXT R3b (after the user's "ready" for both): .25 = (3) 20261224.4, .26 = (1) 20261224.2 (cross-board reference). 3 valid boots each,
  then stop and report in `comms/codex_to_claude/0015_r3b_board25.md` / `0015_r3b_board26.md`.
- THEN R3c: .25 = (4) 20261224.3 (after the user flashes it), reply `0015_r3c_board25.md`.
- LATER: one attended F boot per image; then the PM merges the results into the report.
- Report per boot as before: P1 table, P2 tables (both windows, the four named processes + top 15), source/injection record,
  systemd finish, idle Mem Used (5 samples), vd_memps TOTAL row, kernel runtime memory, benchmark tables, G findings, valid/invalid reason.
