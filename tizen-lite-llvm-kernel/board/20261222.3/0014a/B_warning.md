# B · Early module-loader warning

Board 192.168.108.26:26101, release 20261222.3. The read-only capture checks the surviving kernel ring and loaded modules on the same boot as step A. SDB account mode test and undo, recorded before the read:

```sh
sdb -s 192.168.108.26:26101 root on
sdb -s 192.168.108.26:26101 root off
```

## Source match

The vendor q92 source at vdlinux `@14565580` identifies `kernel/module/main.c:1247` as the `inherit_taint()` rejection branch. When a requesting module already uses GPL-only symbols and requests a symbol from a proprietary module, the kernel emits `[GPL_WARNING]` at error level, warns and returns false. The caller `resolve_symbol()` leaves **that symbol unresolved**, normally resulting in an `Unknown symbol` diagnostic when the loader cannot complete resolution. Line 1254 is a separate warn-and-inherit path. The q92 update identifies 43 WARNs as rejected resolution attempts. That count does not identify how many distinct callers or names were involved, or their final load status. [q92 source excerpt](../../../../comms/claude_to_codex/0014a_followup.md#update-claude-after-q92--vendor-source-of-the-warn)

## Evidence and limits

- Current boot `0893c57d-6e4f-48d0-b4d4-638670efa6e6` had taint `4609` (P/W/O). At 224.79 s its raw ring started at 5.024599 s. There was no `log_buf_len` override, pstore path or `/proc/last_kmsg`. This boot yielded no retained WARNING frames.
- At 785.24 s, `dmesg -r` covered the surviving 178.325138–785.661151 s interval. A read-only, nonblocking `/dev/kmsg` sample returned the earliest 4,096 records then available on that reader, 179.197165–452.424285 s. Console level was 4 (`/proc/sys/kernel/printk` reported `4 4 1 5`). The retained snapshots and earlier 0014 boot excerpts contained no `[GPL_WARNING]`, `Unknown symbol`, `disagrees about version` or `module ... failed` matches. The ring had already overwritten the load window, and the historical 0014 early capture filtered on warning/trace headers. Boot-wide message coverage and the failed consumer, provider, symbol names and final insertion result remain unverified.
- The earlier 0014 boot 2 preserves a trace from fastinit at 3.467582 s and a second complete trace at 3.468357 s. Its pre-WARN module list shows `tztv_audio_amp(O+)` at 3.467235 s. The `+` means initialization was in progress. That listing alone cannot identify the symbol requester or prove an insertion failed. The linked evidence includes the recorded ranges and the first detailed call trace with the next 30 lines.
- On the step A boot, `/proc/modules` and `lsmod` at 785.24 s show all six tracked drivers loaded: `tztv_audio_amp`, `tztv_tuner_drv_atsc`, `ndp_demod`, `ndp_sbm`, `ndp_video` and `ndp_alsa`. The GCC reference lists all six. The [0014 comparison](../0014/02_gcc_diff.md) records GCC taint 4609. Its retained log begins at about 86 s, leaving the exact GCC warning site unverified.

## Link to A

The rejected relocation requests are a concrete early module-loader lead. Step A establishes that libtv-player rejected `tuner_id=-1, tuner_num=0` at 38.917 s after TVS reported one tuner, followed by SIGABRT at 39.457 s. There is no captured requester, missing driver, or device-registration failure to link the two events. Loaded state after boot also leaves transient insertion or initialization failure open. q93 can compare the requesting modules and proprietary providers in the two shipped module sets. An authorized serial capture from power-on would establish the runtime rejection lines, loader outcome and registration order. Pair those with the TVS/libtv-player tuner counts on the same boot.

[Warning and module evidence](B_warning_evidence.txt) · [Full historical boot 2 excerpt](../0014/01_boot2.txt#L2789) · [Step A](A_pipeline_tv.md) · [GCC kernel/module receipt](../../ref_gcc_os_20261219.1/r88/04_kernel_modules.txt)
