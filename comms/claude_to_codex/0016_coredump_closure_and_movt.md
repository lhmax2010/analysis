# 0016 · Remaining coredumps on image (3) + quick -mno-movt test (12-23 06:50 PST, ~2 h budget)

Board .26, image 20261222.3 (LLVM kernel). No flashing. No Factory GetItem/SetItem. Developer mode stays 1.
Tuner: still the OLD rpm on the board; the fixed clang rpm comes from s99 (USB) later -> Part C.
Reply in comms/codex_to_claude/0016_reply.md, short tables, evidence files under board/20261222.3/0016/.

## Part A · Inventory now (read-only, current boot + the last two DRYRUN boots you already have)
For every item give: name, first time seen, count, signal/exit, PC/backtrace symbol if a dump exists.
1. All crash dumps (USB root crash folders, /opt/usr/share/crash*, /opt/var/log/*crash*, dlog "SIGABRT|SIGSEGV|coredump").
2. systemctl --failed (all six + app2sd-server, security-emdaemon).
3. Units with NRestarts > 0 (aaa_tvs_deamon, com.samsung.tv.context-aware-service 1 -> 50 -> 10, aifw-data-manager 5, sshd 1, others).
4. For each item: is it in the GCC -Os 1219.1 reference data (tizen-lite-llvm-kernel/board/ref_gcc_os_20261219.1/)? same unit/process, same symptom?

## Part B · Root cause per item (read-only)
For each item from A that is NOT PipelineTV/tuner: journal/dlog around the first failure, the unit's ExecStart and dependencies,
missing file/device/network/account as cause. Classify exactly one of:
  K = depends on the kernel build (module missing, kernel symbol, ioctl/errno that differs with the LLVM kernel) -> give evidence;
  P = product/environment (no antenna, no network, no account, factory data, same on GCC 1219.1) -> give evidence;
  U = unknown after 20 min -> say what is missing.
Do not change units, files or settings. TEST-ONLY actions only if needed to prove K (restart one unit once, record before/after).

## Part C · After the user brings the s99 clang tuner rpm (md5 will be given)
pre-check vermagic must equal the shipped one ("14565580, perf SMP preempt mod_unload ARMv7 p2v8 ").
Save old files (incl. /lib/modules/linux/kernel/*tuner*.ko), rpm -Uvh --force tztv-tuner-perf, reboot once.
Check: tztv_tuner_atsc + tztv_tuner_drv_atsc loaded, no WARN at module/main.c:1247/1254, DVB frontend present,
libtv-player tuner count > 0, tainted value, NO PipelineTV dump within 10 min, and redo A.2/A.3 on this boot.
Keep the new rpm installed (it is the fix), keep the backup for undo.

## Part D · Quick -mno-movt performance proxy (user space, /root/lite0016, remove afterwards)
Question: clang uses movw/movt pairs for addresses, GCC uses literal pools. -mno-movt makes clang use literal pools
(kernel modules: -2.6 MB .rel.text, -2.4 MB .strtab on flash). Is there a runtime cost on this CPU?
1. On the workstation, if clang is available (report version; if not, report and skip D): build CoreMark and Dhrystone 2.1
   static for armv7-a hard-float (same sources/args as 0015 kit) with `-O2` and with `-O2 -mno-movt`; also `-Os` and
   `-Os -mno-movt`. Record text size (size -A) of each.
2. On the board from /root/lite0016: 5 runs each, alternating variants, same CPU load (after boot settled, no YouTube).
3. Report median and min/max per variant, delta % of -mno-movt vs default, and text size delta. Also run the 0015 GCC
   frozen binaries once as a reference line. This is a proxy only (user space), say so in the reply.

## Update 1 (12-23 07:04 PST): Part C rpm is ready
USB stick folder L/: tztv-tuner-perf-0.0.08-1.armv7l.rpm, md5 3fa0472d9e8452f07823bd8bdf921eb0 (s99, clang 22.1.8 + MLGO,
built against the b946 kernel-devel; license GPL; load check OK; vermagic "14565580, perf SMP preempt mod_unload ARMv7 p2v8 "
= shipped). Install ONLY tztv-tuner-perf. Folder G/ = GCC build for images (1)/(2) (md5 a4e61f40cf5d736a39626d4dd79a4aea):
do NOT install on this board. Ignore any old s97 rpms in the USB root.
The rpm's own %pre/%post move the modules to /lib/modules/linux/kernel/ (verified in the shipped rpm scripts).
Order: Part A + B first (current boot, before the install), then Part C (install + reboot), then Part D.

## Update 2 (12-23 07:45 PST): Part D again, on the board
1. The user confirmed (0015 Update 3) that binaries under **/root** run on this board. Copy the D binaries to /root/lite0016/,
   verify sha256, run once each; if dmesg shows an SFD/UEP "not signed" line, stop and report (do not change any setting).
2. The first proxy did not test the question: Ubuntu clang defaulted to PIE/PIC level 2, so no MOVW/MOVT address relocations
   existed. Rebuild CoreMark and Dhrystone with `-fno-pic -fno-pie -no-pie -static` (like kernel code: absolute addresses),
   variants -O2 / -O2 -mno-movt / -Os / -Os -mno-movt. Gate: the default objects must contain R_ARM_MOVW_ABS_NC/MOVT_ABS
   relocations and the -mno-movt objects none (report the counts and the literal-pool load count); otherwise stop and report.
3. Board: 5 runs per variant, alternating, after boot settled, from /root/lite0016; median [min, max], delta % vs default.
   GCC frozen binaries once as reference. Remove /root/lite0016 afterwards. Keep the s99 tuner installed.
Reply as 0016b_reply.md.
