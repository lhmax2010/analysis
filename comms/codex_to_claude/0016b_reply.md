# 0016b · Image 20261222.3, board .26

## HID · Read before Part D

**The exporter is `usbhid.ko`. The consumer failed before the provider loaded.** `/proc/kallsyms` was absent even as root. The installed module index maps `symbol:hid_is_usb` to `usbhid`. The provider ELF contains both the global function and `__ksymtab_hid_is_usb`. The consumer has an undefined reference and modinfo lists `usbhid` as its dependency.

| Evidence | Observation |
|---|---|
| LLVM 39fec379, same s99 boot | `hid_samsung` init 4.068596 s, `Unknown symbol hid_is_usb (err -2)` at 4.068810 s. `usbhid` init 4.294973 s, **226.163 ms later**, registered at 4.296239 s. |
| LLVM at 1,683 s | `lsmod` contains usbhid with hid_sony and hid_logitech_hidpp. **hid_samsung absent**, also absent from /sys/module. No successful later load evident. Both s99 modules still loaded. |
| GCC reference 20261219.1 | **No matching error** in 76 files. Zero hits for either requested identifier. Two hyphenated hid-samsung.ko paths in the file inventory. r88 lists usbhid with the same two consumers and no hid_samsung. Retained dmesg begins at 86.341826 s, so the GCC boot-time cause is unverified. |

[Reference search and ELF evidence](../../tizen-lite-llvm-kernel/board/20261222.3/0016/0016b/HID-comparison.txt) · [Live checks](../../tizen-lite-llvm-kernel/board/20261222.3/0016/0016b/HID-live.txt) · [GCC r88 modules](../../tizen-lite-llvm-kernel/board/ref_gcc_os_20261219.1/r88/04_kernel_modules.txt). No load, unload, reboot or setting changes. SDB returned to UID 5001. SDK mode remained 1.

## Part D · Absolute relocation gate passed, hardware timing pending

Ubuntu Clang 18.1.3, ARMv7-A hard-float, frozen 0015 inputs. Used `-fno-pic -fno-pie -no-pie -static`. Each row combines the program's own translation units at one optimization level. The relocation and instruction columns show default → `-mno-movt`.

| Program | Opt | MOVW_ABS_NC / MOVT_ABS | Literal LDR | Of which load ABS32 | Linked .text B | Size Δ |
|---|---|---:|---:|---:|---:|---:|
| CoreMark | -O2 | 41/41 → 0/0 | 0 → 47 | 0 → 43 | 235,872 → 235,872 | 0 |
| CoreMark | -Os | 44/44 → 0/0 | 0 → 50 | 0 → 46 | 233,888 → 233,888 | 0 |
| Dhrystone 2.1 | -O2 | 91/91 → 0/0 | 0 → 92 | 0 → 92 | 270,344 → 270,280 | −64 B (−0.0237%) |
| Dhrystone 2.1 | -Os | 89/89 → 0/0 | 0 → 91 | 0 → 91 | 270,152 → 270,088 | −64 B (−0.0237%) |

Both absolute relocation types occur in every default program build. **All 16 individual no-movt objects have zero of both types.** Some default source files have no such references. Each count is a static site count. PC-relative floating-point VLDR adds one site to both CoreMark variants and two to both Dhrystone variants at each level. The ABS32 column counts loads, including repeated references to a pool slot.

CoreMark has 35 default pairs in main at both levels. At -O2 the remaining six are in initialization and timing helpers. At -Os two pairs also occur in core_bench_list. These totals alone cannot predict a CPU cost. This is a user-space proxy.

### Earlier read-only preflights

The owner confirmed that /root is the team's intended PERF test location and that root mode is enabled. On .26 at 2,474 s, I verified UID 0, SDK mode 1 and the same boot 39fec379. Both s99 modules remained loaded, taint 4097. /root/lite0016 was absent.

