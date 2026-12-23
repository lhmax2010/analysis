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
