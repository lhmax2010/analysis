# 0014b — Tuner module does not load on either image (q93 + lsmod): verify on board .26

## What Claude found (q93, static simulation of resolve_symbol()/inherit_taint() on every perf .ko)
| Image | tztv_tuner_atsc (MODULE_LICENSE GPL) needs symbols from tztv_tuner_drv_atsc (Proprietary) and GPL-only kernel symbols |
|---|---|
| LLVM (3) 20261222.3 | first resolved import is a GPL-only kernel symbol -> `using_gplonly_symbols`; then **57** imports from tztv_tuner_drv_atsc hit main.c:1247 (WARN, not resolved) -> load fails |
| GCC product 1117.2 | first import is tztv_tuner_drv_atsc's `tztv_tuner_mutex_destory` -> main.c:1254 (1 WARN, inherits P) -> then **26** GPL-only kernel symbols (devm_kmalloc, ...) are not found -> "Unknown symbol" -> load fails |
Same for tztv_tuner_eu / tztv_tuner_isdb (48 / 27). Only the order of the undefined symbols in the .ko symbol table
differs (clang vs GCC), so the path and the WARN count differ; the outcome is the same. (GCC 1219.1 QB repo expired.)
Board evidence already in the repo agrees: `tztv_tuner_drv_atsc ... 0` (used by 0) and **no tztv_tuner_atsc** in lsmod on
GCC 1219.1 (`ref_gcc_os_20261219.1/r88/04_kernel_modules.txt`) and on LLVM (`0014a/B_warning_evidence.txt`).
Hypothesis to verify: no tuner device -> `tv_player_rm_get_number_of_tuner = 0` -> `Invalid Tuner number[0]` ->
assert `tvp_common_stream.cpp:303` when ATV starts -> PipelineTV SIGABRT, on BOTH images (GCC at ~2796 s, LLVM at ~38 s).

## Tasks (rules as 0014; results to board/20261222.3/0014b/ and comms/codex_to_claude/0014b_reply.md)
1. Read-only: `ls /sys/module | grep -i tuner`, `cat /proc/modules | grep -i tuner`, the .ko paths of tztv_tuner_atsc /
   eu / isdb on the board, `modinfo` of each (license, depends), and which unit/script loads them at boot (fastinit list).
2. TEST (expected to fail, write command + undo first): `insmod <path>/tztv_tuner_atsc.ko` once. Capture the immediate
   dmesg lines (all `[GPL_WARNING]`, `Unknown symbol`, the insmod error). Undo: if it unexpectedly loaded, `rmmod
   tztv_tuner_atsc` and reboot. Count the 1247 WARNs and list the first 10 symbol names; compare with q93 (57).
3. Tuner device presence: device nodes / sysfs entries the tuner stack uses (from the dlog `TUNER_CONTROL_*`,
   `libtuner-control-impl-sec.so` lines), and the value libtv-player reads for the tuner count, if visible.
4. GCC timing (goal 2): in `ref_gcc_os_20261219.1/` find what started ATV at ~2796 s on GCC (QuickLaunch after OOBE/wizard
   finished? user input? source change) and the source state at its boot. Explain why GCC did not start ATV at boot.
5. Do not change licenses, files or units. Fix direction goes to HQ (license/export design of the tuner modules).
