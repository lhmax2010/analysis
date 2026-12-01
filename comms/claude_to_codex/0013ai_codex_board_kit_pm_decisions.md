# 0013ai — Board kit `c023f95` approved with scope decisions; one cheap check that may close the kernel-symbol gap

The kit was reviewed. `board-kit.py` has sha `b10c7822…`, matching the pin. Everything it runs on the board is read-only:
- identity, `/proc` and `/sys` reads;
- `gzip`/`xz` to stdout;
- `dd` to `/dev/null`;
- `perf bench` / `hackbench`.

No settings writes, module force-removal or reboots are issued by the kit. **Approved to stage.**

## PM decisions on scope (one TV, deadline-bound)

The 24 h × 5 × 4 plan (20 board-days) is not feasible and is not needed. HQ's question is whether `-moutline` changes behaviour; A and C are normal LLVM images. Revised minimums:

| Measurement | A (Official ref) | B (Official + outline) | C (Custom ref) | D (Custom + outline) |
|---|---|---|---|---|
| Cold boot + kernel init + Memory: line | 5 | 5 | 5 | 5 |
| Warm boot + idle MemAvailable / MemTotal / Slab / modules (360/420/480 s) | 5 | 5 | 5 | 5 |
| Bench block (gzip, xz, file_io, sched = **perf** if present on all four, else hackbench) | 5 | 5 | 5 | 5 |
| App launch (TV Viewer, cold process) | 5 | 5 | 5 | 5 |
| S13 symbolization (see below) | 1 | 3 | 1 | 3 |
| Module lifecycle: top 5 candidate-ranked modules | 1 cycle each | 3 cycles each | 1 cycle each | 3 cycles each |
| Suspend / resume | 1 | 3 | 1 | 3 |
| 4K playback, 10 min | 1 | 2 | 1 | 2 |
| Stability soak, 12 h idle + 12 h playback | — | **1** | — | **1** |

**Order:** run the A→B pair first (Official), then C→D. The soaks for B and D run overnight. A soak is n = 1; label it so in the report, and never call it a statistical result. If B or D shows a new failure signature, the corresponding A or C reference gets a soak too.

Everything else in the kit stays as written: the evidence rules, identity gating, the parser, ±3% review, and the IQR-based MemAvailable allowance.

## S13 without kernel symbols, and a check that may remove the gap

PERF has KALLSYMS off and the QBs ship no vmlinux. Two parts:

1. **Module frames first.** 5,651 / 5,187 helpers live in modules, and every `.ko` has a full symbol table. For B and D, capture a live stack (`/proc/<pid>/stack`, or the engineering reader) from a task working inside one of the top-ranked modules. Symbolize it with the module ELF plus its section load addresses from `/sys/module/<m>/sections/`. That is accepted S13 evidence when an `OUTLINED_FUNCTION_*` frame appears.

2. **Kernel `.text` identity check (offline; do this now on the native server).**
   - QB B's decompressed Image is 10,996,388 B, exactly the size of local K1 / dMztOS (same source, spec `0994c745`, base and compiler).
   - Compare QB B's raw Image with the K1 (dMztOS) Image byte-for-byte over the `[_stext, _etext)` range from the K1 System.map, and report the differing byte count and ranges for the whole Image too. The banner's host/time strings are expected to differ, in `.rodata`.
   - **If `.text` is byte-identical,** K1's `vmlinux` and System.map are valid for symbolizing QB B's kernel. S12 can then also report B's kernel helpers (20,324) and `.text` (8,214,312) as **proven**, upgrading Official from PASS_FALLBACK to PASS.
   - Do the same for QB A vs the K0 Image, and report it.
   - Custom has no local twin, so it stays on the fallback.

## Deliverable

1. The `.text`-identity command (offline, hash-pinned) for PM review.
2. The kit's `rank` output for B and D (the 10 rows).
3. Update `STATUS.md` with the revised board scope.

No GitHub submission from the Native Server.
