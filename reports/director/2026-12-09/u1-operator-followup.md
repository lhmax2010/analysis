# U1 QuickBuild · current operator steps

**Hold HQ and QuickBuild.** The PM must first resolve the [shipped ISA baseline](u1-isa-followup-review.md), then review a passing set of required gates. The designated clone source is rebuilt Official **38075781**, not 37992109 or 37864535. The legacy patch is audit input, not an operator patch to apply to the shared file.

## After PM review

1. From the passing audit receipt, retain the final `TIZEN_KantSU2E_Clang_U1_build.conf`, its SHA-256, the patch diff and the completed gate report. When preparing the future HQ request, correct the old audit template’s clone source to **Official QB 38075781**, CL 14427407, release 20261211.1. The old audit hard-codes 37992109. No audit re-pin is needed solely to correct that text.
2. HQ submits **only the new test-only config file** under `//SHARED/[TizenBuild_Prj]/[INT]/buildconf/tizen/TEST/migration/10.0/TV/`. Record its submitted revision and verify its SHA-256 matches the passing audit. Do not edit the shared `TIZEN_KantSU2E_Clang_build.conf` or the tv-viewer spec. Do not submit from the Native Server.
3. Clone **Official QB 38075781** (CL 14427407, 20261211.1), Base 20261113.1, only if the PM retains this U1 test after the ISA decision. In the clone, select the new submitted U1 config revision. Keep the compiler, ordered baseline sources and shelves, kernel configuration, Base and all other settings unchanged. Do not add a legacy-config shelf or a tv-viewer change.
4. Queue the test-only clone and return its QB ID, Product URL, submitted U1 config revision and SHA-256, and the clone settings. Keep U2 and outlining on hold. Any revised U1 target must come from the PM decision.

## Later publication and board gates

Verify actual compiler and link invocations and apply the PM’s ISA criteria. No positive `-moutline`. Kernel and exempt package policies and outputs must be unaffected. Use QB 38075781’s verified PERF Image and packages as the reference, not hashes from the expired A or A′ publications. Report any difference.

**No SDB, staging, flashing, or other board work until the operator releases the board.** Once released, keep the accepted archive/layout preflight, explicit flash clearance, and separate fixed-Home protocol. No board work is needed for this audit.

[Approved read-only Native xz launcher](xz-a-prime-publication-binding.md). Return the binding line and complete packet.
