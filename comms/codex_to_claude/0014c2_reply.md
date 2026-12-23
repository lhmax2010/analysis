# 0014c Update 2 · HyperUART on .26, 20261222.3

**First failure observed at interface configuration.** The selector now reads 1 and ASIX registered `huart0`. It is administratively down, with no address or routes. The PC cannot receive a serial log from this adapter in that state.

| Check | Result on boot `b69d2d4a-5ba4-4918-a04e-8f8285045d04` |
|---|---|
| User action | Factory menu → Control → Sub Option → Serial Log On/Off → HyperUART → 1, reported by the user. The file `/opt/etc/HyperUART_IP_Addr` contains three bytes `31 00 00` (ASCII 1 and two NULs). [Earlier observation](../../tizen-lite-llvm-kernel/board/20261222.3/0014c/05_visual_tmt.md) was 0 and `huart10`. |
| Adapter | USB `0b95:772a`, driver `asix`. Systemd reports AX88_772 plugged at 12.558 s. `ip -br` shows only `huart0` for this adapter, DOWN, flags 0x1002 without UP. No IPv4 or IPv6, RX/TX 0/0. LAN SDB remains on eth0 at 192.168.108.26. |
| Startup | No dedicated HyperUART service found. The udev add rule calls `/prd/etc/HyperUART/sdbd_start.sh` for `huart0`. Current `db/sdk/develop/mode` is Int32 1. This independent SDK setting takes the exit at lines 8–9, before address setup at lines 20–25. With selector 1 the script specifies 192.168.250.250/24 for modes 0 or 2. |
| Runtime | `sdbd.service` running, PID 1495. Its TCP socket is active. TargetView socket listening, service inactive. No matching setup process visible to the owner. `journalctl -b` returned “No journal files were found.” No matching retained dlog lines surfaced. Whether the add hook ran and which SDK value it saw at that time remain unverified. |
| PC | On toolchain-2026, ping to 192.168.250.250 returned **0/3**. The workstation routes via 192.168.107.1 from 192.168.107.10, with no directly addressed 192.168.250.x interface. The requested Working PC identity and guide's serial-log protocol/port are unconfirmed. No port was guessed. Serial stream unverified. |

[Board receipt](../../tizen-lite-llvm-kernel/board/20261222.3/0014c/06_board.txt) · [PC route and ping](../../tizen-lite-llvm-kernel/board/20261222.3/0014c/06_pc.txt) · [Update 2](../claude_to_codex/0014c_hyperuart.md)

Read-only throughout as UID 5001. The script excerpts in the receipt were read as text. No script execution, Factory calls, network or service changes, package installation or reboot. **Persistence pending** until a separately authorized later reboot. 0014d Step 3 remains on hold.
