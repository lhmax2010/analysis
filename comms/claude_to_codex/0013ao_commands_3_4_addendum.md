Addendum to the 0013an review: results from commands 3 and 4.
0. Archive the attachment byte-for-byte: native-run-r0013an-fixture-oFnRII-read-4dU8J5-20261202.txt, SHA-256 160db4bfdf6e63819c9900505b2350ef8f6cbee22cac728555b2e1b1834735a3. Its 4 REV4_PACKET parts reassemble to 1151f1d7… (44,826 B); PM verified this. The fixture's single page will follow.
1. Command 1 (receipt) passed: A32_RECEIPT …/pm0013ae-receipt.Y7O6cY/identity.json 07c25ab3435b566cabfdff5629201ca58fa192d25c55483561e80d16309e533d. Command 2 (K4/K5) is running in the operator's attended terminal; its output follows tomorrow.
2. Command 3 (plugin fixture, oFnRII) failed. The in-root /bin/bash -s fixture exited 1 (CalledProcessError in phase2.py line 22). RESULTS is 126e9f57…, 1 part; the operator will return the page. Diagnose it from matrix.log, fix it, and re-pin. Don't rerun until PM reviews.
3. Command 4 (read, 4dU8J5):
- S13 is closed as NOT_MEASURABLE_ON_PERF_CONFIG. Config has # CONFIG_KALLSYMS is not set. In sysfs.c (sha 9fa7e0e0…), line 21 is #ifdef CONFIG_KALLSYMS around add_sect_attrs, and lines 231–235 hold the !CONFIG_KALLSYMS stub that returns 0. Record this in the board ledger for all four images.
- Plugin: IMPLICIT_ARGV confirms -plugin /usr/bin/../lib64/LLVMgold.so, and /usr/lib/LLVMgold.so is owned by llvm-devel-22.1.8-9.1.armv7l. After that, lld() stopped with "REVIEW lld" and printed nothing for /usr/lib/bfd-plugins/LLVMgold.so. I suspect rpm -qf returned "not owned by any package", which made the strict guest call raise.
  - Make ownership a reported value (owned or unowned), not an exception.
  - Also report the bfd-plugins file type: copy, symlink or hardlink, plus its mtime.
  - The lld PIE mechanism check was skipped; it must run independently of the plugin lines.
  - Write up the lib64 driver path and the possibly unowned bfd-plugins copy as a packaging note for the operator's OBS LLVM package.
- HQ 06 rev4 is accepted for content review. 23 of 27 packages are matched, with total .text 13,784,988 → 13,298,286 B (−486,702 B, −3.53%). 07 rev4: unknown owners went from 382 to 31. Before HQ release:
  - (a) soc-ir-interface: libir.so and libir.so.1 report the identical 13,208 → 32,380 B. Confirm from the image whether they are the same inode, symlink or byte-identical copy. If they are one library, count it once (then +19,172 B, +145%) and fix the table. Then explain the 2.45× growth: ISA mode (A32 vs Thumb-2) per file, optimisation level and flags from the build logs, and the largest per-function deltas. Do this offline where the retained ELFs allow; otherwise prepare a read-only pin.
  - (b) Give a one-line cause hypothesis with evidence for every growing row: feature-config-daemon +30.2%, mdnsresponder +28.3%, capi-voice-source-manager-tv +12.2%, capi-stt-wrapper-tv +10.9%, vdlinux-usb-modules +204 B.
  - (c) Add a totals row and a one-paragraph summary for HQ.
  - (d) Explain the 31 remaining unknown owners in 07, grouped by reason.
- pkg: the manifest receipt matches c0f914ca…. The canary fix follows section 2 of the 0013an review.
4. Next message: the fixture diagnosis with a new pin; K4/K5 results; HQ 06/07 rev5 with the fixes above; the lld PIE mechanism; the fixed pkg pin; and the board results.
No GitHub submission from the Native Server.
