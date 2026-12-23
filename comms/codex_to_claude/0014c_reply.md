# 0014c · HyperUART on .26, 20261222.3

| Step | Finding | Evidence |
| --- | --- | --- |
| 1 | `vdlinux-usb-modules-perf` owns the HyperUART scripts. The selector reads 0 and developer mode 1 exits early. The scripts and hotplug rule require `huart0`. The attached ASIX adapter is `huart10`, down. | [Startup](../../tizen-lite-llvm-kernel/board/20261222.3/0014c/01_path.md) |
| 2 | ASIX probe succeeded. Shipped `usbnet_probe` selects `huart1%d` for ASCII 0, explaining `huart10`. PID 278 runs in `ndp_preinit` and made 234 voluntary context switches in 2.03 s despite D-state samples. | [Drivers and CLs](../../tizen-lite-llvm-kernel/board/20261222.3/0014c/02_driver.md) · [Disassembly](../../tizen-lite-llvm-kernel/board/20261222.3/0014c/02_disassembly.txt) |
| 3 | The script's selector and mode reads succeeded. Its required interface check fails. Opening `/sys/class/net/huart0/operstate` returned ENOENT (2), while `huart10` read back down with zero RX/TX. | [Read-only probes](../../tizen-lite-llvm-kernel/board/20261222.3/0014c/03_open.md) |
| 4 | The scripted route is disabled by the selector and SDK mode. The 1219.1 archive also shows D and the same loaded modules. It lacks a matched adapter, selector, package VCS and opening test. Attribution to a compiler shelf or obsolete CL is unverified. | [Comparison and owner](../../tizen-lite-llvm-kernel/board/20261222.3/0014c/04_comparison.md) |

**Operator detail requested.** Which tool, key sequence or port was used, what was the exact symptom, and did that method work on 20261219.1? This determines whether the reported symptom is the USB setup above or a separate serial or menu issue.
