# 0014d · Shortened tuner test on .26, 20261222.3

**STOP at Step 1. Both s97 PERF modules fail the vermagic comparison.** The consumer and provider have the same mismatch. Quotation marks below delimit the values including one trailing space.

```text
Shipped  "14565580, perf SMP preempt mod_unload ARMv7 p2v8 "
s97      ", perf SMP preempt mod_unload ARMv7 p2v8 "
```

| Pre-check | Verified result |
|---|---|
| Board | T-KSU2EJAKUC-0101-PERF-202612220925, kernel 6.12.60, clang and LLD 22.1.8. Root overlay mounted rw. |
| USB MD5 | PERF `fe69286e3323c63ba814ff881818d257` and plain `0a631ce9d9788176ccf254fc2f0c020e` both match. |
| Installed | Only `tztv-tuner-perf-0.0.08-1.armv7l`, VCS #14379278. Plain RPM excluded. Both USB RPMs report VCS #f74c10674fe775787d928fbe1ce23d5eac493eff. The s97 TEST-ONLY shelf CL 14596646 association is from the handoff and matching MD5s. |
| Consumer | `tztv_tuner_atsc`, GPL in both. Absent from the loaded module list. |
| Provider | `tztv_tuner_drv_atsc`, shipped Proprietary, s97 GPL. Shipped provider loaded with refcount 0. Baseline taint 4609. |

Installed and candidate PERF file lists match. Both listed `perf/*-atsc.ko` paths are absent on the board. The actual boot files are `/lib/modules/linux/kernel/tztv_tuner.ko` and `tztv_tuner_drv.ko`. Use those paths for any future backup and check that an update reaches them before attributing a boot to a new package.

Read-only pre-check as UID 5001. Used the board's modinfo on the shipped files and rpm2cpio on the USB PERF package. The workstation copy matched the USB MD5 and the extracted cpio stream matched the board's SHA-256. Workstation modinfo of each extracted ELF agreed with its embedded vermagic string.

Steps 2–3 were skipped under the explicit mismatch rule. No rmmod, insmod, install, reboot or board file changes. The fix's effects on frontend, tuner count, WARNs, taint and PipelineTV remain unverified. A replacement build must reproduce the shipped vermagic before the live test.

[USB MD5](../../tizen-lite-llvm-kernel/board/20261222.3/0014d/01_usb.txt) · [Board and RPM evidence](../../tizen-lite-llvm-kernel/board/20261222.3/0014d/01_precheck.txt) · [Exact module fields](../../tizen-lite-llvm-kernel/board/20261222.3/0014d/01_modinfo.json)
