# 0013af — S12 failed because of harness bugs, not the kernels. Fix it and rerun offline.

**Evidence (archive under `artifacts/evidence/`):**

| File | SHA-256 |
|---|---|
| `native-run-r0013ab-retain-and-s12-Lw5lFM-20261130.txt` | `1fe7a8c35c361c1969d059851a55120110f09c2e2a4549a8592626b7bb4da819` |
| `native-run-r0013ab-s12-diag-bg2E2h-20261201.txt` | `bc1661924f343003d248b638e02500b20d36254ebba55c5071d2a9a912caaf66` |
| `native-cmd-r0013ab-s12-diag.sh` | `4fb8a981449eb670d23b0f69112f806672148f377a33f44e9fd6a037f6dc8c7d` |

The last file is the PM's read-only diagnostic. It reuses the pinned `9af796c` S12 code with `need()` made non-fatal, and reads the retained RPMs only.

## What happened

- **Retention passed.** 37836579, 37836654, 37836693 and 37836727 each have 130 RPMs (manifests `fd091964…`, `b2640539…`, `141e7288…`, `7bf8ea00…`). The QB product URLs have since expired, so all further work is **offline from `qb-evidence`**.
- **S12 at `9af796c` failed on all four, the references included,** with `kernel banner differs from module release`. Every other result was `UNAVAILABLE`.

The diagnostic shows **three harness defects**. All four QBs behave identically, so none of this is a property of `-moutline`.

| # | Defect | Evidence | Fix |
|---|---|---|---|
| 1 | **vermagic parsing.** `release = vermagic.split()[0]` returns `'14293732,'`. Samsung VD vermagic starts with the kernel source CL followed by a comma (14293732 is the kernel source CL). | Banner release `6.12.60` vs module release `'14293732,'` in all 4 QBs | Take the release as the vermagic token that matches `^\d+\.\d+\.\d+\S*$`. Also parse the leading CL token, and **require the same CL (14293732) in the reference and the candidate.** That makes a useful new check. |
| 2 | **No symbol source for QB kernels.** `helpers=None` and `text=None`: the 130 retained RPMs contain no `System.map` or `vmlinux` (there is no `SYSMAP` line), and the local ELFs' build IDs cannot match. | `S12_SNAPSHOT … helpers None` ×4 | See "Symbol source" below. |
| 3 | **The K1 build-ID match cannot succeed for a QB.** QB banners carry the QB build host and timestamp (for example `abuild@A1114DJG … Fri Nov 27 13:15:56 UTC 2026`), so the build ID always differs from jEMVH7's `99518c24…`. | Build IDs `49e9cb71…` / `ad6a000a…` / `0bdc70c3…` / `89259b98…` | Make the build ID INFO only. `S12_K1_MATCH` judges `.text` and helpers only. |

Also note: each payload has two `Linux version` strings (the full banner and a `# SMP PREEMPT` variant). Parse the release from the `Linux version <release> ` prefix, which both share.

## Symbol source for QB kernels (needed for the gate)

The S12 gate is "the reference has 0 helpers; the candidate has helpers", plus `.text`. We need it from the QB artifacts themselves. In order of preference:

1. **kallsyms from the decompressed Image** (`raw_kernel` already returns the payload). Decode the kallsyms tables (6.12 format: `kallsyms_num_syms`, `names`, `token_table`, `token_index`, `offsets` / `relative_base`) with a pure-Python decoder that has a self-test. Use it to count `OUTLINED_FUNCTION_*` and to take `_stext` / `_etext`.
   - Validate the decoder on K0/K1/jEMVH7 first: their vmlinux symbols are known, so the decoder must reproduce 0 / 20,324 / 20,324 helpers and `.text` 8,564,600 / 8,214,312.
   - Check that `CONFIG_KALLSYMS` is in the QB config (from `/proc/config` in the payload, `IKCONFIG`, or the retained kernel-devel `.config`).
2. **Module evidence,** independent of kallsyms. Count `OUTLINED_FUNCTION_*` symbols in the 115 perf `.ko` files: reference vs candidate, totals and per-module `.text` deltas. Modules keep their symbol tables, so this proves `-moutline` reached the QB module build even if kallsyms is unavailable. Print `S12_MODULE_HELPERS <lane> ref=<n> cand=<n>`.
3. **Image and zImage size,** reference vs candidate. This is always available. Report it as INFO.

**Gate:**
- **Official:** candidate helpers within K1 ±0.10% from kallsyms; module helpers ref = 0 and cand > 0.
- **Custom:** kallsyms helpers ≥ 10,000 and `.text` smaller than the reference; module helpers ref = 0 and cand > 0.
- **If kallsyms decoding is impossible,** say so explicitly, and gate on module helpers plus the zImage/Image direction. **Do not** silently pass with `None`.

## Rerun

Use the four retained QBs (offline). The same retained-capture path must also work for the **remade** QBs the operator is building now. Those will be retained as soon as they finish, and S12 will run on them before flashing, because they are the images that will actually be flashed. The pairs are given as arguments, as before.

`S12_REPRO` against 37777148/37777264 should also work offline, from their retained copies.

## Deliverable

A new pin and one hash-pinned S12 command for PM review. It is offline-capable and reads retained captures only, with no network RPM fetch when the cache is complete. The pairs are `Official:37836579=37836693 Custom:37836654=37836727`; the remade QB numbers will be supplied later.

Update `STATUS.md`: S12 harness fix in progress; the 4 QBs are retained; the product URLs have expired; remade QBs are pending.

No GitHub submission from the Native Server.
