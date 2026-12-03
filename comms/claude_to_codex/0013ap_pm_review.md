**PM review of 0013ao (3a98ae2 / 1b5dd4c / 78796ec), plus the K4 failure.**



**0. Archive the attachments byte-for-byte:**

- `native-run-r0013an-obs-llvm-review-k4-fail-20261203.txt`: `dff660eb2f907691735cd14b1bedf999165561f6a75ed62f847ba0c5c61a5bbe`
- `native-run-r0013an-mlgo-diff-k4-traps-20261203.txt`: `32091389563936266cfaf37f1f56dfda935153c84a9261bd9f506d1cf00ef3be`

**1. Pins approved and running.** Fixture at 1b5dd4c (run.sh 66819f09…), then pkg at 78796ec (run.sh 5cd21856…, index 08838b73…), in terminal 1. read.sh at 1b5dd4c (e06e73dd…) in terminal 2. The operator returns the outputs.



**2. HQ 06/07 rev5 accepted for content:** 22/27 packages, 57 paths, −486,702 B (−3.53%). The libir.so and libir.so.1 files are distinct, so both count. But they have identical .text (13,208 → 32,380 B), which means the image ships two full copies instead of a symlink. Add this to the HQ notes as a packaging size opportunity, with each file's size and what differs between them. Explain the +145% growth separately, as requested before.



**3. K4 failed on a defect in the Thumb-2 patch** (pm0013ae-thumb.Ac1V3d, pin 25b2648). K5 never ran.

- **Defect.** `arch/arm/kernel/traps.c:2017:18: error: conflicting types for 'do_stackoverflow'`. Under `#ifdef CONFIG_THUMB2_KERNEL` the patch defines `asmlinkage void *do_stackoverflow(...)`. But `arch/arm/include/asm/traps.h:59` (under CONFIG_KERNEL_STACK_SMALL) still declares it `void`, and the 4-file patch (4c9dc96a…) doesn't touch that header. K4's .config has CONFIG_THUMB2_KERNEL=y and CONFIG_UNWINDER_ARM=y. The A32 control passed only because that branch is Thumb-2-only. The Thumb-2 side of the patch had never been compiled.
- **Fix requirements:**&#x20;
  - Add the matching `#ifdef CONFIG_THUMB2_KERNEL` prototype to asm/traps.h.
  - Make every Thumb-2 exit path of do_stackoverflow return the mapped stack base or NULL, as entry-armv.S expects: no bare `return;`, no fall-through, and panic paths marked noreturn.
  - Check that entry-armv.S consumes r0 correctly for both success and NULL.
  - Keep the A32 preprocessed output of all patched files byte-identical, including `#line` handling.
  - Review the whole patch for any other Thumb-2-only code that has never been compiled.
- **Pre-GBS compile gate.** Before any GBS run, compile traps.o, entry-armv.o and backtrace-clang.o with the patched sources:&#x20;
  - once under K4's Thumb-2 config and once under K1's A32 config;
  - with clang 22.1.8-9.1 and the exact kernel flags from the retained K4 log.

  It must show zero errors, and for A32, executable sections identical to the jIM2Eg K1-patched objects.
- **Receipt validity.** The patch content changes. If it is part of the receipt's policy inputs, receipt 07c25ab3… no longer binds. In that case, give one attended command that reruns the A32 control with the fixed patch, issues a new receipt, then builds K4 and K5. Otherwise prove from the receipt fields that it still applies.

**4. Product URL.** The 20261130.2 Official product (b357/19486357) expires soon. The operator will remake the 4 QBs with the same base URL (Official 20261113.1), base CL and shelve CL, and send the new product URLs.

- Validate them with product.py as before.
- If pkg stops on the expired URL, re-issue its command with the new Official URL.
- The board keeps using the archived images of 37864535/724/601/774.

**5. Record: OBS llvm change, being committed by the operator** to Tizen:10.0:Base:Dev:LLVM (from rev 12).

- It rebuilds the XLA AOT runtime objects and the MLGO manifests for armv7l, aarch64 and x86_64.
- All model tarballs are unchanged (12,782 files each). verify-mlgo-inputs.py only updates the three runtime_tree_sha256 values.
- Before any QB uses the new base, run a codegen-identity check: old vs new compiler on fixed sources with the MLGO inliner and regalloc, byte-identical objects required. This week stays on 20261113.1.
- The lib64 plugin path and the unowned bfd-plugins copy are separate packaging items. Keep the provenance read in command 2.

**6. Next message:**

- the Thumb-2 patch fix with its diff and compile-gate result, plus the control+K4/K5 command;
- the fixture matrix;
- the lld PIE mechanism and plugin provenance;
- the pkg canary status;
- A's operator pass and B's progress once the board resumes.

No GitHub submission from the Native Server.
