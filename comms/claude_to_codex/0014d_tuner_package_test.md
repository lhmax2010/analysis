# 0014d — Board test of the fixed tztv-tuner package on .26 BEFORE any new image (user decision)

The user copies `tztv-tuner-perf-0.0.08-1.armv7l.rpm` (built by Claude's s97: tztv-tuner @14577234 = HQ license fix
14425620 + our clang-fix edits, clang 22, LLVM kernel 6.12.60; md5 printed by s97, the user writes it into the hand-over
message) to the USB stick on .26 (/opt/media/USBDriveA1). Board: image 20261222.3, currently tztv-tuner-perf 0.0.08-1 from
@14379278 (tztv_tuner_atsc cannot load). CONFIG_MODVERSIONS is off, vermagic of all 348 .ko is identical (earlier check),
so the new modules are expected to load into the running kernel; verify.

Rules as 0014 (write command + undo before any change; never flash; verified vs unverified; no Factory calls).
Results to `tizen-lite-llvm-kernel/board/20261222.3/0014d/` and `comms/codex_to_claude/0014d_reply.md`, push per step.

1. Pre-check (read-only): md5 of the USB rpm = the md5 the user gives; `rpm -qpl` and `rpm -qp --qf '%{VCS}\n'`; compare
   its file list with the installed `rpm -ql tztv-tuner-perf`; vermagic + license (`modinfo`) of the new .ko vs the running
   kernel (`uname -r`, `/proc/version`); is the rootfs where /lib/modules lives writable (`mount`)?
2. Live module TEST without installing: copy the new tztv_tuner_drv-atsc.ko and tztv_tuner-atsc.ko to /tmp, `rmmod
   tztv_tuner_drv_atsc` (refcount 0 today), `insmod` the new drv then the new tztv_tuner_atsc. Record dmesg (expect no
   [GPL_WARNING], no main.c:1247/1254 WARN, no Unknown symbol), lsmod, tuner platform device driver link, DVB frontend node.
   Undo: rmmod both, insmod the original drv from /lib/modules, reboot.
3. Package TEST (only if step 2 is clean): save the installed rpm/files for undo (`rpm -ql tztv-tuner-perf | xargs tar`
   to USB), `rpm -Uvh --force --nodeps <usb rpm>`, reboot. Then 3 boots x 12 min as in 0014 step 1: tztv_tuner_atsc loaded,
   W taint gone or not (tainted value), DVB frontend present, libtv-player tuner count, PipelineTV / tvs-daemon aborts
   (NRestarts), other crashes. Undo: reinstall the saved files / `rpm -Uvh --force --oldpackage` of the original rpm, reboot.
4. Report: does the fixed package remove the 38 s PipelineTV abort and the 57x WARN on the LLVM image? Anything new?
