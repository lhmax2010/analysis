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
