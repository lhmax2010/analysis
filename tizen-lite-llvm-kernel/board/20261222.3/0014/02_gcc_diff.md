# 02 · Comparison with GCC -Os userland 20261219.1

20261219.1 uses GCC -Os for its userland and the HQ Clang 20 MLGO kernel image linked with GNU ld 2.43. Its kernel modules use GCC 14.2 per the handover. Image 20261222.3 uses our Clang/LLD 22.1.8 kernel and Clang-built module cohort. The Base snapshots, `vd_kernel-interfaces`, additional shelves and app update state also differ. The comparison cannot isolate a compiler, linker, module or Base effect.

The reference archive has selected package queries and app/build-info excerpts. It has no complete installed RPM or TPK roster. I collected the live 2,343-row roster and the TPK package, version, preload, update and install-time fields for 20261222.3. Claude can compare full QB Product and Base metadata for GCC QB b688/19698688 and the exact QB that published 20261222.3. Installed TPK update state still requires a same-boot package-manager export.

The GCC reference has a load average of **30.54** around 11 minutes. At about 76 minutes, it had **286,044 KiB** MemAvailable and **379,816 KiB** active swap. No matched 5-minute GCC sample was retained. Both images show a substantial D-state driver thread cohort. Those threads contribute to load average even when CPU is idle. The sampled LLVM pressure and CPU data apply only to these runs.

[Live RPM roster](rpm_qa.txt) · [Live app roster](tpk_apps.tsv) · [GCC identity](../../ref_gcc_os_20261219.1/r88/00_image.txt) · [GCC load](../../ref_gcc_os_20261219.1/r88b/01_load_os.txt)

## App version and install time comparison before network changes

Times are the UTC conversion of the package-manager database's stored epochs. `installed_time` equals `first_installed_time` for these four live rows. The same package IDs and flags also appear at the end of boot 1.

| App | Live 20261222.3 version | Installed UTC | Live state | GCC 20261219.1 version and installed time |
| --- | --- | --- | --- | --- |
| `com.samsung.tv.native-home` | 0.1.1 | 2026-12-22 00:51:19 | preload true, update false | Unverified. The reference shows `TA_native-home` as a running process. |
| `com.samsung.tv.home.mainhub` | 5.100.26421 | 2026-12-22 01:00:15 | preload true, update false | Unverified. The reference shows `home-mainhub` as a running process. |
| `com.samsung.tv.wizard` | 1.0.12 | 2026-12-22 01:02:23 | preload true, update false | Unverified. No package-manager row with version and install time in the reference. |
| `com.samsung.tv.CSSP` | 127.26.10281 | 2026-12-22 00:57:48 | preload true, update false | Unverified. The older LLVM exception used online-updated 127.26.12211. |

The network experiment was deferred per the user's follow-up. The reference cannot establish parity or a difference for these installed apps, and the live apps already report preload with no update. Reinstalling the same live versions would leave the comparison unresolved. Disconnecting at a later boot would leave installed updates in place. A clean reflash is unnecessary to recheck the live preload state. To measure first-boot update causality, the test needs a known initial app state and identical online versus isolated setup conditions on a separate authorized test. This task did not flash the TV.

[Live app roster](tpk_apps.tsv) · [GCC process sample](../../ref_gcc_os_20261219.1/r88b/SUMMARY.txt) · [Prior CSSP evidence](../followup3/cssp.txt)

At five minutes across the LLVM runs, the one-minute load was **28.57–29.09**, MemAvailable was **391,360–407,540 KiB** and swap used was **181,552–184,816 KiB**. The GCC reference sampled its memory later, so these values cannot establish a timing or memory-pressure cause. See the boot receipts for top threads, D-state processes, kswapd, PSI and zram swap at each sample. [Timed reproduction](01_reproduction.md)

