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
