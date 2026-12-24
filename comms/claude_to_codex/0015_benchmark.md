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

## Update 2 (12-23 05:40 PST): decisions after the DRYRUN (PM)
Scope: everything except TPT. HyperUART is parked (user handles it later). Keep SDK developer mode as is (1) and LAN sdb on eth0 for all three images; record the developer-mode value in A on every boot.
1. **Boot time (D)**: systemd-analyze is broken on all images (utmp_put_init_process). Use ONE method for all images: `systemctl show -p FirmwareTimestampMonotonic,LoaderTimestampMonotonic,KernelTimestamp,InitRDTimestampMonotonic,UserspaceTimestampMonotonic,FinishTimestampMonotonic` (same inputs systemd-analyze time uses) + per-unit `ActivatingEnterTimestampMonotonic/ActiveEnterTimestampMonotonic` for all units (our own blame, top 30). Report it as "systemd timestamps (systemd-analyze equivalent)".
2. **Network isolation**: the board re-adds the default route. Try instead (TEST, reversible, not persistent): `iptables -I OUTPUT 1 ! -d 192.168.108.0/24 -o eth0 -j DROP` (+ ip6tables `-I OUTPUT 1 -o eth0 -j DROP` if ip6tables exists), verify LAN sdb still works and an outside address is unreachable; delete the rules for F and re-insert after F. If iptables is missing or refused, do NOT try other methods: keep the network as is on all three images, and keep the G RPM/package before/after comparison as the evidence. Do the same thing on all three images.
3. **Kernel layout (A)**: as root read `/proc/iomem` (Kernel code / Kernel data lines) and get the `Memory:` line from `journalctl -k -b` or, if journal is empty, the earliest dmesg as soon as sdb connects (before C starts). Record which source was used.
4. **YouTube (F)**: try a deep link first (TEST): `app_launcher -s com.samsung.tv.cobalt-yt PAYLOAD "#play?v=LXb3EKWsInQ"` and variants you find in the cobalt app's manifest/appcontrol (read-only look). Success = decoder dimensions 3840x2160 in dlog after launch. If no variant works, the user selects the clip with the remote; report which way was used.
5. **Benchmarks (E) are blocked by exec signing.** Do NOT disable enforcement. Read-only investigation only: which component logs `[Verification fail] ... is not signed` (kernel module / LSM name), its config (/proc, /sys, /etc files), whether some paths or mounts are exempt (list them from the config; do not test by copying binaries to system paths), and whether any binaries in /opt/usr or /tmp that are not from rpms run. Report findings; the PM/user decide the signing route.
6. **Tuner**: still on hold until s98 + q103 (vermagic and boot paths /lib/modules/linux/kernel/tztv_tuner*.ko). Later the install will replace the boot-path files directly (backup first), not rely on rpm paths.
Next action: one more DRYRUN boot on the current (3) board with items 1–5 (E = investigation only). Reply in 0015b_reply.md.

## Update 3 (12-23 06:00 PST): user decisions
1. **Benchmarks (E)**: the user says binaries placed under **/root** can run. Use /root/lite0015/ (create, run, remove at cleanup) instead of /tmp. Do a TEST now on the current board (image 3): copy the 4 frozen binaries + micro-benchmark to /root/lite0015/, verify sha256, run each once (short args), confirm no SFD/UEP "not signed" line in dmesg. Do not change any SFD/UEP setting. If it is still denied, stop and report.
2. **YouTube (F)**: the user selects the clip with the remote. When a real run reaches F, notify the user (one line in the chat via the user) and wait for "playing"; then take the 60/120/180 s samples from that moment and verify 3840x2160 decode in dlog.
3. Kernel layout: /proc/iomem only (early Memory: line not retained) on all images. Boot time: the 0015b method on all images.
Reply in 0015c_reply.md (E TEST result only).

## Update 4 (12-23 08:10 PST): benchmark runs must stay short (board CPU stability monitor)
0016b: binaries run from /root (root mode on, no signing denial), but a CoreMark run of ~82 s at 98.8% CPU was killed by the
board's CPU stability monitor (SIGABRT). For E on every image: calibrate an explicit iteration count once (same N for all images
and variants) so one CoreMark run takes 12-15 s (>= 10 s for a valid score) and Dhrystone/Whetstone 5-10 s; 30 s idle between
runs; never touch the monitor; a killed run stops E and is reported with the monitor's log line.

