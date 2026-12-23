# 01 · Three consecutive reboots on 20261222.3

Network configuration, USB and UI state were left in place. Each trial used an authorized reboot and a fresh Linux boot ID. Time comes from board monotonic uptime. The fault markers and task samples apply only to the observed windows.

| Symptom | Boot 1 | Boot 2 | Boot 3 |
| --- | --- | --- | --- |
| Native Home watchdog abort | Not seen | Not seen | Not seen |
| home-mainhub EXCESS_CPU abort | Not seen | Not seen | Not seen |
| Wizard MissingMethodException | Not seen | Not seen | Not seen |
| PipelineTV SIGABRT in tvs-daemon | Seen at 38.061 s | Seen at 38.379 s | Seen at 38.367 s |
| Early module-loader WARNING | Seen by 3.557 s | Seen by 3.468 s | Seen by 3.964 s |
| `aaa_tvs_deamon.service` NRestarts | 1 | 1 | 1 |
| `settings-service.service` NRestarts | 0 | 0 | 0 |
| Seven failed units listed below | Seen | Seen | Seen |

The final process samples have both native Home and home-mainhub running. The selected end-of-boot logs and crash manifests did not show the three original crash signatures. Journald reported no files. The negative observations have dmesg, dlog, process snapshots and crash inventories for coverage. They apply to these boots with the live preload set. The USB inventories also distinguish release-tagged crash files from the older GCC reference files still on the stick.

The recurring failed units were `aifw-data-manager.service`, `bpftool.service`, `buds-conn-manager.service`, `kzram.service`, `security-emdaemon.service`, `ses-usb-installer@sda1.service` and `vdca-update.service`. Neither `media-analytics-service.service` nor `svc_db_backup.service` appeared in these timed failure samples.

| Boot | New boot ID | Observed to uptime (s) |
| --- | --- | --- |
| 1 | 25880af6-f9a0-4afe-9c2b-44c9a3df5ca5 | 720.15 |
| 2 | d0501088-b6a4-4b8c-be52-4344f2fae575 | 720.14 |
| 3 | 430c6d3c-6941-46c7-9288-33011ec5f67a | 720.14 |

## Load, memory and swap at sample times

| Boot | Target (s) | Actual (s) | 1-min load | MemAvailable (KiB) | Swap used (KiB) |
| --- | --- | --- | --- | --- | --- |
| 1 | 120 | 166.11 | 30.08 | 410,332 | 186,972 |
| 2 | 120 | 120.32 | 28.64 | 400,596 | 187,508 |
| 3 | 120 | 120.34 | 28.89 | 418,860 | 187,404 |
| 1 | 300 | 300.32 | 29.09 | 407,540 | 184,816 |
| 2 | 300 | 300.33 | 28.59 | 391,360 | 182,068 |
| 3 | 300 | 300.34 | 28.57 | 406,264 | 181,552 |
| 1 | 600 | 600.32 | 28.21 | 402,212 | 180,556 |
| 2 | 600 | 600.33 | 28.17 | 386,364 | 177,352 |
| 3 | 600 | 600.31 | 28.40 | 398,368 | 174,828 |

The first 120-second collection was rejected by the SDB command-size limit. The recorded recovery is labeled with its actual uptime. The shorter transport worked on later samples. Memory and swap are passive crash-diagnostic snapshots. No cache drop or interactive input was made during the windows.

The individual files include CPU thread samples, available pressure and swap counters, actual systemd unit states, coredump inventories from USB and internal storage, same-boot log excerpts, thread stat/fd evidence and account-mode restoration.

[Boot 1](01_boot1.txt) · [Boot 2](01_boot2.txt) · [Boot 3](01_boot3.txt)
