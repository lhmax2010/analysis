# 0015b · Image 3 DRYRUN only

One reboot on 20261222.3, new boot `fa38fef9-6743-4505-ae17-ef736a5796d6`. No benchmark scores or SUMMARY entry. SDK developer mode 1 and eth0 SDB retained. No tuner change. [Commands and undo](../../tizen-lite-llvm-kernel/benchmark/DRYRUN2-20261222.3/TEST.md) · [Compressed receipts](../../tizen-lite-llvm-kernel/benchmark/DRYRUN2-20261222.3/raw/)

## A · Kernel layout

First SDB identity at uptime 23.40 s, root dmesg at 24.38 s. Its oldest retained line was already at 3.282761 s. No early `Memory:` line. The kernel journal reported no files. The diagnostic “write error” after the first dmesg line came from the truncated pipeline. No kernel log was cleared. Root /proc/iomem supplied the following inclusive physical ranges.

| Region | Range (hex) | Bytes |
|---|---|---:|
| Kernel code | 030082c0–037fe617 | 8,348,504 |
| Kernel rodata | 037ff000–03999fff | 1,683,456 |
| Kernel data | 039fc000–03c64c07 | 2,526,216 |

No separate init or bss measurement. These spans cannot substitute for the missing boot line.

## D · Systemd timestamps (systemd-analyze equivalent)

**113.080232 s** monotonic finish. Userspace began at 3.216440 s and took 109.863792 s. Firmware, loader and initrd timestamps were zero. KernelTimestamp was the wall-clock epoch and was excluded from the calculation.

[Top 30 activation intervals](../../tizen-lite-llvm-kernel/benchmark/DRYRUN2-20261222.3/D-top30.csv) from all 861 loaded unit IDs, reconciled with list-units. None exported ActivatingEnterTimestampMonotonic. This systemd exposes InactiveExitTimestampMonotonic as the start of the transition out of inactive. Used ActiveEnterTimestampMonotonic minus InactiveExitTimestampMonotonic for the 612 ordered, nonzero pairs. Excluded 249 missing or invalid intervals. This is a per-unit ranking, not a critical path. Use the same two properties across images. The longest observed interval was system-delayed-target-trigger.service, 30.154354 s.

## E · Read-only signing investigation

**Strongest attribution is the built-in Samsung Security Filter Driver (SFD) UEP component. Exact logging call site remains unverified.** The first rehearsal's [14 kernel denials](../../tizen-lite-llvm-kernel/benchmark/DRYRUN-20261222.3/raw/E-denials.txt.gz) name the unsigned files. This boot's modules.builtin places sfd, notifier and uep in kernel/security/sfd, with live sysfs versions v.1.0.1 and v.0.0.1 for SFD and UEP respectively. The kernel logged SfdUepCheckFileType at 60.051634 s. The installed kuepuser package describes a signing/verifying library. The LSM list reads capability,smack. That list alone does not attribute the denial to SMACK. No separate loaded verifier module was identified. The exact prior message was absent from the 171 installed kernel-directory .ko files checked.

No exemption list was identified in the visible configuration. /proc/config.gz, /proc/kallsyms, /boot/config-6.12.60, /proc/sfd and /proc/uep were absent. The two sysfs module directories exposed version and uevent only. The /etc and /prd/etc filename checks found no corresponding policy file. This leaves compiled policy and exact enforcement rules **unverified**.

At 59.81 s the process snapshot showed 14 executables across 12 app IDs under /opt/usr/apps, all unowned by RPM and all 12 IDs in the application database. No executable under /tmp was observed. The database identifies home-mainhub, slive-daemon and dseal as TPKs. The home-mainhub directory includes author-signature.xml. RPM nonownership does not establish an unsigned executable or a directory exemption.

No new executable was copied or run for E. Enforcement was untouched. The signing route remains with PM/user. See E-builtin, E-sfd, E-kuep, E-running, E-tpk, E-config and E-policy in the raw receipts. Device identifiers and author contact lines were omitted from publication.

## F · Deep link did not pass the 2160p check

The exact PAYLOAD launch in [TEST.md](../../tizen-lite-llvm-kernel/benchmark/DRYRUN2-20261222.3/TEST.md) returned success, PID 502, and cobalt_launcher remained visible at the 75 s check. The logs showed UI sizes and media_configuration.cc capability probes including 3840×2160, with no actual decoded frames at that resolution. No alternate URI, operation or payload was declared in the YouTube manifest entry. Both system and user app-control queries returned zero registrations for this ID. There was no evidence-backed alternate launch to try. The terminate request succeeded and the subsequent process check was empty.

**Use remote selection for the next attended playback.** Select [LXb3EKWsInQ](https://www.youtube.com/watch?v=LXb3EKWsInQ) and verify decoder size in dlog. Only the command-line attempt was made in this rehearsal. No remote selection, signed-in status, selected clip or 4K playback is claimed. See F-launch, F-registered, E-cobalt (full manifest entry), F-player-*, F-decode-check and F-after.
