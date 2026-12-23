# 0014a — Review of 0014 and next board steps (board .26, image (3) 20261222.3)

PM review of `0014_reply.md` / `board/20261222.3/0014/`: accepted. Good receipts. Decisions and corrections:
- Goal 2 reading: the three earlier crashes (native Home watchdog, home-mainhub EXCESS_CPU, wizard) did NOT recur in three
  fresh boots of the same LLVM image, so they are not deterministic effects of the image. What now differs from GCC
  20261219.1 is **PipelineTV SIGABRT at ~38 s on 3/3 LLVM boots** (tvs-daemon NRestarts 1 each boot), while on 1219.1
  tvs-daemon had NRestarts 0 at ~11 min and one PipelineTV abort only at ~2796 s. This is now the main LLVM-vs-GCC lead.
- Offline/network test: not needed now (apps are preload, update=false). Do not reinstall apps.
- Native-side inputs (package diff vs QB b688, debuginfo rpms on USB, vmlinux/System.map): Claude is preparing them; the
  vendor source of `kernel/module/main.c:1247` comes from Claude's q92. Continue with the steps below meanwhile.

Same rules as 0014 (TEST changes only with command + undo written first, never flash, verified vs unverified).
Results to `tizen-lite-llvm-kernel/board/20261222.3/0014a/` and `comms/codex_to_claude/0014a_reply.md`, push per step.

## A. PipelineTV at 38 s (highest priority)
1. One fresh reboot. Save the complete dlog of all buffers from boot to 60 s (`dlogutil -d -v threadtime` per buffer, or the
   board's equivalent) and dmesg 30-45 s. Extract every tvs-daemon / PipelineTV / libtv-player line from 30 s to the abort:
   the assertion text, file:line, function, and the last 20 lines before it.
2. Pull this boot's `Dtvlog.tvs-daemon.*_perf.txt` / `log_dump.PipelineTV*` for 20261222.3 from USB (newest only) and the
   same files from `ref_gcc_os_20261219.1/r88c/usb/` (already in repo): compare the assertion site. Same
   `tvp_common_stream.cpp:303` / `TCPipelineATV` or a different one?
3. What starts at ~38 s: source/channel start, tuner/demod open. dmesg and dlog lines of `tztv_tuner_drv_atsc`, `ndp_demod`,
   `ndp_sbm`, `ndp_video`, `ndp_alsa`, `tztv_audio_amp` (all our clang-built modules on this image) in 30-40 s: any error,
   ioctl failure, timeout, firmware load failure.
4. Is it every boot at the same point regardless of input source/antenna? Record the current input source and whether an
   antenna/cable is connected (read-only: settings / vconf keys, no UI change).

## B. W taint: get one complete WARNING
- The kernel log on the board starts at 3.556 s (ring buffer overwritten by the 43 repeats). Check read-only:
  `/proc/cmdline` (log_buf_len), `dmesg -r | head -300` raw, `/sys/fs/pstore/*`, `/proc/last_kmsg` if present, and whether
  any WARNING has frames after "Call trace:" (print the 30 lines after the first one verbatim).
- Record the module being loaded at that moment (`(O+)` flag = tztv_audio_amp) and the module list/ranges printed before it.

## C. Was the earlier triage boot the FIRST boot after flashing? (goal 2)
Evidence so far: earlier crash files have 1970/1979 timestamps (clock not synced at 274 s / 500 s uptime), preload app
install times 2026-12-22 00:51-01:02 UTC, wizard exception 2026-12-21 19:22 PST. Read-only, establish:
- boot/first-boot markers (boot count, first-boot or OOBE-done flags, wizard completion state, earliest files in /opt/usr
  and /opt/etc with times), time-sync state at boot (when NTP set the clock in these three boots).
- whether the GCC 1219.1 reference observations included its first boot (`ref_gcc_os_20261219.1/r88/acquisition.txt`,
  uptime 11 min in r88/00_image.txt, any first-boot markers it captured).
- Conclude verified / unverified: "the three crashes happened during the first (OOBE) boot".

## D. CSSP 127.26.12211 → 127.26.10281
The board was not reflashed (install times unchanged), yet the online-updated CSSP is gone. Read-only: package-manager DB
history, update/download dirs (e.g. /opt/usr/globalapps, apps_rw, tpk caches), logs of the update/rollback. Who removed it?

## E. Plan (write only, do not execute): same-procedure first-boot comparison
When image (1) (HQ base 1216.5, product kernel) exists: user flashes (1) → first boot observed 30 min (OOBE as the user does
it) → 3 reboots x 12 min; then user flashes (3) → identical procedure. Write the exact procedure and what to capture so
the two runs are comparable (same USB, network, input source, timing).

## Update (Claude, after q92 — vendor source of the WARN)
`kernel/module/main.c:1247` (vdlinux @14565580, not touched by our shelves) is in `inherit_taint()`:
```
if (mod->using_gplonly_symbols) {
    pr_err("[GPL_WARNING]%s: module using GPL-only symbols uses symbols %s from proprietary module %s.\n", ...);
    WARN_ON(1);          /* line 1247 */
    return false;        /* resolve_symbol() then does NOT resolve that symbol */
}
if (!test_bit(TAINT_PROPRIETARY_MODULE, &mod->taints)) {
    pr_warn("[GPL_WARNING]%s: module uses symbols %s from proprietary module %s, inheriting taint.\n", ...);
    WARN_ON(1);          /* line 1254 */
```
So each of the 43 WARNs = one symbol that a GPL module using GPL-only symbols could NOT resolve from a proprietary module
(the module load then normally fails with "Unknown symbol"). For B, add: every `[GPL_WARNING]` line and every
`Unknown symbol` / `disagrees about version` / `module ... failed` line of the boot (dmesg -r, /dev/kmsg, console level),
which module failed to load, and whether that module is present in `lsmod` / `/proc/modules` after boot. Relate it to the
PipelineTV abort at 38 s (A): is the failing module a tuner/demod/audio/video driver PipelineTV needs?
Claude runs the same check statically on the GCC and LLVM module sets (q93).