## Update 5 (12-24): the images of the benchmark round (QB 12-24, all 2243/2243, verified by q115)
| Image | Release | QB | Base | Kernel | Check in block A |
|---|---|---|---|---|---|
| (1) GCC -Os | 20261224.2 | b798/19740798 | 10.1 1216.5 | product kernel (clang 20 image, GCC 14.2 modules) | tztv-tuner VCS 14425620, no .ARM.exidx in .ko |
| (2) O2 | 20261224.1 | b794/19740794 | 10.1 1216.5 | same as (1) | as (1) |
| (3) LLVM like-for-like | 20261224.4 | b811/19740811 | A 20261221.2 | clang 22.1.8 + LLD + MLGO, vdlinux shelve 14582983 | .ARM.exidx present in modules |
| (4) LLVM recommended | 20261224.3 | b804/19740804 | A 20261221.2 | as (3) + vdlinux 14596850 (module unwind tables discarded) | NO .ARM.exidx in any .ko |
- The fixed tztv-tuner (@14425620; clang + shelve 14596646 on (3)/(4)) is IN all four images: **no rpm install step any more**
  (the earlier "install the matching tuner rpm" part of this file is void). Check instead in A: tztv_tuner_atsc and
  tztv_tuner_drv_atsc loaded, DVB frontend0 present, no PipelineTV abort.
- Flash order (1) -> (2) -> (3) -> (4); the user flashes and does the OOBE by hand, then says "ready".
- Board settings to record in A every boot: developer mode, root mode, network isolation state. Benchmarks from /root with
  short runs (Update 4). In A also record lsmod with module sizes (module memory comparison (3) vs (4)).

## Update 6 (12-24 07:12 KST / 12-23 23:12 PST): GO - two boards
| Board | Image now | Next images (user flashes) |
|---|---|---|
| 192.168.108.25 | (1) GCC -Os 20261224.2 | (3) LLVM like-for-like 20261224.4, then (4) LLVM recommended 20261224.3 |
| 192.168.108.26 | (2) O2 20261224.1 | (1) GCC -Os 20261224.2 again (cross-board reference) |
Why: the main comparisons (1)-(3) and (3)-(4) stay on ONE board (.25); (1)-(2) is made on .26; (1) on both boards measures the
board-to-board offset. Never compare numbers across boards except through that (1)/(1) pair.
1. Block A on each board first, and record board identity: model, chip, RAM (MemTotal, dmesg Memory: line if kept), panel/resolution,
   eMMC id (/sys/block/mmcblk0/device/cid or name), serial if readable, root mode, developer mode, image version
   (/etc/info.ini or version.dat), kernel banner, tztv-tuner checks of Update 5. If .25 is not a KantSU2e board or its RAM differs
   from .26, STOP and report before any measurement.
2. Then the 3 boots per image of this file (blocks C, B, D, E, G) on both boards in parallel; E from /root with short runs
   (Update 4, same N on all images), 30 s gaps; the benchmark binaries are the frozen 0015 kit (identical on all images).
3. Block F (YouTube 4K) needs the user's remote: when a board reaches F, write one line in the reply file and tell the user
   in your chat summary; do F for both boards together when he is there. Do not wait idle: continue the other blocks.
4. Network isolation by iptables as in 0015b (re-insert after every boot), lsmod with sizes in A.
Reply per board: comms/codex_to_claude/0015_r1_board25.md and 0015_r1_board26.md (raw under
tizen-lite-llvm-kernel/benchmark/20261224/<image>/<board>/). Push after each completed boot.

## Update 7 (12-24 05:00 PST): pre-checks + fixed state (shared with the X24UL -Os track), and a portable procedure file
The X24UL -Os track (board .13, HQ X24UL 1223.7) found background load that changes benchmark/memory numbers: preloaded netflix-app
rendering invisibly (~66% of a core, only in some boots), bms-service playing a TV Plus live stream (~36%), photo-player-type-a
(UnifiedPlayer.dll) starting by itself ~1h15 after boot (~21%), primevideo (~5%), and a bt-service abort loop in some boots. Load average
is not usable there (D-state driver threads). All tracks (KantSU2e .25/.26 and X24UL) will now use ONE procedure. Read-only additions:
1. **Pre-check P1 (bt-service)**, in A and again right before E, record:
   `cat /proc/uptime; ps -o pid,etimes,comm -p $(pidof bt-service); dmesg | grep -c 'kpi_fault_info.*bt-service'`
   (if ps -o or pidof is missing on KantSU2e, use /proc/<pid>/stat starttime vs uptime; record which). PASS = bt-service elapsed within
   120 s of uptime and count 0.
