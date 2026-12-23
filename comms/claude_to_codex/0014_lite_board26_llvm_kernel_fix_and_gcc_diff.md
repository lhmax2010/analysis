# 0014 — Tizen Lite KantSU2e LLVM-kernel image on board 192.168.108.26: fix every issue, and explain why the GCC -Os image does not show them

Repo: lhmax2010/analysis (git pull first). This is a new task line for you (Tizen Lite, not the regular KantSU2e line of
0001..0013z). Read `tizen-lite-llvm-kernel/LITE_LLVM_KERNEL_BACKUP_20261221.md` completely first (scope, images (1)-(4),
base A, manifests, shelves, sections 10-14).
Note: the board data in `tizen-lite-llvm-kernel/board/20261222.3/` was collected on 12-21/22 by the Codex of the GCC -Os
line (another project) by mistake. Use it as input, but re-check anything you build on. From now on this line's board
work is yours only.
Deliverables: files under `tizen-lite-llvm-kernel/board/<release>/0014/` (release = the one the board reports) and the
reply `comms/codex_to_claude/0014_reply.md` (short: table + links to the files). Commit and push after each step.

## Rules
- Board: sdb 192.168.108.26:26101. You may run read-only commands, collect logs, pull files and `reboot` the board.
  Anything that changes the board (install/remove rpm or tpk, edit files under /etc or /usr, disable a service,
  change network) only as a TEST: write the exact command and the undo command into the step file first,
  then do it, then undo it unless the step says to keep it. Never flash the board.
- Conclusions only from evidence you collected; everything else is labelled "unverified" or "hypothesis".
- Memory measurements (if any) start with `echo 3 > /proc/sys/vm/drop_caches`.
- Do not push whole cores or images; push summaries, backtraces, log excerpts (< 1 MB per file).
- No warning suppression in any proposed code fix (no -Wno-*, no -Wno-error, no pragma). A proposed fix names the
  package, file, function and the exact change; Claude turns it into a TEST-ONLY shelve.
- Coredumps can also be on the USB stick (/opt/media/USBDriveA1). Check it every time.

## Read first (already known, do not redo)
- `tizen-lite-llvm-kernel/LITE_LLVM_KERNEL_BACKUP_20261221.md` sections 10-13 and
  `tizen-lite-llvm-kernel/board/20261222.3/` (SUMMARY.md, followup*/): team-launcher SIGABRT = smart-deadlock app
  watchdog at 274 s (main thread in 100 ms clock_nanosleep loop); home-mainhub SIGABRT = STABILITY_EXCESS_CPU at 500 s
  (RT thread 981 spinning in libsscservice-api.so +0x9976, hash-bucket walk, RT throttling from 313 s); wizard
  MissingMethodException from an online-updated CSSP tpk 127.26.12211 (2027 app); tainted 4609 (P+W+O), W source in the
  first 7 s; kzram.service / bpftool.service failed (same on the GCC image: product issues); load ~28 from D-state kthreads.
- GCC -Os image 20261219.1 on the same board (copied into this repo: `tizen-lite-llvm-kernel/board/ref_gcc_os_20261219.1/`,
  README.md + r88..r88h; note its load average was ~30 at 11 min too): display up, **no smart-deadlock records**, tvs-daemon/settings-service NRestarts 0. Remaining
  there: browser needs cynara 0.27.1, tvs-daemon ATV assert once, account-extra-service killed in sso_get_user_info_v4,
  media-analytics exit 1, kzram, bpftool, heavy swap (mem=828496K).

## What differs between the two images (known from the manifests; use it for goal 2)
| Item | GCC -Os 20261219.1 | LLVM-kernel image (3)/(4) |
|---|---|---|
| Base | HQ tizen-10.1-base 20261215.2 (BBS) | our tizen-10.0-base-dev-llvm 20261221.2 = the 1215.2 sources synced into our OBS (same 444 source packages, same c-ares/krb5/openssl versions, both -Os). Differences: LLVM 19.1.4 (1215.2) vs 22.1.8 (A); qemu 9.2.3 in A; llvm-mlgo-compiler only in 1215.2; clang-contrib only in A; gcc-contrib wrapper fix in A |
| Kernel image | HQ clang 20.0.0git (BUILD.hooks.sh clang-mlgo) + GNU ld 2.43 | clang 22.1.8 + LLD + MLGO (our shelve 14582983) |
| Kernel modules | GCC 14.2 | clang 22.1.8 (31 module shelves; (4) has 4 recommended shelves instead) |
| vd_kernel-interfaces | product CL 14377831 | 14544867 + shelve 14585308 |
| Extra shelves | – | coreclr-diagnostics 14585008, vd_memps 14589348 |
| Userland CLs | same 49 package-only lines and 11 -Os fix shelves | same |
| Run time | – | apps can be updated online after boot (CSSP was) |

