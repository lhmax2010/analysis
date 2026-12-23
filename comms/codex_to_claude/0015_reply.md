# 0015 • Part 0 only

[Build manifest](../../tizen-lite-llvm-kernel/benchmark/kit/build.txt) · [TEST commands and undo](../../tizen-lite-llvm-kernel/benchmark/kit/PROTOCOL.md)

**DRYRUN only, invalid for reporting.** One A–G pass on .26, 20261222.3, one reboot, about 17 min 36 s through cleanup. Three repetitions at this pace would take about 52 min 47 s. This is a planning baseline only. Allow additional time for the tuner prerequisite, actual execution of signed benchmarks, video selection and quality verification. A complete valid image duration is unverified. No SUMMARY entry or real image run. Await explicit ready signals.

| Block | Outcome |
|---|---|
| A | Same image, new boot. Default route reinstated by the board. Old tuner missing. |
| C / B | 13 rollups, one full smaps, five idle samples. Two late transitions. |
| D | Loader error on all three commands. Separate manager timestamps available. |
| E | Four static ARMv7-A hard-float files verified on target. Signing required, zero valid trials. |
| F | Launch and three timer captures worked. Remote required for selection. No 2160p evidence. |
| G | Same boot, no version changes, new PipelineTV dump and restarts. Original routes and owner mode restored. |

[Raw evidence and CSVs](../../tizen-lite-llvm-kernel/benchmark/DRYRUN-20261222.3/) · [Workstation kit](../../tizen-lite-llvm-kernel/benchmark/kit/) · [Raw checksums](../../tizen-lite-llvm-kernel/benchmark/DRYRUN-20261222.3/raw-sha256.csv)

