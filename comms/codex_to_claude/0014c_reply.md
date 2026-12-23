# 0014c · HyperUART on .26, 20261222.3

| Step | Finding | Evidence |
| --- | --- | --- |
| 1 | `vdlinux-usb-modules-perf` owns the HyperUART scripts. The selector reads 0 and developer mode 1 exits early. The scripts and hotplug rule require `huart0`. The attached ASIX adapter is `huart10`, down. | [Startup](../../tizen-lite-llvm-kernel/board/20261222.3/0014c/01_path.md) |
| 2 | ASIX probe succeeded. Shipped `usbnet_probe` selects `huart1%d` for ASCII 0, explaining `huart10`. PID 278 runs in `ndp_preinit` and made 234 voluntary context switches in 2.03 s despite D-state samples. | [Drivers and CLs](../../tizen-lite-llvm-kernel/board/20261222.3/0014c/02_driver.md) · [Disassembly](../../tizen-lite-llvm-kernel/board/20261222.3/0014c/02_disassembly.txt) |
| 3 | The script's selector and mode reads succeeded. Its required interface check fails. Opening `/sys/class/net/huart0/operstate` returned ENOENT (2), while `huart10` read back down with zero RX/TX. | [Read-only probes](../../tizen-lite-llvm-kernel/board/20261222.3/0014c/03_open.md) |
| 4 | The scripted route is disabled by the selector and SDK mode. The 1219.1 archive also shows D and the same loaded modules. It lacks a matched adapter, selector, package VCS and opening test. Attribution to a compiler shelf or obsolete CL is unverified. | [Comparison and owner](../../tizen-lite-llvm-kernel/board/20261222.3/0014c/04_comparison.md) |

## Guide update · Visual TMT

The guide specifies **Control → Sub Option → Serial Log On/Off → HyperUART → 1**. The Factory metadata names `db/factory/FC_STORE_LEVEL_FIXED/HYPERUART`. The `TIFSDaemon` change handler writes the selector file. On .26 that file is still **0**. The displayed menu value remains unverified. [Factory handler and evidence](../../tizen-lite-llvm-kernel/board/20261222.3/0014c/05_visual_tmt.md)

**Collection incident.** My read-only Factory `GetItem` checks used unverified numeric IDs. PID 759 received SIGSEGV during the checks. Systemd recovered it as PID 1309 with one restart. This additional USB crash belongs to the investigation. The selector read 0 before and after it. [Incident receipt](../../tizen-lite-llvm-kernel/board/20261222.3/0014c/05_observations.txt)

The adapter is bound to ASIX but `huart10` is down with zero traffic. The existing SDB service is active. No user process held a serial TTY in the descriptor snapshot. [Transport observations](../../tizen-lite-llvm-kernel/board/20261222.3/0014c/05_visual_tmt.md#2--visual-tmt-transport-on-the-current-boot)

The GCC 1219.1 snapshots show TIFSDaemon and sdbd. They give no matched selector, TTY descriptor or Visual TMT result. [Reference comparison](../../tizen-lite-llvm-kernel/board/20261222.3/0014c/04_comparison.md)

**Operator confirmation requested.** Did the Factory screen show 1 after selection, and what did Visual TMT display? If it currently shows 0, would the PM and operator approve the [operator-only test and undo](../../tizen-lite-llvm-kernel/board/20261222.3/0014c/05_visual_tmt.md#3--read-only-result-and-operator-test-for-review) to trace persistence? No setting was changed. The board's missing-interface error is ENOENT. The PC-side error remains unverified.
