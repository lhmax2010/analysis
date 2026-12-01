# 0013ag — S12 at `4927bc6` fails because VD vermagic has no release number. Compare vermagic as an exact string.

**Evidence (archive):** `native-run-r0013af-s12-1EQPZC-20261201.txt`, sha256 `f9131ddcfe8d53df787acc6064b29c9637dbfd4fbdca305a62e10ab2285f4b88`. It is the run on the **remade** QBs: Official `37864535=37864724` and Custom `37864601=37864774`. All four were retained with `fetched 0` (manifests `e0554e01…`, `95e03ba5…`, `e0428d70…`, `2583909d…`).

## Result

- **Decoder controls passed:** K0 0 / 8,564,600; K1 20,324 / 8,214,312; jEMVH7 20,324 / 8,214,312 (`NM_REENCODED_NO_EMBEDDED_TABLE`).
- **All four snapshots, and both historical captures, stopped at:**
  `ambiguous/missing release in '14293732, debug SMP preempt mod_unload ARMv7 p2v8 '`

**PM correction.** The 0013af instruction, "take the release as the dotted-version token in vermagic", was wrong. The PM wrote it without seeing a real vermagic. Samsung VD replaces the release in vermagic entirely: the whole string is `<source CL>, <build mode> SMP preempt mod_unload ARMv7 p2v8`. There is no `6.12.60` in it.

## Fix

The module loader's real compatibility test is an exact vermagic string match against the kernel's own `vermagic` string. S12 should test the same thing:

1. Every tztv-kernel-perf module in one snapshot must carry **one identical vermagic string**. Report it.
2. That exact string, NUL-terminated, must be present in the **same snapshot's decompressed kernel payload**, because the kernel embeds `vermagic` for `check_version`/`same_magic`. Report the offset or match count. If it is missing, FAIL.
3. Parse the leading CL token (`14293732`). It must equal 14293732, and it must be the same in the reference, the candidate and the historical capture.
4. The banner release (`6.12.60`) becomes **INFO**. Print it, and require only that the reference and candidate agree. Never compare it with vermagic.
5. Reference vs candidate vermagic must be **identical**. A difference, such as `debug` vs `release`, fails the pair.

**Also explain, as INFO:** the perf modules' vermagic says `debug`. Confirm from the spec/BUILD.sh, or from the retained tztv-kernel-perf and release RPMs, which build mode label each kernel flavour (perf / release / debug) embeds. Also confirm that S12 is reading the perf modules (perf payload ↔ perf modules), not modules from another flavour. Is `debug` the expected label for the perf flavour?

Everything else at `4927bc6` stays the same: decoder controls, PASS / PASS_FALLBACK, module helper evidence, size direction, REPRO, offline-only.

## Deliverable

A new pin and the re-pinned command for PM review, with the same pairs:

`Official:37864535=37864724 Custom:37864601=37864774`

**Time-critical:** the board test needs these remade images, and their Product URLs expire in about 2–4 days. Please turn this around quickly.
