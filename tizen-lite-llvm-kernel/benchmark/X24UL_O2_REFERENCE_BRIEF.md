# X24UL benchmark brief for the GCC -Os track (board 192.168.108.13), 2026-12-24 19:40 PST

Written by the LLVM Lite PM for the GCC -Os track's PM and Codex. The LLVM line's own Codex does NOT touch .13; you own .13 for this run.
Write your results in YOUR repo (VD_GCC_Os_Checking); do not push to lhmax2010/analysis. Only read from it.

## 1. Image under test (reference)
GCC O2 reference on bbs 1223.5: QB b999/19753999, 2231/2231 OK, release TIZEN-26-Tizen-Lite-X24UL-RELEASE_20261225.3
(base tizen-10.1-base-standard_20261223.5, product X24UL RELEASE_20261223.7, HQ conf TIZEN_X24UL_build.conf@14565651,
fix set 14600265 + 14600291 + 14599143). Known: CMake Release product packages are -Os (bbs cmake GNU.cmake); vd_memps has no
irq_storm / bpftool.service. Later images on the same board, same procedure: GCC -Os (when built) and our LLVM-kernel image (LLVMK).

## 2. Procedure (authoritative, identical for every image and board)
Read in this order, in lhmax2010/analysis:
1. `tizen-lite-llvm-kernel/benchmark/PROCEDURE.md` (exact commands; collector `collect_u7.py` pinned, SHA-256 prefix 2279918; frozen kit
   in the benchmark kit dir, same files for every image).
2. `comms/claude_to_codex/0015_benchmark.md`: Updates 7, 8, 8b, 10, 10 GO, 11, 12 and the Notes at the end ("Update 9" is cancelled).
3. `comms/claude_to_codex/0018_codex_restart.md` section 1 (hard rules) and 3 (the procedure in one screen).
Summary: per image 3 VALID warm-reboot boots (max 5 attempts); A at connect (identity, /proc/iomem, lsmod with sizes, systemctl --failed,
image checks, buxton2ctl current_source/source_type), HDMI1 injection at the end of A (XF86DiscretHDMI1 code from enlightenment_info -keymap
minus 8, remote device looked up each boot, one press+release as root; on .13 it was 363 on the "rc device"), wait 15 s and record;
C 233-594 s smaps_rollup every 30 s; P2 540-600 s; B 600-900 s 5 vd_memps samples each after `echo 3 > /proc/sys/vm/drop_caches; sleep 5`;
D systemd timestamps; P1+P2 before E; E CoreMark 56000 / Dhrystone 33190000 / Whetstone 144300 x3 + micro x5, 30 s gaps; G crashes.
Valid boot: HDMI1 active before C, injection uptime < 200 s, P1 PASS (bt-service etimes within 120 s of uptime), both P2 windows with no
non-kernel process above 10% of one core except the collector - X24UL exception (Update 12.2): netflix-app alone is exempt if it still
exceeds 10% under the OUTPUT DROP rule; record its CPU and thread names in every P2 window; it must be present in every compared boot.
Network: iptables OUTPUT DROP except 192.168.108.0/24 from reconnect to the end; restore the original chains at the end.

## 3. Hard rules
Never flash, never Factory GetItem/SetItem, no settings/app/source changes except the HDMI1 injection, `sdb root on` after each reboot,
the reversible iptables rules, the test dir created and removed per boot, drop_caches. Do not connect to .25/.26 (LLVM line's boards).
If something is unclear or abnormal: stop, report, wait.

## 4. Step 0 on .13 (read-only, before the first reboot)
`/etc/tizen-release` BUILD_ID (record it; the board reports T-X24ULJAKUC-0101-PERF-..., tie it to the release by the build host/time
as in r160), `/proc/version` = HQ product kernel (corrected 12-24 21:25 PST, see section 7), uptime, systemctl --failed,
no PipelineTV abort, vd_memps present without irq_storm/bpftool.service. Mismatch = stop and report. Pass that BUILD_ID as the expected
BUILD_ID of the cohort. F (YouTube 4K) only in a separate attended boot if the user is present with the remote; not part of the 3 boots.

## 5. Report per boot
P1 table, both P2 windows (netflix-app / bms-service / UnifiedPlayer.dll / primevideo CPU + top 15, netflix-app threads), source/injection
record, systemd finish, idle Mem Used (5 samples), vd_memps TOTAL row, kernel runtime memory (/proc/iomem, lsmod sizes, MemTotal),
benchmark tables (median of 3 + micro x5), G findings, valid/invalid reason, collector sha and commit of the kit used.

## 6. Decisions on the -Os track's kit notes (2026-12-24 19:50 PST)
1. netflix-app: run attempt-01 with the pinned kit unchanged. If under OUTPUT DROP netflix-app is the ONLY non-kernel, non-collector process
   above 10% in P2, apply Update 12.2 by a minimal kit change: an option `--p2-exempt netflix-app` (default off) in the P2 gate of
   fixed_state.py; nothing else in the measurement changes; record netflix-app CPU and thread names in both P2 windows AND during E
   (it loads one core while the benchmarks run); unit test for the option; new SHA-256 pinned and written in the report. Use that kit
   version with the option for EVERY X24UL image on .13 (O2 reference, GCC -Os, LLVMK) so they stay comparable. KantSU2e runs (.25/.26)
   keep collector 2279918 without the option. Send the kit diff to the LLVM PM. If any other process is above 10%: stop and report.
2. Workstation and binaries: run from the workstation 192.168.107.10 (the SDB peer the kit and its iptables/route rules expect). If your
   Codex is on another machine, stop and report its IP; do not edit the hard-coded address. The 4 frozen binaries (coremark, dhry, whet,
   micro) must match the SHA-256 pins in kit/build.txt exactly: copy them from the LLVM line's checkout `.0015/bin` on that workstation,
   or rebuild them with the pinned compiler and flags in kit/build.txt; verify all 4 hashes; any mismatch = stop and report.

## 7. Correction (2026-12-24 21:25 PST): kernel identity rule for X24UL .13
"GCC kernel" in section 4 was wrong. The X24UL product kernel (vdlinux @14571061, tztv-kernel.spec BuildRequires llvm-mlgo-compiler) is
built with HQ's clang 20 + GNU ld; the modules of the GCC images are GCC 14.2 (as on KantSU2e). Step 0 rule:
- O2 reference and GCC -Os images: /proc/version shows "clang version 20.0.0git ... GNU ld (GNU Binutils) 2.43" (HQ product kernel).
- LLVMK image: "clang version 22.1.8" and LLD (our vdlinux shelve 14600285).
- Any other banner (e.g. clang 22 / LLD on a GCC image, or clang 20 on the LLVMK image) = wrong image: stop and report.
