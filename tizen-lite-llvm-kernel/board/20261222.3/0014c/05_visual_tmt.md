# Visual TMT · Factory control and on-board state

The operator guide supplied in the [updated request](../../../../comms/claude_to_codex/0014c_hyperuart.md#update-users-guide-12-23) identifies **Control → Sub Option → Serial Log On/Off → HyperUART → 1** as the TV setting for the PC-side Visual TMT connection. The requested value is 1. The effective selector file on .26 contains **0**. The actual value rendered on the Factory screen remains unverified.

## 1 · Who handles the setting

| Stage | Evidence on 20261222.3 |
| --- | --- |
| Menu definition | `/factory_peq/factory-data/Factory_Part1.dat` lists HyperUART at offset `0x25674` and `db/factory/FC_STORE_LEVEL_FIXED/HYPERUART` at `0x256c4`. Serial Log and Serial Log On/Off have separate entries. |
| Factory change handler | `org.tizen.tv.factory-service.service` runs `/usr/bin/TIFSDaemon`. Its `FCControlItemExecution::t_ExecuteHyperUart` calls `m_ExecuteHyperUart`. The latter formats a decimal number, opens `/opt/etc/HyperUART_IP_Addr`, writes three bytes, closes the file, and calls `m_UpdateDlogConfig` on the success path. It has separate open and write failure logs. Factory-service and factory-data both carry revision 14398207. |
| Effective setting | Read-only Buxton and vconf queries for the Factory key returned `Required key not available`. The label-to-key mapping comes from Factory metadata. No direct persistent Factory database value was recovered. The readable file contains two bytes `30 0a`, ASCII 0 and newline, with mtime Dec 21 10:31:15 PST. This differs from the three-byte write in the daemon. The file also read 0 in the original 24.392 s boot log. |
| Adapter registration | The installed `usbnet_probe` reads the file at probe time. In the HyperUART branch, ASCII 0 selects `huart1%d`, yielding `huart10` here. ASCII 1 selects `huart%d`, which would yield `huart0` given a free index 0. No live rename on changing the menu was verified. |
| Startup | Fastinit invokes `/prd/etc/HyperUART/sdbd_start.sh`. The USB add rule also invokes it for `huart0`. `vdlinux-usb-modules-perf` supplies both. SDK mode 1 and Factory HyperUART 1 are different settings. The observed SDK mode 1 makes the script return before it configures an address. With a compatible mode and selector 1, the script specifies TV address `192.168.250.250/24` and SDK peer `192.168.250.1`. |

The handler establishes where the selection is applied. There is no captured successful menu change or handler error identifying why the current file still contains 0. The factory screen, the file consumed by the driver and the developer-mode key must be checked independently.

[Factory metadata, binary evidence and key reads](05_factory_evidence.txt) · [USB probe disassembly](02_disassembly.txt) · [Installed scripts and unit receipts](01_inventory.txt)

## Collection incident

During this investigation I called the Factory service's read-only `GetItem` method using two numeric fields from the Factory metadata without verifying the method's item-ID convention. The first result contained empty strings and zeros. The second call ended with `Connection reset by peer`. The daemon (PID 759) received SIGSEGV at uptime 21071.015 s. I stopped the calls. Systemd restarted the service once as PID 1309 and the TV stayed on the same boot. USB received an automatic core, log archive and Dtvlog. The Dtvlog hash and fault lines are in the [incident receipt](05_observations.txt).

The selector file, mtime, SDK mode and interface state were the same before and after the restart. No Factory setting was changed. The original missing interface and selector 0 predate this incident. Exclude the diagnostic crash from the Visual TMT failure history.

## 2 · Visual TMT transport on the current boot

At uptime 20971 s, USB driver `asix` was bound. Only `huart10` was present, down with zero RX and TX packets. `sdbd` was active as PID 1136 on the existing SDB route. The Factory daemon was running. No dedicated process named HyperUART or TMT appeared in the process snapshot. The TargetView socket was listening and its service was inactive. The guide excerpt does not establish which PC-side protocol or port Visual TMT used.

The privileged scan of visible process descriptors found no open `/dev/ttyS*` or UART-named device. ttyS0 was the console with TX 57700 and RX 0. ttyS1 had TX and RX 0. PID 278, `DRV_DBG_UART`, still sampled in D. Its prior stack and progress checks bind it to the Novatek debug command loop. The Factory handler writes a USB network selector and updates logging. No evidence shows a physical UART switch or a dependency on the debug command loop for this path.

[Process, descriptor and interface observations](05_observations.txt) · [Debug thread and USB driver](02_driver.md)

## 3 · Read-only result and operator test for review

The exact board-side errors were `huart0: error fetching interface information: Device not found` and `cat: /sys/class/net/huart0/operstate: No such file or directory` (ENOENT, 2). The script's selector read succeeded. The registered interface remained down. The PC-side Visual TMT error is unverified. [Read checks](03_checks.txt)

To distinguish a menu selection that never reached the file from a change made after adapter registration, record the existing screen value and take a simultaneous read-only selector and mode sample first. If the screen already shows 1, preserve the mismatch and review Factory-service logs before considering another change.

**Operator-only TEST proposal, pending approval.** If the recorded original is 0 and a controlled change is approved, the exact action is **Factory → Control → Sub Option → Serial Log On/Off → HyperUART → 1**. The undo for that starting state is **Factory → Control → Sub Option → Serial Log On/Off → HyperUART → 0**. Leave the other Serial Log and SDK settings alone. Capture the displayed value after selection, file bytes and mtime, handler success or error, and interface name. The driver samples at probe, so record a fresh adapter probe only when separately authorized. Record Visual TMT's exact PC message and the board state after undo. No toggle was performed in 0014c.
