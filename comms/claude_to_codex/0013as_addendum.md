Results from terminals 1–3 after 0013aq/0013ar.
0. Archive both attachments byte-for-byte:
- native-run-r0013ap-fixture-L9iaOT-pkg-ZynOHK-20261203.txt: f7ed51fb024e83f6919443426fd001a80099ea09663d8b5a6c12f303e076bda0
- native-run-r0013ar-kernel-t91RYR-readback-libirloader-20261203.txt: 6c0e76701e6d83b1459f3587739d9d3ed37da16a1f5ac326c27d4fb4f36020b0
The first contains the fixture L9iaOT summary (results.tar.gz ab5c56be…, 2 parts not paged) and the pkg ZynOHK TABLES packet (35bfdf81…). The second contains the readback EVIDENCE packet (c0fb5b80…, 3 parts), which carries the fixture rows and pkg data.
1. Kernel (88b6564, pm0013ap-kernel.t91RYR).
- K1: all three PREBUILD_ARGV entries came from the jIM2Eg perf-tree savedcmd files (config 2a316525…), and PREBUILD_OBJECT PASS for traps.o (4 exec sections), entry-armv.o (8) and backtrace-clang.o (1). The A32 gate is accepted.
- K4 then stopped: per-object rule for arch/arm/kernel/traps.c … Makefile: [(23, 'KASAN_SANITIZE_traps.o := n')].
- My earlier instruction was too strict. Classify each per-object rule against the effective K4 .config: 
  - Rules gated by a disabled config are recorded as inert: KASAN_SANITIZE_* (CONFIG_KASAN), KCSAN_SANITIZE_*, KCOV_INSTRUMENT_*, UBSAN_SANITIZE_*, KMSAN_*, GCOV_PROFILE_*, OBJECT_FILES_NON_STANDARD_*.
  - Stop only on rules that change argv under this config: CFLAGS_<obj>, CFLAGS_REMOVE_<obj>, AFLAGS_*, and any sanitizer rule whose config is enabled.
  - Print the classification and the config lines it depends on.
  - Re-pin kernel.sh for PM review, with everything else unchanged.
2. pkg ZynOHK.
- The source gate passed (PKG_SOURCE_EQUIV PASS P4 416) and both lanes built.
- The canary failed with PKG_RESULT N5 org.tizen.webserver False treatment argv or ELF scope unproved, and the Official build log was unavailable (webserver-log-comparison.json).
- From the treatment lane.json and the readback packet, state which proof failed: argv capture, ELF-to-source scope, or delivery. Say whether it's a harness gap or a real treatment problem. Fix it and re-pin.
3. Fixture L9iaOT. 168 cells, 7 routes: rejected both 19, route/control unavailable 34, strict rejected default textrel 6 (up from 4).
- Decode the full matrix from the readback packet.
- Explain the BFD auto-load route. Its LOADER_TRACE shows the wrapper invoked with -plugin /usr/bin/../lib64/LLVMgold.so still in argv, and the probe printed both NATIVE_LOADER_MENTIONS_LLVMGOLD and NATIVE_LOADER_NO_LLVMGOLD. Show the post-strip argv and which plugin BFD actually loaded.
- Name the two new "strict rejected default textrel" cells, and list the 34 unavailable cells with reasons.
4. Readback. It reported RUN kernel 2 matching directories. Use t91RYR for the current kernel run; FiPrSQ is superseded.
5. Priority: possible hardening gap from libir_loader.
- The GCC libir has a version need on ld-linux for __stack_chk_guard@GLIBC_2.4; the LLVM libir has none. On ARM32 glibc, the stack-protector canary normally comes from ld.so through that symbol, so this suggests stack protection is missing from the LLVM build of libir.
- Verify across both full images (37564293 GCC vs 37777148 Official LLVM, plus Custom where retained): 
  - per ELF, references to __stack_chk_fail and __stack_chk_guard, and any -mstack-protector-guard use;
  - package-level counts of protected and unprotected binaries;
  - the list of ELFs that were protected under GCC but not under LLVM.
- Then identify the cause, for example -fstack-protector-strong missing from the LLVM build flags (build.conf, clang.cfg or optflags), or a guard mechanism that doesn't need the symbol. Report before any HQ wording.
- Also check _FORTIFY_SOURCE (__*_chk imports) and RELRO/BIND_NOW parity in the same pass.
6. Thumb-2 (still build-only). Include in the next re-pin the dummy strex in the ARM boundary return (0013ar review item 2b), plus the call-site BLX evidence once K4 links.
No GitHub submission from the Native Server.