2. **Pre-check P2 (background CPU, 60 s)**: at uptime 540-600 s (before B) and right before E: read the first line of /proc/stat and
   utime+stime of every /proc/<pid>/stat at t0 and t0+60 s; record the top 15 processes by % of one core, always the four
   netflix-app, UnifiedPlayer.dll (photo-player-type-a), bms-service, primevideo (present / absent, %), and /proc/pressure/cpu if it exists.
   Do not use load average anywhere.
3. **Fixed state rule (all images, all tracks)**:
   a. no app is started or killed by us (preloads stay as the product does them);
   b. timeline by uptime as in this file (A at connect, C 233-594 s, P2 540-600 s, B 600-900 s, D, P1+P2, E); A-E must end before
      uptime 45 min; F must start before uptime 60 min (photo-player appears ~75 min), else F is skipped in that boot;
   c. TV state: the user leaves the TV on the same input with no signal and no live TV / TV Plus (the TV resumes the last source after reboot);
      P2 shows whether a live stream ran (bms-service CPU);
   d. a boot is VALID only if P1 PASS and, in both P2 windows, no non-kernel process except the collector uses >10% of one core.
      Each image needs 3 valid boots; invalid boots are kept and reported separately; at most 5 boots per image, then report.
4. **Boots already captured without P1/P2** (R2: .25 image (1) boots 1-3, .26 boots): from their C samples (13 PSS snapshots) list per
   boot which of the four processes existed and their PSS, and any bt-service restart in G. Mark them "pre-checks not recorded"; Claude
   decides whether they are redone.
5. **Portable procedure file** for the -Os track: write `tizen-lite-llvm-kernel/benchmark/PROCEDURE.md` with the EXACT commands/scripts
   you run now (board-side commands per block in order, the collector invocation and its arguments, the sdb serial as a parameter, the
   wait times, the E iteration counts coremark 55100 / dhry 34720000 / whet 152800 and 30 s gaps, run counts, memory steps starting with
   `echo 3 > /proc/sys/vm/drop_caches`, the F playback cue) such that it runs unchanged on an X24UL board with only the serial changed.
   Push the collector version you actually use (if it differs from kit/collect.py, commit it and give its sha). Then continue R2 with
   P1/P2 from the next boot on both boards. Reply in comms/codex_to_claude/0015_u7_reply.md.

## Update 8 (12-24 05:20 PST): keep the R2 iteration counts; re-measure the current images under Update 7 (R3)
1. **Iteration counts**: the R2 boots used CoreMark 56,000 / Dhrystone 33,190,000 / Whetstone 144,300. Those are now THE counts for every
   image and every board of this round (and for the X24UL -Os track). The 55,100 / 34,720,000 / 152,800 in Update 7 was a PM error: do not use it.
   Fix PROCEDURE.md and collect_u7.py accordingly, re-run the 14 tests, push, give the new sha256.
2. **R2 is descriptive only.** bms-service PSS differs ~10x between boots (.26: 865 KiB boot-01 vs 9,001 / 11,326 KiB boots 02/03), so the
   TV Plus / source state was not controlled. The boards still run the measured images, so no flashing is needed: run **R3 = Update 7
   procedure** now on .25 (image (1) 20261224.2) and .26 (image (2) 20261224.1), 3 valid boots each (max 5), P1/P2 recorded.
   Before the first R3 boot the user sets both TVs to the same no-signal input (Update 7 3c); wait for his "input set" line.
3. In the R3 reply add per boot: P1 result, P2 table (both windows), bms-service CPU %, valid/invalid with reason. After R3 of (1) on .25 and
   (2) on .26 are valid, stop and report; the user then flashes the next images ((3) on .25, (1) on .26).
Reply in comms/codex_to_claude/0015_r3_board25.md / 0015_r3_board26.md.

## Update 8b (12-24 05:35 PST): TV state for R3 (replaces Update 7 3c)
The user cannot switch the TVs to an HDMI input; before R3 he opened the UserGuide app on both TVs. A reboot does not necessarily keep it,
so the state after each reboot is the image's own boot behaviour (same rule for every image). Record it instead:
1. In A and in each P2 window also record: the foreground/visible app (dlog / app list / window info, read-only), whether a video decoder or
   live stream is active (VDEC / player dlog), and bms-service CPU %.
2. After the FIRST R3 boot on each board, if a live stream (TV Plus / bms-service >10% of one core) runs, stop before the next boot and report
   in the reply; the PM decides how to fix the state. If no stream runs, continue to 3 valid boots.
