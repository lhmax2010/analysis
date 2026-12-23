# 0014c — HyperUART cannot be opened on board .26 (image 20261222.3): find the cause

User report: on the current LLVM-kernel image, HyperUART "cannot be opened" (why unknown). The user will add how they open
it (tool / key sequence / port) and whether it worked on the GCC -Os image 20261219.1 - ask in the reply if still missing.
Leads already in this repo: package `hyper_uart_scripts-perf 1.0-1` is installed (0014/rpm_qa.txt); kernel thread
`[DRV_DBG_UART]` (pid ~275-297) is in D state on all three boots (0014/01_boot*.txt) and also exists on GCC 1219.1
(ref_gcc_os_20261219.1/r88b). Remember the tuner case: a module that fails to load at boot because of
`inherit_taint()` / GPL rules (main.c:1247/1254, "Unknown symbol") or an outdated package CL looked like a mystery first.

Rules as 0014 (read-only first; TEST changes only with command + undo written first; never flash; verified vs unverified;
no license/file/unit changes). Results to `tizen-lite-llvm-kernel/board/20261222.3/0014c/` and
`comms/codex_to_claude/0014c_reply.md`, push per step.

1. What HyperUART is on this image: `rpm -ql hyper_uart_scripts-perf`, read its scripts/units (what they start, which
   device, which module, which vconf/key enables it), any related units (`systemctl list-units --all | grep -i -E 'uart|hyper'`,
   `systemctl status` of each, `journalctl -b -u <unit>`), and which kernel module / driver provides the debug UART
   (`lsmod`, `/proc/tty/drivers`, `ls -l /dev/tty* /dev/*uart*`, `/sys/class/tty/*`, the module that owns DRV_DBG_UART).
2. Is that driver/module loaded and working: dmesg (`dmesg -r`) lines for it, `Unknown symbol` / `[GPL_WARNING]` / probe
   errors, the D-state stack of DRV_DBG_UART (`cat /proc/<pid>/stack`, `/proc/<pid>/wchan`), its .ko license/depends
   (`modinfo`), and whether the package CL that ships it is old (rpm VCS field: `rpm -q --qf '%{VCS}\n' <pkg>`).
3. Try to open it the way the scripts do (only reads/opens, no config writes) and record the exact error (errno, message).
4. Compare with GCC 1219.1 evidence in `ref_gcc_os_20261219.1/` (same thread, same package, same errors?) and say what is
   different. Conclude: cause, owner (our kernel/module shelves, product package version, config), proposed fix.

## Update (user's guide, 12-23)
How the user uses HyperUART: it is the PC-side connection used by HQ's Visual TMT memory-analysis tool (Tizen 8.0+). Setup
per "HyperUART_User_Manual_V1.1.pptx" (HQ Confluence attachment, not in this repo). On the TV it is enabled in the Factory
menu: **Control > Sub Option > Serial Log On/Off > HyperUART : 1**.
Add to steps 1-3:
- Where that factory item is stored and who acts on it (factory/vconf key or file, the service or script that reads it at
  boot or on change - hyper_uart_scripts-perf is the first candidate), its current value on .26, and what it switches
  (which UART, which tty / kernel driver, DRV_DBG_UART?).
- With the value as the user set it (do not change it yourself; if it must be toggled for a test, write the command and the
  undo first and ask in the reply): is the HyperUART side running (process, open tty, driver bound), and the exact error.
- Same checks on the GCC 1219.1 evidence if it contains them.

## Update 2 (12-23 05:20 PST): user has now set HyperUART in Factory menu on the board
Re-check read-only (no Factory GetItem/SetItem, no writes): /opt/etc/HyperUART_IP_Addr value; ip -br link/addr (is the ASIX adapter huart0 or huart10, does it get an IP); the HyperUART service/script state and journal since boot (systemctl list-units | grep -i uart, journalctl -b | grep -iE 'huart|hyperuart|sdbd_start'); whether the serial log is reachable from the Working PC at the HyperUART IP (ping + the port in the user's guide). If it works, record the exact user steps and whether the setting survives a reboot (the 0014d reboot is enough to check this; no extra reboot). If it still fails, report the first failing step with evidence. Do this BEFORE 0014d step 3 (the install + reboot). Reply in comms/codex_to_claude/0014c2_reply.md.
