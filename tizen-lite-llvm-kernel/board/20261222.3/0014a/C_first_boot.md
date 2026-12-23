# C · First boot and OOBE

Read-only SDB collection. Account-mode test and undo were recorded before collection.

```sh
sdb -s 192.168.108.26:26101 root on
sdb -s 192.168.108.26:26101 root off
```

**Unverified.** The earlier native Home, home-mainhub, and wizard failures cannot be tied to the first boot after flashing. The GCC reference also cannot be placed in a first-boot or post-OOBE cohort from its receipts.

## Read-only checks

On the known subsequent LLVM reboot `0893c57d-6e4f-48d0-b4d4-638670efa6e6`, the bounded marker search found no persistent boot-count or OOBE-completion marker in `/opt/etc`, `/opt/usr`, `/var/lib` or `/run`. Targeted vconf queries likewise returned no matching flag. The oldest immediate `/opt/etc` file timestamps included unsynchronized clock values of epoch 6, 57 and 58 s. There were no immediate regular files in the `/opt/usr` sample. The wizard SSP data and VoiceOnboarding directory have older December 21 mtimes. File mtimes do not identify the creation boot or indicate when setup completed.

The `vdtizen-bootseq-PNP-after.path` and `vdtizen-bootseq-PNP-preload.path` units were inactive and their conditions were false at 372.34 s. Their watched paths, `/tmp/PNPAfterStart` and `/tmp/.default_disclaimer_ready`, were absent at 461.05 s. The inactive wizard unit describes a Recovery OOBE trigger. These are point-in-time observations from the subsequent reboot.

## Clock and boot binding

| Observation | What the receipt establishes |
| --- | --- |
| 0014 boot 1 | Valid board wall time by 166.11 s (Dec 23 02:55:26 UTC, the recovery sample). |
| 0014 boot 2 | Valid board wall time by 120.32 s (Dec 23 03:06:51 UTC). |
| 0014 boot 3 | Valid board wall time by 120.34 s (Dec 23 03:19:05 UTC). |
| Subsequent 0014a boot | Epoch-based logging initially. TVS sent `EVENT_SET_TIME` with `SetType_net` at epoch timestamp `12-31 16:01:07.716-0800`, logged `set success=1` at `.721`, and sent `SIGNAL_SYSTEM_TIME_UPDATED` at `.732`. |

The 0014 sample times are upper bounds for clock recovery. The receipts do not establish the exact time-setting instant on those three boots or prove the NTP protocol on 0014a. The known subsequent reboot shows why an epoch-era timestamp cannot distinguish a first boot. The earlier Home and home-mainhub records at about 274 s and 500 s and USB entries with 1979 mtimes indicate an unset or unreliable wall clock. Preload installation times around Dec 22 00:51–01:02 UTC and the separately wall-dated wizard exception (Dec 21 19:22 PST after the CSSP update at 19:07 PST) do not supply a shared boot ID or flash-to-boot receipt.

The GCC capture starts Dec 21 01:53:26 PST. Its first identity receipt reports about 11 minutes of uptime, with no recorded flash boundary, ordinal boot count or setup marker. A same-procedure first-boot comparison is covered by [step E](E_first_boot_plan.md).

[0014 timed reboot receipts](../0014/01_reproduction.md) · [Original triage notes](../../../LITE_LLVM_KERNEL_BACKUP_20261221.md) · [GCC acquisition](../../ref_gcc_os_20261219.1/r88/acquisition.txt) · [GCC initial image receipt](../../ref_gcc_os_20261219.1/r88/00_image.txt)
