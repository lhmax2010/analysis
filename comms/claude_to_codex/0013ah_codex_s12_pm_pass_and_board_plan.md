# 0013ah — S12 recorded as PASS_FALLBACK on both lanes (PM decision). Prepare the 4-image board test.

**Evidence (archive under `artifacts/evidence/`):**

| File | SHA-256 |
|---|---|
| `native-run-r0013ag-s12-tLfDLX-20261201.txt` | `67e3d6a51ceb0019936bd8bf468e6ca1b93e4e4428fb9a926bc11436d890df73` |
| `native-run-r0013ag-reloc-types-20261201.txt` | `d041fab0b060485e9440ae741c99b52348392005b8667fef0f3b49a1a027504c` |
| `native-cmd-r0013ag-reloc-types.sh` | `946a41a1911555ded1cb0048d4c50c372413f95c3bbf104ee755629fd6a96cbc` |

The last file is the PM's read-only check.

## S12 result (pin `da800b9`, run `tLfDLX`, remade QBs)

| | Official 37864535 → 37864724 | Custom 37864601 → 37864774 |
|---|---|---|
| PERF vermagic (115/115) and kernel literal | `14293732, perf …` exact match, CL 14293732 | same |
| Module helpers | 0 → 5,651 | 0 → 5,187 |
| Raw Image | 11,348,644 → 10,996,388 (−352,256; **equal to local K1 and dMztOS**) | 11,084,916 → 10,790,004 (−294,912) |
| zImage | 5,326,504 → 5,449,408 (+122,904; K1 5,449,312, +96 B) | 5,222,024 → 5,329,336 (+107,312) |
| REPRO vs 37777148 / 37777264 | Image +0, zImage +8, module helpers +0 | all +0 |
| KALLSYMS | disabled by PERF config, so the kernel helper count and `.text` are unavailable | same |
| Harness verdict | FAIL on `relocations` only | FAIL on `relocations` only |

**The `debug` question is closed.** `debug` vermagic comes from external packages: EngineeringMode-driver (101 modules) and the unqualified `tztv-kernel` image. It does not come from the PERF modules.

## Relocation check (PM, read-only)

Across the 115 PERF modules, the **set** of relocation types is identical in reference and candidate:

`ABS32, CALL, JUMP24, MOVT_ABS, MOVW_ABS_NC, PREL31, REL32`

All of them are handled by the 6.12 ARM `apply_relocate`. Only the counts change, and every change is explained by outlining:

| Type | Official ref → cand | Custom ref → cand | Why |
|---|---|---|---|
| CALL | 42,790 → 57,707 | 44,544 → 59,354 | `BL` to helpers |
| JUMP24 | 131 → 2,505 | 190 → 2,226 | tail branches to helpers |
| PREL31 | 8,590 → 14,241 (**+5,651**) | 9,345 → 14,532 (**+5,187**) | one `.ARM.exidx` entry per helper; the delta equals the module helper count exactly |
| MOVW/MOVT | down | down | literal sequences moved into helpers |
| ABS32, REL32 | unchanged | unchanged | — |

**PM decision:** the relocation difference is expected and safe. Record **S12 = PASS_FALLBACK, PM-accepted, for both lanes** (`S12_PM_ACCEPT relocation-counts-only types-unchanged-and-supported`). `BOARD_FLASH` for the 4 remade images is approved: 37864535, 37864724, 37864601, 37864774.

**Harness follow-up** (not blocking; fix in the next S12 revision):
- The relocation criterion fails only if a relocation **type** appears that is not handled by ARM `apply_relocate`, or if the type set changes.
- Counts are INFO.
- Add the consistency check: `PREL31` delta == module helper delta.

## Next: 4-image board test plan (deliver for PM review)

The operator flashes one board. All runs use the same board, with the same warm-reboot protocol as the 20 Nov GCC vs LLVM run.

| Image | Role |
|---|---|
| 37864535 | Official MLGO (A) |
| 37864724 | Official MLGO + `-moutline` (B) |
| 37864601 | Custom MLGO (C) |
| 37864774 | Custom MLGO + `-moutline` (D) |

Required measurements, per image, with n ≥ 5 per metric and the median plus spread reported:

1. **Boot:** cold boot to Home, `dmesg` kernel-init timestamps, and `/proc/meminfo` (MemTotal, MemAvailable at Home idle). Record the reserved / kernel code size from the boot log.
2. **Kernel memory:** `MemTotal` difference (kernel text is resident), Slab, and the loaded-module sizes from `/proc/modules`.
3. **Performance:** the existing gzip/xz microbenchmarks, plus kernel-heavy ones (network or file I/O, context switch: `hackbench` or `perf bench sched` if available), and app launch ×5.
4. **HQ runtime side effects:**
   - a stack-trace / oops-symbolization check with a helper in the trace (sysrq or a test module), covering S13;
   - module load/unload of 5 modules with the largest helper counts;
   - suspend/resume ×3;
   - 4K playback for 10 minutes;
   - a 24 h idle + playback stability run, with no new oops/WARN compared to A/C.
5. **Pass criteria:**
   - B vs A and D vs C: no functional regression;
   - performance within ±3% median, unless explained;
   - MemAvailable not worse beyond noise.

Deliver one script or checklist the operator can run on the board, plus a parser for its output. Keep it read-only on the board, except for the test module, if one is proposed.

No GitHub submission from the Native Server.