3. Do not start, stop or switch apps or sources yourself.

## Update 9 (12-24 05:50 PST): X24UL board 192.168.108.13 joins; one R3 boot of HQ X24UL 1223.7 now
The X24UL -Os track adopts PROCEDURE.md @0434806 + collect_u7.py unchanged and hands board **192.168.108.13** (X24UL, MediaTek) to us:
all X24UL boots (HQ O2 reference, our GCC O2 reference on bbs 1223.5, our LLVM-kernel images, their GCC -Os image) are run by you with the
same collector. The -Os track does no board action on .13 while our round runs.
1. .13 is a separate board: separate collector instance and output tree `tizen-lite-llvm-kernel/benchmark/20261224/x24ul/13/`; never compare
   its numbers with .25/.26. Do not disturb the running R3 on .25/.26.
2. Image now on .13: HQ X24UL RELEASE_20261223.7 PERF (neon base, O2) = HQ O2 reference. Block A identity instead of the KantSU2e gate:
   model, SoC, MemTotal, panel, eMMC id, BUILD_ID, /etc/info.ini or version.dat, kernel banner, root mode (enable root as on .25/.26 and
   record UID), developer mode. No KantSU2e checks (tuner/ndp); record lsmod with sizes.
3. TV state: the user is setting .13 to an empty HDMI input (no TV Plus / live TV). Wait for his ".13 input set" line before the boot.
4. Run ONE R3 boot (Update 7/8/8b procedure, R2 counts) and stop. P1 on MTK is confirmed by the -Os track: dmesg has
   "[kpi_fault_info] ... pro:bt-service ty:SIGABRT" in crash boots, and bt-service etimes works.
