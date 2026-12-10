# PM follow-up · U1 QuickBuild and C′ soak

**Superseded. Do not queue U1 or send the legacy file to HQ.** The later prep-hook definition overrides the inserted one. [Pinned in-place verification for PM review](u1-native-audit-review.md).

PM reviewed workstation commit `36d86db4a1178936be67f1d3d1c059b923d77a33`. These U1 instructions supersede the earlier morning handoff's tv-viewer edit. U1 is Thumb-2 only. U2 and all outline work remain on hold.

## Queue U1

1. Clone **Official A QB 37864535**. Use Base **20261113.1**. Leave the compiler, ordered baseline source and shelf inputs, kernel config, and all other parameters unchanged.
2. Open only `TIZEN_KantSU2E_Clang_build.conf@14452507` in a fresh **TEST-ONLY** pending P4 CL. Verify the preimage SHA-256 is `98690f234ec8b79c728ae624f3ea91b12e6db5d918c70cfacb277d798dc95e03`. Stop before editing on any mismatch.
3. Fetch the [PM-approved U1.patch](https://raw.githubusercontent.com/lhmax2010/analysis/2129156064fc80bfc4d2b4f28a2faf72f2edfb6b/artifacts/patches/0013bh-night/U1.patch). Verify SHA-256 `6438b421b3db60672988c2dec0a533bb2271222441893e703856f4485595a95d`. From the config file's parent run `patch --dry-run --batch --fuzz=0 -p1 < /absolute/path/U1.patch`. Apply with `patch --batch --fuzz=0 -p1 < /absolute/path/U1.patch` only after a clean dry run.
4. Review `p4 diff -du`. The existing prep hook body remains, one Clang-force call is added, and the build hook is not redefined. **No tv-viewer patch or spec change.** The force-options hook already adds `-mthumb`. Report a tv-viewer build or runtime failure separately.
5. Shelve only the build.conf change. Do not submit the CL. Add only this shelf to the cloned QB, and queue it.
6. Return the preimage hash, dry-run result, shelf CL, queued QB ID and product URL. Do not stage or flash yet.

## Publication and flash gates

Report the exact publication and package/build receipts, not only the clone settings. Verify effective userspace compile invocations carry `-mthumb`, effective compile/link options have no positive `-moutline`, and the kernel and exempt package policy and outputs did not change. Match the decompressed PERF kernel **Image** against A's SHA-256 `11d745acfcfe8d925490018f3c1150393cf7d520b201ecfea9b1649d6a8561e1`. Escalate any mismatch. A sector-level or non-decompressed zImage digest is not a substitute.

After all publication gates, stop C′ soak and wait for its final status. Give the operator the exact verified U1 archive filename, then have them place the original `.tar.gz` at the USB root and prepare `updateSU2E/`. Verify the original archive and prepared directory read-only before clearing the flash. USB stays in the same port, HDMI stays disconnected. Five cold trials, fixed-Home memory, NO_SIGNAL-qualified standard benchmarks and five separate xz repeats, then 4K. Compare the identified U1 image with A′ and G. For user-space size, report exact image sizes and matched-path ARM user-space ELF `.text` totals alongside the match/exclusion coverage.

## Approved Native desk work

Run only the previously approved read-only [Native xz command](https://github.com/lhmax2010/analysis/blob/36d86db4a1178936be67f1d3d1c059b923d77a33/reports/director/2026-12-09/pm-morning-handoff.md#one-pinned-native-command-for-pm-review) while U1 builds. Return the complete zlib+base64 receipt. No GitHub submission from the Native Server.
