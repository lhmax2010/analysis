# 2 · Adapter probe, driver ownership and debug thread

At 20126.100154 s the kernel recognized an ASIX HyperUART dongle. The PHY attached at 20126.609222 s, `asix` registered **huart10** at 20126.610456 s and `usbnet probe completed` followed 20 μs later. The retained 19893.038–20509.249 s kernel window covers this attachment. It has no matching probe failure, GPL warning, version disagreement or unknown symbol. Earlier boot-time messages have rolled out. The module and interface observations verify enumeration and registration. They leave physical link and end-to-end communication untested.

## Why the name is huart10

The SHA-256 of the pulled `usbnet.ko` matches the board. In `usbnet_probe`, relocation `.L.str.30` points to `/opt/etc/HyperUART_IP_Addr`. The driver opens the file at text offset `0x1c8c`, reads one byte at `0x1cc0`, and on the HyperUART branch compares it with ASCII 48 at `0x1ce0`. The equal path builds `huart1%d` and the unequal path builds `huart%d`. The first available index 0 yields `huart10` for selector ASCII 0. The file bytes on .26 were `30 0a` (hex). This explains both the observed registration and why the exact `huart0` udev condition misses it.

## Driver and package checks

| Live module | License and modinfo dependencies | RPM inventory and VCS |
| --- | --- | --- |
| asix | GPL, usbcore, usbnet, phylink | tztv-kernel-perf, vdlinux 14565580 |
| usbnet | GPL, usbcore | tztv-kernel-perf, vdlinux 14565580 |
| ax88179_178a | GPL, usbcore, usbnet | tztv-kernel-perf, vdlinux 14565580 |
| ndp_preinit | GPL, empty depends field | tztv-media-kantsu2e-preinit-tv-perf, Lite 14423238 |

The live module paths are repacked. RPM ownership is taken from the corresponding `perf` paths in the RPM inventory. The active dongle's sysfs driver link resolves to `asix`. The scripts belong to the October 14 USB package revision ending 14350434. No source history here establishes a newer relevant change, or that the pinned revision causes the failure.

## DRV_DBG_UART

PID 278 reported state D in three samples over 2.03 s. All stacks contained `0xc00aeac0` and `0xbe245000+0x1cf70 [ndp_preinit]`. The module contains the thread name. Voluntary context switches advanced 2,380,353 → 2,380,469 → 2,380,587, with increasing runtime. The thread continued to wake and run. The kernel exposes no `/proc/278/wchan` or live module section addresses here.

The matching module's `_UTIL_ThreadUart` calls `get_cmd`, whose command-ready loop calls `msleep(1)`. This is consistent with the repeated sleep samples. Exact relocation of the live return address into that loop is unverified. The USB network startup scripts contain no dependency on that thread.

[Kernel log, stacks and package receipts](02_driver.txt) · [Driver and thread disassembly](02_disassembly.txt) · [Live module list and script ownership](01_inventory.txt)
