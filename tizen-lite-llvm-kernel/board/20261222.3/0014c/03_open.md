# 3 · Read-only opening check

The script reads the selector and developer mode before checking the interface. Repeating those reads under UID 5001 returned `0` and `1` respectively, both with exit status 0. Buxton was available. With those inputs `sdbd_start.sh` exits successfully at the mode check before trying to configure an interface. Running the mutating script was unnecessary.

I also checked the interface that its enabled path requires. The script's `test -d /sys/class/net/huart0` returned 1. The following independent read-only probes show the error at that path.

| Probe | Observed result |
| --- | --- |
| `stat /sys/class/net/huart0` | Exit 1, `No such file or directory` |
| Read `/sys/class/net/huart0/operstate` with cat and gawk | cat exit 1, gawk getline −1, ERRNO string `No such file or directory` (Linux ENOENT, 2) |
| `/sbin/ifconfig huart0` without configuration arguments | Exit 1, `huart0: error fetching interface information: Device not found` |
| Read `/sys/class/net/huart10/operstate` | Exit 0, `down`. Flags `0x1002` lack IFF_UP. RX and TX packet counts both 0. |

The ENOENT applies to the explicit sysfs probes. The [guide update](05_visual_tmt.md) identifies Visual TMT and the Factory selection. The exact PC error remains unverified. No configuration writes, unit changes, interface activation or reboot were performed.

[Exact readback and statuses](03_checks.txt) · [Script and driver path](01_path.md)