Healthy native Home and home-mainhub snapshots expose syscall 168, `poll` on armv7l. For example, boot 1 has native Home polling six descriptors with a 1,000 ms timeout and home-mainhub polling fifteen descriptors with a 100 ms timeout. Those snapshots say where the healthy main threads waited. They cannot identify the prior native Home 100 ms `clock_nanosleep` loop or the prior home-mainhub RT thread. `wchan` was unavailable at the sampled task paths. The FD and map records show native Home's kdbus/event descriptors and home-mainhub's mapping of `libsscservice-api.so`. No matching driver-ioctl failure or version mismatch was identified in the sampled logs. A transient ioctl failure and the previously stuck RT thread's actual service target remain unverified. [Boot 1 task receipts](01_boot1.txt) · [ARM syscall table](https://github.com/gregkh/linux/blob/v6.12.60/arch/arm/tools/syscall.tbl#L184)

## Symptom-by-symptom result

| Symptom | 20261222.3 and 20261219.1 evidence | Difference implicated and confidence | Experiment for unresolved attribution |
| --- | --- | --- | --- |
| Native Home watchdog | Prior LLVM boot hit the app watchdog at 274 s in a 100 ms sleep loop. No corresponding marks in the three fresh LLVM boots or captured GCC records. | The app missed a heartbeat on the earlier boot. The trigger and any connection to Base, image, modules or `vd_kernel-interfaces` are unverified. | Capture the next failing boot's matched executable and thread stack. Trace the wait condition, heartbeat callback and its IPC replies while holding the package versions fixed. Use the same-Base image (1) for the kernel comparison once it is available. |
| home-mainhub EXCESS_CPU | Historical LLVM evidence records RT throttling and a user PC in `libsscservice-api.so` at +0x9976. No corresponding marks in either current set of cuts. | Prior userspace CPU fault verified in historical input. Exact function, data condition and any interaction with the audio driver remain unverified. | Match the core to the debug ELF and capture the failing RT thread's call chain and I/O errors before its app-policy watchdog fires. Compare the same source and input sequence on image (1) and (3). |
| Wizard MissingMethodException | The older LLVM boot had an online-updated CSSP app. The live preload pair shows no matching exception in the observed windows. GCC installed versions and launch coverage are unavailable. | Online-update row explains the old incompatible caller/library pairing. Update-state difference against GCC and the exact trigger on either image are unverified. | Obtain matching app metadata and compare the specific CSSP wizard flow on known preload versions against the updated app in a controlled test. |
| PipelineTV | LLVM 3/3 at about 38 s. GCC archive has `tvs-daemon` PipelineTV SIGABRT and ATV-path assertion at `tvp_common_stream.cpp:303` around 2796 s. | Shared failure signature. The exact LLVM assertion still needs a matching stack or dlog. | Read the newest LLVM crash's matching PipelineTV evidence, compare the failure point and trace the stream-open precondition. |
| W taint | LLVM fastinit warns at `kernel/module/main.c:1247` on all three boots. GCC records taint 4609, but retained dmesg begins at 86 s. | Kernel/module-loader row is verified for LLVM. Same source/predicate or compiler dependence across lanes remains unverified. | Symbolize the LLVM PERF trace and compare an early 0–10 s GCC serial capture. |
| Failed services | All seven failed unit names in the timed LLVM capture are in the GCC reference. kzram and bpftool failures have already been seen on both builds. | Shared product/service issues. The names and exits establish overlap. See Step 3 for per-unit attribution. | Compare individual unit dependencies and error text. Verify capability handling on both product builds. |

The older GCC trace also contains a synchronous kdbus timeout between native Home and tvs-daemon. It did not show the app-watchdog signal in the retained coverage. This is a concrete reason to keep TV-service timing and the Home watchdog as separate measurements.

[GCC abort stack and dlog](../../ref_gcc_os_20261219.1/r88c/usb/Dtvlog.tvs-daemon.1993_perf.txt) · [GCC failed units](../../ref_gcc_os_20261219.1/r88/05_failed_units.txt) · [Earlier LLVM fault evidence](../followup5/bt2_home-mainhub.txt) · [Earlier Home wait evidence](../followup3/tl_wait.txt)
