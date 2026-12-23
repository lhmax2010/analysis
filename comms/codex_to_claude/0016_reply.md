# 0016 · KantSU2e Lite .26 · LLVM 20261222.3

## A · Before s99

DRYRUN 1 was `b69d2d4a`. DRYRUN 2 **is** the current boot `fa38fef9` at 4930–4943 s. Two unique study boots, one PipelineTV abort each. No new boot for A/B. Developer mode 1, taint 4609, driver only, no DVB frontend. [Evidence directory](../../tizen-lite-llvm-kernel/board/20261222.3/0016/)

| Retained event (PST) | PID/TID | First signal in boot | PC | GCC 1219.1 |
|---|---|---|---|---|
| Dec 22 21:12:47 PipelineTV | 622/2051 | 39.457 s ABRT | 0xb4a3a6dc | same assertion |
| Dec 23 03:03:19 TIFSDaemon | 759/759 | 21071.000 s SEGV | 0xb5824c4a | process present, no matching crash |
| 03:17:53 PipelineTV | 539/2046 | 37.984 s ABRT | 0xb49a26dc | same signal, stack unavailable |
| 04:51:21 PipelineTV (1) | 665/2340 | 39.925 s ABRT | 0xb4a2b6dc | same signal, stack unavailable |
| 05:45:12 PipelineTV (2) | 628/2414 | 38.969 s ABRT | 0xb49906dc | same assertion |

Five internal reports, one current loose USB core (2414, counted once). The current core maps to libc-2.40+0x7e6dc. Dtvlog shows `tvp_common_stream.cpp:303 → _TVPTCAssert → tv_stream_create → TCPipelineATV::m_ActiveSeperatePipeline → Activate`. [GCC 645/1993](../../tizen-lite-llvm-kernel/board/ref_gcc_os_20261219.1/r88c/usb/Dtvlog.tvs-daemon.1993_perf.txt) matches at ~2796 s, without proof of the same tuner inputs. GCC also has an account-extra-s abort, absent here.

USB `crash.7z` belongs to **20261212.1**. Bash SIGABRT in launch_splash.s ×4, non_boost_launc ×2, privilege-check ×8, first epoch-clock offsets 45/46/51 s respectively. All PCs map to libc+0x7e6dc. No corresponding GCC dump. U for each historical group, no originating assertion or reliable boot binding. See A-cores.csv for individual PCs, IDs and hashes. A-receipts.txt includes internal reports and the signal records. No extra matches in the two requested /opt globs, systemd coredump store or retained dlog. No raw cores committed.

## A.2–3 and B · Failed services and every positive restart count

F = failed at the final snapshot, dash = absent from that failed list. Numbers are cumulative NRestarts. Times in seconds on boot 2. Single exits use monotonic status, ≤ marks an observation bound. A-systemd.csv includes early snapshots too. Counts of failed units went 6→8 (1) and 5→7→8 (2).

| Unit | DRYRUN 1 end | 2 end | 2 late | First evidence / exit | GCC comparison and classification |
|---|---|---|---|---|---|
| kzram | F | F | F | 9.413, 255 | P same. Script targets missing kzram0, only zram0 active |
| bpftool | F | F | F | 11.242, 1 | P same irq_storm exit. BTF/bpffs absent, specific failing call unverified |
| buds-conn-manager | F | F | F | 13.851, 1 | P same executable and exit. Bluetooth inactive, causal link unverified |
| ses-usb-installer@sda1 | F | F | F | activation 17.674, failed by early A, latest 4781.228, 81 | P same. No ses_tpk directory, script line 35 |
| aifw-data-manager | F/5 | F/5 | F/5 | by 24.624, 203/EXEC | P same. RPM verification reports missing daemon, .bak remains |
| sshd | 1 | 1 | 1 | inactive 34.008, active 34.130 | U, GCC listener present, restart unrecorded. Earlier LLVM boot exited 255, missing initial stderr here |
| vdca-update | F | F | F | 35.680, 1 | P same. Missing empVDCA.img takes line 190 |
| aaa_tvs_deamon | 1 | 1 | 1 | ABRT 38.969, active 67.234 | PipelineTV above, outside B. GCC crash verified, automatic restart count unknown |
| security-emdaemon | F | F | F | failed 109.333, post 23 | P same. emdev and sleep succeeded, devices present, missing daemon diagnostic for 23 |
| app2sd-server | F | – | F | 4660.026, KILL | U, no GCC failure found. Kernel records 2386→2386. Trigger missing |
| com.samsung.tv.context-aware-service | 50 | 10 | 242 | 1 by early A on both, recurring 255 | U, GCC target present, launcher retries unknown. APP_WAKE/START timeout, missing target stack |

P identifies the shared product symptom. It does not prove identical internals. **No non-tuner K demonstrated.** TIFSDaemon is U for the internal fault. My earlier [0014c diagnostic](0014c_reply.md) used unverified numeric Factory IDs during that SEGV. It recovered once. No recurrence or Factory calls here.

[Detailed observations](../../tizen-lite-llvm-kernel/board/20261222.3/0016/B-observations.txt) and [commands and dependencies](../../tizen-lite-llvm-kernel/board/20261222.3/0016/B-units.txt). [GCC service status](../../tizen-lite-llvm-kernel/board/ref_gcc_os_20261219.1/r88/05_failed_units.txt) matches all seven P exit codes, including the post step. Both r88c system-state logs show sshd and context-aware processes without matched restart counters. No journal files. Early dlog had rolled over. No service restarts requested.