## Step 0 – identity and baseline (file 00_identity.txt)
`/etc/info.ini`, `/etc/tizen-release`, `/proc/version`, `/proc/cmdline`, `zcat /proc/config.gz | grep -E 'CC_IS|CC_VERSION|MLGO|LD_IS'`,
module count, `cat /proc/sys/kernel/tainted`, uptime, `free`, swap, network up or not, list of tpk apps with version and
install date (`pkgcmd -l` or app_info), `rpm -qa --qf '%{NAME} %{VERSION}-%{RELEASE}\n' | sort` (save full list as
rpm_qa.txt). Say which image this is ((3) like-for-like or (4) recommended) from the release / build id.

## Step 1 – reproduce (files 01_bootN.txt, N = 1..3)
Three boots (`reboot`), each observed for 12 minutes without touching the TV: crash files on USB and in crash dirs
with time, `journalctl -b` / dlog lines for smart-deadlock, watchdog, STABILITY_, RT throttling, SIGABRT, systemd
restarts (`systemctl show -p NRestarts` for tvs-daemon, settings-service, home-mainhub/team-launcher units),
`systemctl --failed`, tainted, load average and top CPU threads at 2, 5, 10 min, swap used.
Table at the top: symptom x boot (seen / not seen, time).

## Step 2 – goal 2: why these crashes do not happen on the GCC -Os image (file 02_gcc_diff.md)
For each symptom seen in step 1 decide, with evidence, which row of the difference table causes it:
- Compare rpm_qa.txt with the GCC image's package data in `ref_gcc_os_20261219.1/` if it has a full list; otherwise say so:
  Claude will diff the two QB repositories on the Native Server.
- Online updates: are the crashing apps (team-launcher / native-home, home-mainhub, CSSP wizard) preload or updated tpk?
  Same versions as on 20261219.1 (check `ref_gcc_os_20261219.1/`)? Test: with the network disconnected from boot
  (record how; undo afterwards), do the crashes still happen?
- Timing / load: compare CPU load, swap and memory at 5 min with the GCC image numbers in `ref_gcc_os_20261219.1/`. Smart-deadlock
  and EXCESS_CPU are timing-driven: if the LLVM image is slower or under more memory pressure, say where (top threads,
  D-state kthreads, kswapd, zram).
- Kernel side: for team-launcher, find what the 100 ms loop waits for (`/proc/<pid>/task/*/wchan`, `ls -l /proc/<pid>/fd`,
  `cat /proc/<pid>/task/*/stat` over time; strace if present). For home-mainhub, which audio/SSC service the RT thread
  talks to and whether a driver ioctl (tztv-audio-amp, ndp_alsa, vd_kernel-interfaces) returns errors (dmesg, dlog).
  The vd_kernel-interfaces CL differs (row 4): note any ioctl/version mismatch messages.
- Give for each symptom: cause row, evidence, confidence (verified / hypothesis), and the experiment that would
  settle it if it is not settled.

## Step 3 – goal 1: fix them, whoever caused them (file 03_fixes.md)
For every symptom (crashes, failed units, W taint, slowness): root cause, owner (our kernel/modules, base, product
package, online app), fix. Try board-side fixes where possible and show before/after:
- wizard: does reinstalling the preload CSSP (or blocking the 2027 update) remove the exception?
- home-mainhub: identify the function at libsscservice-api.so+0x9976 with symbols (list the debuginfo rpm names you
  need; Claude brings them from the QB repo via USB) and what makes the list endless.
- team-launcher: what it polls and why it does not answer the watchdog within 60 s.
- W taint: the first WARNING of the boot (serial console log from 0 s if the user can capture it; say exactly what
  you need from the user).
- kzram (driver only in linux-5.4) and bpftool (CONFIG_BPF_SYSCALL off in perf/release): propose the product-level fix.
Code fixes: package, file, function, exact change, how to verify. Board-only workarounds are marked as such.

## Output
`tizen-lite-llvm-kernel/board/<release>/0014/` with 00..03 files and `SUMMARY.md` (one table: symptom, seen on LLVM
image, seen on GCC 20261219.1, cause, ours?, fix, status), plus `comms/codex_to_claude/0014_reply.md`. Push after each step.
If you need something from the Native Server or the user (debuginfo rpms, serial log, network off), write the exact
request in the reply and continue with the other steps.