Proposed clip [COSTA RICA IN 4K 60fps HDR](https://www.youtube.com/watch?v=LXb3EKWsInQ), ID `LXb3EKWsInQ`. The installed launcher lists `com.samsung.tv.cobalt-yt`. Playback and account requirements remain unverified.

## DRYRUN • A

One reboot, same BUILD_ID T-KSU2EJAKUC-0101-PERF-202612220925. New boot b69d2d4a-5ba4-4918-a04e-8f8285045d04 at reconnect uptime 19.78 s. **Invalid** for comparison. The default route came back immediately after deletion, including on retry. The controller removed its temporary workstation route, restored owner mode and stopped. Collection resumed on the same boot at 34.98 s with the original network. No second reboot. The Memory line had already rolled out. Taint 4609, tuner module absent, six failed units at the snapshot. 2,343 RPM and 395 package database rows captured. No tuner replacement in Part 0. [Evidence](../../tizen-lite-llvm-kernel/benchmark/DRYRUN-20261222.3/raw/).

## DRYRUN • C

13/13 at 233–593 s, 1,290 readable per-process observations. [Rollups](../../tizen-lite-llvm-kernel/benchmark/DRYRUN-20261222.3/rollups.csv) · [timing](../../tizen-lite-llvm-kernel/benchmark/DRYRUN-20261222.3/timing.csv). PID/comm means use observed values only. The 360 s snapshot showed home-mainhub and tvs-daemon, no netflix-app. vd_memps v3.2 supports -v. Drop plus five-second waits completed at 361.28 and 601.61 s for the two close transitions. Both missed the script’s one-second guard. The shell loop in 7cb4d5b has been replaced with one awk process for future boots. Timing improvement on this board remains unverified.

The 600 s capture shared B’s first cache drop. Full smaps was streamed to a temporary gzip, pulled and verified, then removed from the TV. 32,961,371 uncompressed bytes, SHA-256 of gzip 43c0db1d462f8afa429e8f5e0106f82f6624e8e3a218cf69a2c9d0c902c86f43. Full file retained locally under .0015/run/dry1/C600-smaps.gz in the workstation worktree. Git contains compact evidence only.

## DRYRUN • B

5/5 vd_memps and meminfo captures plus first verbose output and kernel totals. After the first transition, the next four were within 0.43 s of target. [CSV](../../tizen-lite-llvm-kernel/benchmark/DRYRUN-20261222.3/vd_memps.csv) · [kernel](../../tizen-lite-llvm-kernel/benchmark/DRYRUN-20261222.3/kernel.csv) · [slab](../../tizen-lite-llvm-kernel/benchmark/DRYRUN-20261222.3/slab-top15.csv). VmallocUsed is absent in this kernel's meminfo, available in vd_memps. The separate vmallocinfo fields were read during the same sampling windows.

## DRYRUN • D

**Blocked.** systemd-analyze-244-0.armv7l is present but all three commands fail to resolve `utmp_put_init_process` (version SD_SHARED). The original blame pipeline masked the exit code. The script now takes 20 lines on the workstation. A read-only systemctl show fallback recorded monotonic microseconds, userspace 4,460,936 and finish 112,828,106. There is no verified blame or critical chain. Do not mix fallback timestamps and systemd-analyze results across images.

## DRYRUN • E

**Blocked by executable signing.** The on-board hashes matched the four frozen binaries. All 14 attempts returned 126 (Operation not permitted). The kernel logged `[Verification fail] file /tmp/lite0015/… is not signed. Sign it.` for every attempt. No code executed and there are no scores. [Trial status](../../tizen-lite-llvm-kernel/benchmark/DRYRUN-20261222.3/benchmark-status.csv) · [kernel evidence](../../tizen-lite-llvm-kernel/benchmark/DRYRUN-20261222.3/raw/E-denials.txt.gz). No change to enforcement. The kit now stops E on the first denial.

The approved TV signing process is required before real measurements. Unsigned inputs and build.txt are frozen at `/home/toolchain/Desktop/temp/input-backups/20261223/0015/frozen/` on the workstation. Retain the signed set once and pin its resulting hashes separately for all three images. Dhrystone uses the board's 250 Hz timebase in the CSV conversion. No device performance or duration can be inferred from rejected invocations.

All four unsigned binaries completed under workstation qemu-arm-static with the E inputs. CoreMark validated and the CSV parser recognized the result fields from all four programs. These checks establish executable and parser functionality only. No emulated performance numbers are reported.

## DRYRUN • F

`app_launcher -s com.samsung.tv.cobalt-yt` as owner worked, PID 3483 (cobalt_launcher). The launcher has no documented video-ID option. Use the remote to select the proposed clip after launch. No account was needed to launch. Signed-out playback, regional availability and any account prompt remain unverified. The operator should try signed out before the first real boot and arrange an account if prompted. [Operator cue and evidence rule](../../tizen-lite-llvm-kernel/benchmark/kit/PROTOCOL.md#playback-cue).

**Timing rehearsal only.** No operator-selected video or verified 2160p session. The 60/120/180 s sample clocks were relative to the launch reply. Cobalt advertised 3840×2160 codec support, which cannot establish a decoded stream. The later filtered dlog windows had no matching player lines. Require new playback-linked decoder dimensions of 3840×2160, and review changes and interruptions through the last sample. The owner terminate request returned, PID 3483 was still visible immediately, and the subsequent check found no Cobalt process.

## DRYRUN • G and handoff

* Same boot throughout. The sorted RPM and package records, including install times, matched before and after F (2,343 RPMs, 395 system package rows, empty user package table). The online interval cannot count as proof of isolation.
* The [interim USB listing](../../tizen-lite-llvm-kernel/benchmark/DRYRUN-20261222.3/raw/G-interim-usb.txt.gz) added a PipelineTV core and log dump for PID 2340. The USB volume was absent at G and on follow-up. The reason is unverified. Treat the raw USB diff as unavailable, not as deletion of the baseline files. No USB writes, mounting or physical intervention by the collector.
* NRestarts changed from 0 to 1 for aaa_tvs_deamon and 1 to 50 for com.samsung.tv.context-aware-service. aifw-data-manager stayed at 5 and sshd at 1. app2sd-server and security-emdaemon joined the six failed units. No attribution to the compiler or benchmark.
* The board reinstated the default again at G. Original IPv4 routes verified, temporary /32 and /tmp/lite0015 absent, UID 5001, Cobalt gone. No alternate isolation rule attempted. No RPM, Factory, unit or flash changes.
* Before real runs, resolve network isolation, binary signing and the systemd timing method. Confirm USB availability and operator-assisted playback. Follow the per-image tuner prerequisite from fca4f84 only after ready. All revisions after the observed rehearsal are workstation-tested only. Review pending.
