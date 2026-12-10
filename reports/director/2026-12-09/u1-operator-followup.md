# U1 QuickBuild · current operator steps

**Hold HQ and QuickBuild until the [rebuilt-A′ Native audit](u1-native-audit-rebuilt-product-review.md) passes every required row and the PM reviews it.** The expired A 37864535 publication is no longer the U1 clone source. The legacy patch is audit input, not an operator patch to apply to the shared file.

## After PM review

1. From the passing audit receipt, retain the final `TIZEN_KantSU2E_Clang_U1_build.conf`, its SHA-256, the patch diff and the completed gate report. Retain the generated `hq-request-draft.md`, which names **Official A′ QB 37992109** as the clone source.
2. HQ submits **only the new test-only config file** under `//SHARED/[TizenBuild_Prj]/[INT]/buildconf/tizen/TEST/migration/10.0/TV/`. Record its submitted revision and verify its SHA-256 matches the passing audit. Do not edit the shared `TIZEN_KantSU2E_Clang_build.conf` or the tv-viewer spec. Do not submit from the Native Server.
3. Clone **Official A′ QB 37992109**, using the unchanged rebuild Product recorded by the passing audit, Base 20261113.1. In the clone, select the new submitted U1 config revision. Keep the compiler, ordered baseline sources and shelves, kernel configuration, Base and all other settings unchanged. Do not add a legacy-config shelf or a tv-viewer change.
4. Queue the test-only clone and return its QB ID, Product URL, submitted U1 config revision and SHA-256, and the clone settings. U1 remains Thumb-2 only, with U2 and outlining on hold.

## Later publication and board gates

Verify actual compiler and link invocations as well as clone settings. The existing criteria still apply: compatible user space is Thumb-2, no positive `-moutline`, and the kernel and exempt package policies and outputs are unaffected. Use the cloned A′ publication as the reference and report any difference. A′’s retained decompressed PERF Image SHA-256 is `5f717c89beb888ba6452998163a28d85581f132085fb63e27d6dfa7567f33f79`. The old A-only kernel hash is not a substitute.

**No SDB, staging, flashing, or other board work until the operator releases the board.** Once released, keep the accepted archive/layout preflight, explicit flash clearance, and separate fixed-Home protocol. No board work is needed for this audit.

[Approved read-only Native xz launcher](xz-a-prime-publication-binding.md). Return the binding line and complete packet.
