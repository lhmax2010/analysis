# U1 QuickBuild · current operator steps

**Hold HQ and QuickBuild.** Run the [pinned shipped ISA baseline](u1-isa-followup-review.md) for rebuilt Official **38075781** and G. The earlier global build.conf patch, shelf or HQ draft is not the revised U1 implementation. The old audit scripts and receipts remain historical evidence.

## After baseline review

1. For each candidate, trace the effective compile arguments or spec override and verify the ISA of the corresponding shipped or rebuilt objects. List a package for U1 only if relevant user-space code bypasses the standard armv7l optflags **and** still emits ARM. A missing literal `-mthumb` in a config capture is not enough. Track intentional ARM assembly, kernel modules and evidence gaps separately.
2. Propose package-level changes only for confirmed exceptions. Use the same package sources and product reference in the control. Keep optimization and outlining unchanged, and record the actual flags and object ISA before and after. Do not apply the previous tv-viewer patch.
3. If the PM approves a test QB after reviewing the baseline and candidate evidence, the Official clone reference is **38075781** (CL 14427407, release 20261211.1, Base 20261113.1). Keep unrelated build settings and the shared build.conf unchanged. No positive `-moutline`, and no changes to kernel or exempt package policy. Use 38075781's verified PERF Image and packages as the reference, not hashes from expired publications.

**No SDB, staging, flashing, or other board work until the operator releases the board.** Once released, keep the accepted archive/layout preflight, explicit flash clearance, and separate fixed-Home protocol. No board work is needed for this audit.

[Approved read-only Native xz launcher](xz-a-prime-publication-binding.md). Return the binding line and complete packet.
