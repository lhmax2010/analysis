# D · CSSP package history

Read-only SDB collection. Account-mode test and undo were recorded before collection.

```sh
sdb -s 192.168.108.26:26101 root on
sdb -s 192.168.108.26:26101 root off
```

**Active CSSP returned to preload version 127.26.10281. The mechanism, time and actor are unverified.**

| Source | CSSP version | Preload | Update | Package-manager install time |
| --- | --- | --- | --- | --- |
| Earlier `pkginfo` and manifest | 127.26.12211 | 1 | 1 | `1797908821`, Dec 22 03:07:01 UTC (Dec 21 19:07:01 PST) |
| Current global parser DB and installed manifest | 127.26.10281 | true | false | `1797901068`, Dec 22 00:57:48 UTC (Dec 21 16:57:48 PST) |

The earlier RPM remained `com.samsung.tv.CSSP-26.10281-1.armv7l` while the active TPK was 127.26.12211. On boot `0893c57d-6e4f-48d0-b4d4-638670efa6e6` at 372.78 s, SQLite read-only queries of the global parser returned the following rows.

```text
package|package_version|package_preload|package_update|installed_time|first_installed_time
com.samsung.tv.CSSP|127.26.10281|true|false|1797901068|1797901068
package|update_version|update_type
com.samsung.tv.CSSP|127.26.10281|none
```

The installed manifest at `/opt/usr/apps/com.samsung.tv.CSSP/` confirms 127.26.10281. There were no CSSP rows in the owner parser DB or the update failure table `fail_info(pkgid,version,fail_count)`. Both parser databases expose current package/update records. The enumerated schemas had no historical transaction table. The global parser DB mtime covers all packages and cannot date the change to CSSP.

The bounded metadata and log search checked the global apps/download paths and owner `apps_rw`. The global `/opt/usr/globalapps`, `/opt/usr/apps_rw`, `/opt/usr/download` and `/usr/share/preload` were absent. The owner CSSP directory contains app data with Dec 21 17:10:09 PST mtimes. The search found no matching cached CSSP TPK or rollback log in the locations checked. No CSSP package-change record was recovered from the queried main/system dlog. The system buffer returned `write failed (Resource temporarily unavailable)` during readback, so its coverage was incomplete.

The operator reports the image was not reflashed. The two package receipts bound the change to the observation gap, but do not establish an uninstall, rollback, refresh or any actor. No applications were reinstalled for this check.

[Earlier CSSP package receipt](../followup3/cssp.txt) · [Original triage notes](../../../LITE_LLVM_KERNEL_BACKUP_20261221.md)
