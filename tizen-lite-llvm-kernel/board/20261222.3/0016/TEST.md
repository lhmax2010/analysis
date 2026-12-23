# 0016 • Actions and undo

Target only `192.168.108.26:26101`, image 20261222.3, developer mode 1. No flash, Factory calls, mode, network, unit or signing-policy changes. A and B read-only. No service restarts. Read service, journal, kernel, USB and dlog evidence as needed with `sdb -s 192.168.108.26:26101 root on`. Undo with `sdb -s 192.168.108.26:26101 root off`, verify UID 5001. No board-side output files for A/B. Do not read or install a root-level or G/ RPM. Part C commands and rollback will be recorded before installation.
