# 2 · Single ATSC insertion test on .26

Recorded before execution. Use the path from the fastinit list, after checking the same boot, the consumer's absence, its internal name and SHA-256, the live provider and `panic_on_warn=0`. Collect kernel messages without clearing the ring.

```sh
sdb -s 192.168.108.26:26101 root on
sdb -s 192.168.108.26:26101 shell /sbin/insmod /lib/modules/linux/kernel/tztv_tuner.ko
```

Conditional undo only if the test loads the consumer. Use ordinary removal and reboot.

```sh
sdb -s 192.168.108.26:26101 shell /sbin/rmmod tztv_tuner_atsc
sdb -s 192.168.108.26:26101 shell /usr/sbin/reboot
```

Restore owner mode after the check, verifying UID 5001.

```sh
sdb -s 192.168.108.26:26101 root off
```

## Observed result

**Insertion failed, exit 1.** The board reported `insmod: ERROR: could not insert module /lib/modules/linux/kernel/tztv_tuner.ko: Unknown symbol in module`. The one attempt ran at uptime 6590.12–6590.26 s on the inventory boot. The consumer remained absent, the provider remained Live with zero references, and taint remained 4609. The conditional removal and reboot were unnecessary. Owner mode was restored and verified. The sorted USB coredump filename digest matched the pre-test inventory.

The live `dmesg -W --color=never` reader started before insertion. From 6590.143374 to 6590.226649 s it captured **57 distinct rejected symbols**. Each `[GPL_WARNING]` names consumer `tztv_tuner_atsc` and proprietary provider `tztv_tuner_drv_atsc`. Each is followed by a WARN in PID 2703 at `kernel/module/main.c:1247 0xc00a9824` and an `Unknown symbol` with the same name and `err -2`. This matches q93's prediction of 57 for this image. These are the manual test's messages. The original boot-time insertion log remains incomplete.

The immediate `dmesg -r` readback already began partway through the third trace. Its 54 GPL lines, 54 WARNs and 55 unknown-symbol lines match the tail of the live capture after removing priority prefixes. The 171 relevant live lines are reproduced verbatim in order.

### First ten rejected symbols in kernel order

1. `tuner_vlog`
2. `tztv_tuner_hwc_log`
3. `g_tuner_obj`
4. `tztv_tuner_i2c_write`
5. `tztv_tuner_i2c_read`
6. `ATSC30_TSCLK`
7. `tztv_tuner_vlog`
8. `Gpio_Config`
9. `Gpio_Read`
10. `Gpio_Write`

[Insertion, post-test state and account receipt](02_insmod.txt) · [Exact dmesg lines](02_dmesg.txt)

- Workstation live.raw SHA-256 `aeac12760c0cd9a8bdef863b5622777c8edfc900b08e4d8e51fe1c8e3fc39577`
- Workstation ring.raw SHA-256 `876b867510fd1d2fe851b2767ecc28e5683c6daf9d8f677a0dabedf35810182a`