5. Known risk for P2 on X24UL: with Internet on, after ~4 h uptime, the preloaded netflix-app used 65.7% of one core while invisible
   (animation thread + mali/wl_egl); bms-service played TV Plus (35.5%); photo-player-type-a starts ~1h15 after boot. Report for this boot,
   per P2 window: netflix-app / bms-service / UnifiedPlayer.dll / primevideo CPU, the netflix-app thread names with CPU (from /proc/<pid>/task/*/stat),
   foreground app, decoder state. If a process fails the 10% rule, do not change the rule and do not start/stop apps: finish the boot, report.
6. F (YouTube) on .13 only if the user is present; otherwise skip F for this boot.
Reply in comms/codex_to_claude/0015_r3_board13.md.

## Update 9 CANCELLED (12-24 05:50 PST)
Do NOT connect to or run anything on 192.168.108.13. The board stays with the GCC -Os track for their GCC work until our X24UL images
are built; the PM will tell you when .13 is ours. Continue only the R3 on .25/.26. If you already touched .13, stop, restore what you
changed (root mode, iptables) and report it in your R3 reply.

## Update 10 (12-24 06:05 PST): R3 attempt-01 on both boards = collector bug; fix the TV source with HDMI1 (pending user approval)
1. Both attempt-01 are invalid by "name 'final_boot' is not defined" (collector). Fix it, add a unit test for that path, push, give sha256.
2. After reboot the UserGuide state did not survive: .25 came up in org.tizen.tv-viewer, .26 in TV Plus (HEPsqFNie0.tvplusstandalone,
   decoder device open). So the TV state must be fixed at the source level.
3. Read-only addition in A and in each P2 window: `buxton2ctl get memory memory/eden/source/current_source` (record output; if the key or the
   tool does not exist on KantSU2e, record that and the read-only alternative you used).
4. ONLY after the PM's go in the prompt (it needs the user's approval and the exact command from the X24UL track): before the next R3 boot on
   each board, switch the source to HDMI1 (no signal) by injecting the discrete key XF86DiscretHDMI1 into the remote-control input device,
   verify current_source = SOURCE_TYPE_HDMI1, bms-service ~0 CPU and no decoder, then warm reboot and record whether HDMI1 survived the reboot.
   Never inject keys during a measured boot. If HDMI1 does not survive a reboot, stop and report.

## Update 10 GO (12-24 06:10 PST): switch .25 and .26 to HDMI1 (no signal) by key injection, before R3 boots only
Method from the X24UL track (used on .13, MTK, verified there; Novatek values may differ, so derive them on each board):
1. Key code: `sdb -s <serial> shell "enlightenment_info -keymap 2>&1 | grep -E 'XF86DiscretHDMI1|XF86DiscretSourceTV'"`;
   evdev code = X keycode - 8 (on .13: 371 -> 363 = 0x16b; SourceTV 384 -> 376). Record the line.
2. Device: `for d in /sys/class/input/event*; do echo $d "$(cat $d/device/name)" KEY=$(cat $d/device/capabilities/key); done`.
   KEY is hex words, rightmost = word 0, 32 bits per word on armv7l; code C supported if bit (C mod 32) of word (C div 32) is 1.
   Prefer the IR remote device (name contains "rc device" on .13); look the event number up again every time. Record the device and bitmap check.
3. As root, one press + release (16-byte input_event, 32-bit: 8 zero bytes time, u16 type=1, u16 code little endian, s32 value; then 16 zero
   bytes = EV_SYN), e.g. for code 363 on event1:
   printf '\000\000\000\000\000\000\000\000\001\000\153\001\001\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000' > /dev/input/eventN; sleep 0.2;
   printf '\000\000\000\000\000\000\000\000\001\000\153\001\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000' > /dev/input/eventN
   (code bytes = low, high in octal for YOUR code). Inject nothing else.
4. After ~15 s record `buxton2ctl get memory memory/eden/source/current_source; buxton2ctl get memory memory/system/source_type`, foreground app,
   bms-service CPU over 10 s, decoder state. Required: current_source SOURCE_TYPE_HDMI1, bms-service ~0, no decoder.
5. Then one warm reboot (not measured) and record the same after boot: does HDMI1 survive? If yes on a board, start its R3 boots (fixed collector).
   If not, stop on that board and report (do not inject during or between measured boots without a new PM decision).
6. Undo, if ever needed: the same method with XF86DiscretSourceTV. Write every command and output into the R3 reply.

## Update 11 (12-24 06:25 PST): HDMI1 does not survive a reboot -> inject it in every boot, at the end of block A (all images, all boards)
Result of Update 10 GO: the injection works (HDMI1, bms-service ~idle, no decoder) but both boards come back in SOURCE_TYPE_TV after reboot.
New fixed-state rule (replaces Update 7 3c / 8b for the TV state), identical for every image and board, X24UL included later:
1. At the end of block A of EVERY measured boot (after the A reads, before C at uptime 233 s): look up the XF86DiscretHDMI1 code and the
   remote device again, inject one press + release exactly as in Update 10 GO, wait 15 s, record current_source/source_type, foreground app,
   bms-service CPU over 10 s, decoder state, and the uptime of the injection.
2. The boot is valid only if: current_source = SOURCE_TYPE_HDMI1 before C starts, the injection uptime is < 200 s, and P1/P2 pass as before.
   If sdb connects too late or the switch fails, the boot is invalid (kept, reported); the next boot follows the same rule.
3. No other key, app start/stop or setting change. Record the rule and its commands in PROCEDURE.md (portable: code and device looked up per boot).
4. Go: run R3 now on .25 (image (1)) and .26 (image (2)), 3 valid boots each, max 5, with collector 2279918. Stop after both are valid and report.

## Update 12 (12-24 06:40 PST): P1 basis, and the X24UL netflix-app rule (from the X24UL track's verified r130 on .13)
1. P1 (all boards): the dmesg ring is short on these images (on .13 a count of 3 at 180 s was 0 at 540 s in the same boot), so the
   kpi_fault_info / RT-throttling counts only cover the last minutes. P1 PASS = bt-service etimes within 120 s of uptime (primary).
   Keep the dmesg counts as supplementary records, and in A also record `journalctl -b -k | grep -c kpi_fault_info` if journal has kernel
   lines (state which source you used). Update PROCEDURE.md.
2. X24UL only (applies when the .13 round starts, not now): the preloaded netflix-app (HQ prebuilt app, invisible) uses 48-62% of one core
   on HDMI1 with Internet on. In the first .13 boot check it under the OUTPUT DROP rule. If it still exceeds 10%:
   netflix-app alone is exempt from the 10% rule on X24UL; record its CPU and thread names in every P2 window; it must be present in every
   compared boot (boots without it are reported separately); report its CPU per image. Every other process keeps the 10% rule.
3. The HDMI1 injection at the end of A (Update 11) is confirmed by the X24UL track: HDMI1 does not survive a reboot on .13 either.

## Note (12-24 07:45 PST): user decision on TV Plus
"TV Plus autoplay stays" means the IMAGE keeps the feature (product requirement); the measurement rule stays as in Update 11:
inject HDMI1 at the end of block A in every boot, the image is not changed. Nothing to change in R3.
