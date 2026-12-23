# 1 · HyperUART on .26, 20261222.3

Read-only checks on boot `0893c57d-6e4f-48d0-b4d4-638670efa6e6`. The temporary SDB mode command and its undo were recorded before privileged reads of the kernel logs, process stack and service status. Restore owner UID 5001 after each capture.

```sh
sdb -s 192.168.108.26:26101 root on
sdb -s 192.168.108.26:26101 root off
```

The [Visual TMT guide follow-up](05_visual_tmt.md) identifies the Factory key, the handler and the observed selector value.

## Startup and configuration

**On this image HyperUART uses USB Ethernet.** The live AX88772A (USB 0b95:772a) binds to `asix` and appears as `huart10`, down. The startup scripts look for `huart0`. The board has two separate 16550A ports on the platform `of_serial` driver, with console output on ttyS0. The HyperUART scripts do not open these TTYs.

- `hyper_uart_scripts-perf 1.0-1`, VCS 12387865, has an empty file list. `vdlinux-usb-modules-perf 2.0-1`, VCS ending 14350434, owns all three scripts under `/prd/etc/HyperUART/` and the USB udev rule. Its package list contains `HyperUART_IP_Addr_perf`. The active path `/opt/etc/HyperUART_IP_Addr` is outside the RPM ownership database.
- Fastinit logged loading usbnet and asix, then executing `sdbd_start.sh` at 4.104 s. The additional hotplug rule in `61-persistent-usbnet.rules` matches only a `huart0` add event. The separate `org.tizen.tv.usb_modules.service` is inactive with `bad-setting` and its ExecStart lines are commented. Fastinit supplies a working module-load path here.
- `sdbd_start.sh` sources `huart_lib.sh` and reads the selector and Buxton system key `db/sdk/develop/mode`. **Current mode 1 exits at the first guard.** In modes 0 or 2, selector 0 takes the factory-disabled branch. The selector was 0 at 24.392 s in the boot log and remained 0 at this check. The boot-time mode is unverified.
- For an enabled selector (1–10 or manual −1), the script waits up to about 20 s for `/sys/class/net/huart0`. In modes 0 or 2 it configures the interface and SDK peer and starts sdbd. `huart0_ipsetting.sh` has no executable body beyond its interpreter line. The scripts can write configuration and start or stop services, so this investigation traced their control flow from the installed files.
- SDB is active via its TCP socket. TargetView listens on 8888 and its listed interface-specific rule names `huart0`. The related device units are plugged. The per-unit current-boot journal queries returned no journal files. Systemd timestamps place the ASIX device attachment hours after startup.

[Package, script, interface and unit receipts](01_inventory.txt) · [Same-boot startup dlog](01_startup.txt) · [Original capture hashes](../0014a/A_raw_capture_sha256.txt)