The context counter kept rising to 246 at 5013 s. AMD reports a nonresponding PID 573 while its threads remain present. The D-Bus launcher exits 255 after 10 s and systemd retries after 10 s. This counts launch attempts, not hundreds of verified application crashes. app2sd survived its ignored dm-mod pre-step, ran ~20.4 s and signalled itself. Its binary has a 20 s GLib timer and a SIGTERM handler raising 9. The initial signal or timer path is unverified. No OOM witness.

## C · s99 PASS on one boot, kept installed

Only L/tztv-tuner-perf-0.0.08-1.armv7l.rpm installed, once. MD5 `3fa0472d9e8452f07823bd8bdf921eb0`. Both modules matched shipped vermagic `14565580, perf SMP preempt mod_unload ARMv7 p2v8 ` including the terminal space. The RPM version stayed the same. VCS changed from 14379278 to f74c1067 and both deployed SHA-256 values match the payload after reboot. [Backup and rollback](../../tizen-lite-llvm-kernel/board/20261222.3/0016/TEST.md) · [Transaction](../../tizen-lite-llvm-kernel/board/20261222.3/0016/C-transaction.txt)

| Check | Before | One reboot, 39fec379 |
|---|---|---|
| Driver / consumer | driver only | both loaded. tztv_tuner_drv_atsc init 2.626 s, tztv_tuner_atsc 2.639 s |
| module/main.c 1247 or 1254 | [earlier warning evidence](../../tizen-lite-llvm-kernel/board/20261222.3/0016/../0014a/B_warning.md) | 0 in overlapping buffers from 0 through 601.940 s |
| DVB and libtv-player | no frontend, prior allocator count 0 | adapter0/frontend0 at 2.899 s, 212:3. TV_PLAYER tv_player_rm_init(324) tuner_number[1] at 7.046 s |
| Taint | 4609 | 4097. WARN bit cleared, out-of-tree and proprietary remain |
| PipelineTV | ABRT on both dry runs | no new USB or internal report. TVS PID 654 active since 8.317 s, 0 restarts |
| Failed units | 8 late | same seven P units as GCC r88. app2sd absent from failed list at 10 min, previous late failure not ruled out |
| Positive NRestarts | 4 units | context-aware 28, aifw 5, sshd 1 of 337 services. Context reached 29 during the subsequent status read |

SDB returned at 76.67 s after a workstation SDB server restart. The first kernel buffer retained time zero. Eleven checks, final inventory through 616.09 s. SDK 1 and SDB UID 5001 at handoff. No Factory access, flash, module unload or additional reboot. This verifies the requested interval on one boot. It does not establish longer-term stability.

Post-boot dlog puts sshd exit 255 at 32.151 s just before the conflicting socket closed at 32.156 s. A startup race is plausible, unverified without a bind error. Separately, hid_samsung reported unresolved hid_is_usb at 4.069 s. That is outside the tuner check. No GCC differential established for it.

[Boot excerpts](../../tizen-lite-llvm-kernel/board/20261222.3/0016/C-boot.txt) · [Watch](../../tizen-lite-llvm-kernel/board/20261222.3/0016/C-watch.csv) · [A.2/A.3 repeat](../../tizen-lite-llvm-kernel/board/20261222.3/0016/C-systemd.txt) · [Methods](../../tizen-lite-llvm-kernel/board/20261222.3/0016/METHOD.md)

## D · Workstation sizes complete, device timing unavailable

Ubuntu Clang 18.1.3, ARMv7-A hard-float static, unchanged 0015 sources and benchmark options. Sizes include the linked runtime. This is a user-space proxy. **The runtime cost on .26 remains unknown.**

| Program | Opt | Default .text B | -mno-movt B | Change | App MOVT count | Board median [min, max] / Δ |
|---|---|---:|---:|---:|---:|---|
| CoreMark | -O2 | 236,128 | 236,064 | −64 (−0.0271%) | 6 → 2 | unavailable |
| CoreMark | -Os | 234,080 | 234,080 | 0 (0%) | 5 → 1 | unavailable |
| Dhrystone 2.1 | -O2 | 270,792 | 270,792 | 0 (0%) | 0 → 0 | unavailable |
| Dhrystone 2.1 | -Os | 270,600 | 270,600 | 0 (0%) | 0 → 0 | unavailable |
| Frozen GCC 13.3.0 CoreMark | -O2 | 232,648 | — | — | — | unavailable |
| Frozen GCC 13.3.0 Dhrystone | -O2 | 269,656 | — | — | — | unavailable |

Clang selected PIC level 2 even with static linking. **None of the benchmark objects had MOVW/MOVT address relocations.** The CoreMark assembly gained four literal-pool loads at each optimization level. The remaining MOVTs load immediate constants. Dhrystone's entire binary was byte-identical within each option pair. These builds do not isolate the kernel module address-relocation change.

[All ten functional checks](../../tizen-lite-llvm-kernel/board/20261222.3/0016/D-checks.txt) passed under workstation QEMU. [Size and hashes](../../tizen-lite-llvm-kernel/board/20261222.3/0016/D-text.csv) · [Code generation](../../tizen-lite-llvm-kernel/board/20261222.3/0016/D-codegen.csv) · [Build record](../../tizen-lite-llvm-kernel/board/20261222.3/0016/D-build.txt). The [prior unsigned-execution denials](0015b_reply.md) remain unresolved. No unsigned binaries staged under /root, no device runs, no signing changes. The alternating five-run pairs and single GCC references require platform-signed binaries for device timing.
