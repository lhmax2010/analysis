# 0020 — R3b analysis from the captured data (no board access) (2026-12-25 00:05 PST)

R3b accepted (360bbe6, 0674ee7). Before any new board round, analyse the raw evidence already in the repo. Read-only; no sdb, no reboot.
Verified facts only, everything else "unverified". Reply: `comms/codex_to_claude/0020_reply.md`.

## Why
The R3 vs R3b tables mix the kernel with userland differences: the A snapshots differ in 23 (.25) / 19 (.26) system-app names or
versions, so Idle Mem Used (-8.5 MB / -20.6 MB) and systemd finish (+0.8 s / +14.1 s) cannot be attributed to the kernel yet.
The kernel micro benchmarks point the other way on both boards (getpid +4-7%, pipe_switch +8-29%, fork_exit_wait +0-10%,
faults_per_s -6-10%), and the kernel image is 333 kB smaller (kernel code 8505K -> 8152K).

## Tasks (per board, R3 cohort vs R3b cohort, valid boots only)
1. App inventory: list every system/user app and RPM that differs between the two cohorts (name, version R3, version R3b).
2. Memory attribution at B (600-900 s):
   a. /proc/meminfo kernel-side fields: Slab, SReclaimable, SUnreclaim, KernelStack, PageTables, VmallocUsed, Percpu, CmaTotal/CmaFree,
      Shmem, Buffers, Cached: median per cohort and delta.
   b. Loaded modules: lsmod size per module, both cohorts (R3 raw lsmod/B-modules if captured; say if not); total and per-module delta.
   c. Userland: per-process PSS (smaps_rollup) for processes present in both cohorts, split into (i) same package version in both,
      (ii) different version. Sum of each group, delta. Top 15 deltas by process.
   d. Reconcile: Idle Mem Used delta vs (kernel-side delta + module delta + PSS deltas); state what remains unexplained.
3. (3) vs (4) without the cross-board pair: module sizes are board-independent. Per common module, lsmod size in (3) (.26) vs (4) (.25),
   total delta, and the .ARM.exidx bytes from the step-0 section tables (.26: 249,632 B in 78 modules). Modules present on only one
   board: list separately.
4. Boot (+14.1 s on .26): from the D captures, per-unit systemd timestamps; top 20 units by delta R3 -> R3b per board; mark units whose
   package version differs (task 1).
5. Micro benchmarks: per-run values for getpid_ns, pipe_switch_us, fork_exit_wait_us, faults_per_s per boot (5 runs x 3 boots x 2
   cohorts x 2 boards); median and min/max; state whether the cohort ranges overlap.
Push after the reply; give the commit id.