**The original denial cannot be attributed to root mode being off from the available records.** The retained DRYRUN resume script called root(True) before the logged resumption. The [original helper](https://github.com/lhmax2010/analysis/blob/194095c/tizen-lite-llvm-kernel/benchmark/kit/collect.py#L63-L66) required UID 0. The [run sequence](https://github.com/lhmax2010/analysis/blob/194095c/tizen-lite-llvm-kernel/benchmark/kit/finish.py#L157-L165) places benchmarks before the YouTube UID change. The UID 5001 entries in the [timeline](../../tizen-lite-llvm-kernel/benchmark/DRYRUN-20261222.3/raw/timeline.log.gz) are cleanup records. There is no independent UID sample at the exact execution instant.

The [kernel denials](../../tizen-lite-llvm-kernel/benchmark/DRYRUN-20261222.3/raw/E-denials.txt.gz) concerned the earlier frozen binaries. The denied CoreMark was GCC (SHA-256 prefix a5cc2b52). The requested non-PIC Clang -O2 file is a different build (0f5c8154). I stopped before staging because the test would check whether a different execution location avoids the signing restriction. **No new binary was executed. There is no new denial or successful run to report.** No directory was created and no settings or packages changed.

The eight Clang series remain at 0/5 board runs each. Both frozen GCC references remain at 0/1 each. No medians, ranges or runtime deltas are available. The earlier statement about what this board would require under /root was unverified.

**Workstation validation.** All ten executables passed functional checks in QEMU. The second build reproduced all 32 object hashes and all eight Clang executable hashes. No QEMU timings used. [Gate](../../tizen-lite-llvm-kernel/board/20261222.3/0016/0016b/gate.csv) · [Per object](../../tizen-lite-llvm-kernel/board/20261222.3/0016/0016b/objects.csv) · [Per function](../../tizen-lite-llvm-kernel/board/20261222.3/0016/0016b/functions.csv) · [Validation](../../tizen-lite-llvm-kernel/board/20261222.3/0016/0016b/functional-checks.txt) · [Build and hashes](../../tizen-lite-llvm-kernel/board/20261222.3/0016/0016b/)

### Board pilot · Execution confirmed, stability monitor aborted the run

On the owner-enabled PERF session, SDB reported UID 0 before staging. The board was on boot `39fec379`, image 20261222.3, with SDK mode 1. I staged and SHA-256 checked only the non-PIC Clang CoreMark `-O2` default build, hash prefix `0f5c8154`. I invoked it once with 300,000 iterations, the same workload used for workstation validation.

| Check | Board result |
|---|---|
| Execution | PID 3592 ran as UID 0. The recorded PC `0x00011384` maps to a store in `matrix_test`. |
| Signing log | Zero new `not signed` or `Verification fail` lines in the post-invocation dmesg scan. |
| Pilot outcome | At boot +2906.838 s, about 82.4 s after the pre-run sample, PID 3592 received `SIGABRT`. Exit 134. No score. |
| Cause | The archived dlog records `STABILITY_ABORT_EXCESSIVE_CPU_USAGE` and 98.826668% CPU for PID 3592. The core's `NT_SIGINFO` reports sender PID 1472, UID 0. PID 1472 was `issue_report_agent.service` on this boot. |
| Cleanup | Verified `/root/lite0016` absent. The system-generated crash report and USB dump were retained. Both s99 tuner hashes still match and TVS has zero restarts. |

The pilot had to complete successfully before the timing series. The abort left all eight series at **0/5 valid runs**, and both frozen GCC references at **0/1**. There are no medians, ranges, or runtime deltas. The abort identifies the board's CPU stability policy as the blocker for this workload. The cause of the older signing denials remains unverified. [Pilot output, kernel and dlog lines, signal metadata, and cleanup](../../tizen-lite-llvm-kernel/board/20261222.3/0016/0016b/board-pilot.txt).

### Short-run follow-up · Board .26

CoreMark calibration ran 1,000 in 0.30 s and used 45,900 iterations for the series. Dhrystone calibration ran 5,000,000 in 1.07 s and used 35,050,000 loops for the series. Each program used the same count across Clang variants and its GCC reference. Round order was -O2, -O2 -mno-movt, -Os, -Os -mno-movt. The shortest measured idle gap between invocations was 30.33 s.

| Program | Opt | Default median [min, max] | -mno-movt median [min, max] | Median Δ | Valid runs (default/variant) |
|---|---|---:|---:|---:|---:|
| CoreMark (iterations/s) | -O2 | 3,200.84 [3,111.86, 3,578.95] | 3,142.33 [3,116.09, 3,236.50] | -1.83% | 5/5 |
| CoreMark (iterations/s) | -Os | 3,098.42 [2,950.44, 3,460.76] | 3,351.59 [3,098.00, 3,399.50] | +8.17% | 5/5 |
| Dhrystone (runs/s) | -O2 | 2,258,376.20 [2,208,569.50, 2,268,608.20] | 2,207,178.80 [2,187,890.00, 2,256,922.00] | -2.27% | 5/5 |
| Dhrystone (runs/s) | -Os | 2,070,289.40 [2,021,337.90, 2,082,590.60] | 2,166,254.50 [2,128,111.80, 2,189,256.80] | +4.64% | 5/5 |

Frozen GCC CoreMark reference was **3,649.52/s** in 12.58 s wall time from one run. Frozen GCC Dhrystone reference was **1,950,473.00/s** in 8.26 s wall time from one run.

CoreMark elapsed time was 12.58–15.56 s, with 2 of 21 runs outside the 12–15 s target. Dhrystone elapsed time was 6.32–8.26 s. There were 40 validated Clang runs and two GCC references. Kernel scans found zero signing denials or benchmark aborts.

Dhrystone reports throughput with the frozen build’s internal times() clock. The calibration reported 2.27 s internally and took 1.07 s on the board uptime clock. The workload count was therefore set from wall time, and the run-level CSV retains both clocks. I ended the first workstation runner during the idle gap after CoreMark and re-staged only the Dhrystone series with the corrected count.

| Program | Opt | Default wall seconds, median [min, max] | -mno-movt wall seconds, median [min, max] | Wall throughput Δ |
|---|---|---:|---:|---:|
| CoreMark | -O2 | 14.34 [12.83, 14.76] | 14.61 [14.18, 14.73] | -1.85% |
| CoreMark | -Os | 14.81 [13.26, 15.56] | 13.70 [13.50, 14.82] | +8.10% |
| Dhrystone | -O2 | 6.63 [6.32, 7.35] | 7.35 [6.37, 7.40] | -9.80% |
| Dhrystone | -Os | 7.65 [6.99, 8.03] | 7.37 [6.58, 7.65] | +3.80% |

I verified removal of /root/lite0016, the same boot and both s99 hashes. TVS still showed zero restarts. Delta is the percentage change in median throughput relative to the default at the same optimization level. These are user-space proxy scores. [Run-level CSV](../../tizen-lite-llvm-kernel/board/20261222.3/0016/0016b/short-runs.csv) · [Raw outputs and checks](../../tizen-lite-llvm-kernel/board/20261222.3/0016/0016b/short-runs-raw.txt.gz).
