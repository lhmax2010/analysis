# 0015 — Benchmark of the Lite KantSU2e images on board .26 (HQ "ROUND2" report format)

Images = the QB images already built (no new QB): (1) 20261223.1, (2) 20261223.2, (3) 20261222.3. All carry the old
tztv-tuner @14379278 (tuner module cannot load). After the user's OOBE "ready", FIRST install the fixed tztv-tuner-perf
(@14425620, built by Claude's s98 against that image's own kernel; the user puts it on USB with its md5): GCC-built rpm on
(1) and (2), clang-built rpm on (3). Save the installed files first (undo), `rpm -Uvh --force <usb rpm>`, reboot, verify
tztv_tuner_atsc loaded, DVB frontend present, libtv-player tuner count > 0, no PipelineTV abort; only then start block A.
Report limitation: tztv-tuner replaced on top of the QB images, same CL in all.

Images (final names follow when the QB with the fixed tztv-tuner is done; Claude tells you which one is flashed):
(1) GCC -Os (product kernel: image clang 20 + GNU ld, modules GCC 14.2; base HQ 1216.5; build.conf @14518614)
(2) O2 (same kernel as (1); build.conf @14404267)
(3) LLVM kernel, like-for-like shelves (clang 22 + LLD + MLGO; base A 20261221.2; build.conf @14518614)
The recommended set (4) is NOT measured (it goes into the report as a proposal).
The user flashes each image and does the first-boot setup (OOBE) by hand, then says "ready". You never flash. When an
image is finished, write it in the reply and wait for the next "ready".

Repo output: `tizen-lite-llvm-kernel/benchmark/<image>/` (raw files + CSV) and `tizen-lite-llvm-kernel/benchmark/SUMMARY.md`;
reply in `comms/codex_to_claude/0015_reply.md`. Push after each block. Rules as 0014 (write command + undo before any change;
verified vs unverified; no Factory calls; no license/file/unit changes outside /tmp and the route rule below).

## 0. Now, before the images (preparation, no data for the report)
- Build once, from open source on your PC, static armv7-a hard-float binaries (one toolchain, -O2, record compiler version
  and sha256): CoreMark (EEMBC), Dhrystone 2.1, Whetstone (netlib whetstone.c). Write a small kernel micro-benchmark in C:
  getpid() syscall loop (ns/call), pipe ping-pong between two processes (context switch us), fork+exit+wait (us),
  anonymous mmap 64 MB + touch every page (page faults/s), read() of a 64 MB cached file (MB/s). Same binaries for all images.
- Write the measurement scripts for blocks A-G and do ONE full dry run on the current image 20261222.3 (label DRYRUN, keep
  out of SUMMARY): timing of a full image run, script errors, which commands exist on the board (vd_memps, systemd-analyze,
  app launch from the command line for YouTube).
- Propose the YouTube 4K test: one public 4K video (record its ID), how to start it from the command line (or say that the
  user must start it with the remote), how to confirm 2160p playback (player dlog resolution), whether an account is needed
  (if yes, write it in the reply; the user arranges it).

## Per image (identical procedure; 3 boots; boot = `reboot` over sdb for every image)
Network: from sdb reconnect until block F the board has no Internet route (`ip route del default`, record the route table
and the undo `ip route add default via <gw>`); LAN/SDB stays. Restore it for F. Record tpk/rpm app versions at the start
and after F (online updates must not change what we measure; report any change).
Memory rule: every memory sample starts with `echo 3 > /proc/sys/vm/drop_caches` (then `sleep 5`).
Per boot timeline (uptime):
- A (at once): BUILD_ID, /proc/version, `dmesg | grep -m1 'Memory:'` (kernel code/rwdata/rodata/init/bss; if the ring buffer
  lost it, say so), tainted, `systemctl --failed`, lsmod (tztv_tuner_atsc must be loaded), crash files on USB since boot.
- C process monitor (HQ PSS method): uptime 233-594 s every 30 s (13 samples) `/proc/*/smaps_rollup` per process (Pss,
  Pss_File, Pss_Anon, Swap) + /proc/meminfo; `vd_memps -v` at uptime 360 s; full `/proc/*/smaps` once at uptime 600 s.
  Record running apps at 360 s (netflix-app, home-mainhub, ...); do not start apps by hand.
- B idle memory (vd_memps): uptime 600-900 s, 5 samples 60 s apart: drop_caches, `vd_memps` (Mem Used and the summary),
  /proc/meminfo (MemTotal, MemAvailable, Slab, SReclaimable, SUnreclaim, KernelStack, PageTables, VmallocUsed, Swap, zram),
  first sample also `vd_memps -v`. Kernel runtime size: lsmod size sum, module total in /proc/vmallocinfo, /proc/slabinfo top 15.
- D boot time: `systemd-analyze`, `systemd-analyze blame | head -20`, `systemd-analyze critical-chain`.
- E benchmarks (after B, idle): CoreMark, Dhrystone, Whetstone 3 runs each; micro-benchmarks 5 runs each; median + min/max.
- F YouTube 4K (Internet back): play the chosen video, confirm 2160p, drop_caches + `vd_memps` (+ meminfo) at 60, 120, 180 s
  of playback; first sample also `vd_memps -v`. Do it in boots 1-3 (one playback per boot), then restore the route rule.
- G check: crashes/NRestarts during the run, any app update; mark the boot invalid if something abnormal happened and say why.

## Report tables (SUMMARY.md, per image, mean of 3 boots and per-boot values)
BUILD/IMAGES repo table (Claude fills the build part), idle Mem Used, vd_memps TOTAL row (S/P CODE, DATA, RSS, PSS, USS,
GEM, GPU, SWAP), kernel runtime (Memory: line, Slab, KernelStack, PageTables, module size), per-process PSS / Pss_File top
20 (HQ table style), boot time, benchmarks, micro-benchmarks, YouTube 4K memory, limitations (anything not identical).
