**PM review of 0013at (d2bff28 / 72a2fa3 / 0a0b30b), plus the terminal B/C results.** Archive `native-run-r0013at-guardsample-causes-20261203.txt`, SHA-256 `8056bf4613eb82a0749551c5c48192c9ad4e9ba7f12e202fb008c8282ef7622e`.



**1. Accepted:**

- The N5 canary pass and the SQLite invariance proof (the same sqlite3.o, 7c06710e…).
- The N5 package result: −263,168 B .text (−15.51%) and −432,084 B file size across four ELFs, including the unit-test RPM. It stays labelled as a package measurement, with the ABI and runtime review still open.
- Prepare the Phase 3 `-z text` trial.

**2. pkg at 0a0b30b is approved** (run.sh 5cd21856…, index d0a2787b…), and the operator is starting it now. If the native P4 client rejects `p4 print -B 0`, the worker should stop at staging. Prepare a fallback that strips only a leading EF BB BF from files whose fstat headType is utf8-based, then re-verifies size and MD5 against fstat. Strip nothing else.



**3. Hardening: the likely root cause is in the build.conf lines from causes.sh (8353548, pm0013at-causes.tmv9puch).**

- GCC image 37564293, build.conf 5e78db50…, line 382: `__global_cflags … -fstack-protector-strong …`.
- Official LLVM image 37777148, build.conf 98690f23…:&#x20;
  - line 210: `%__optflags_toolchain_clang -Os -fstack-protector …`, the weak variant;
  - line 217: `%__optflags_toolchain_gcc -O2 -fno-inline-functions -fstack-protector-strong`;
  - line 459: `__optflags` composed from the toolchain flags.
- gcc-force-options-only is identical in both roots (139da00a…) and only affects gcc. **The wrapper hypothesis is withdrawn.** The leading explanation is that clang user-space builds use `-fstack-protector` instead of `-strong`.
- Other results:&#x20;
  - CAUSE_DWARF had no matching debug for any sample, so there is no per-CU flag evidence;
  - the coreutils, util-linux and abseil specs append to CFLAGS rather than replacing them, consistent with build.conf-driven flags;
  - the guard-sample replay stopped fail-closed with `Base RPM cat does not match the measured image`, which is correct behaviour.

Required:

- (a) Prove the mechanism with a minimal, deterministic replay in a retained LLVM root, no image match needed. Take two or three real losing CUs from the top owners (coreutils, pulseaudio, util-linux, systemd, abseil-cpp), or representative sources, and compile each with the effective build.conf flags under `-fstack-protector` and under `-fstack-protector-strong`. Report the functions with canaries and `__stack_chk_fail` references for each. Pin it for PM review.
- (b) Estimate the full-image impact of switching clang to `-strong`. Give the expected number of ELFs regaining protection, using the 596-path list as the reference set, and the expected .text cost. Measure the size on the webserver N5 lanes or a small roster sample, not by extrapolation alone.
- (c) Also explain the 28 RELRO and 2 BIND_NOW losses and the 34 fortify losses: build.conf differences, packages overriding LDFLAGS, or something else.
- (d) Write no HQ wording and propose no build.conf change until PM reviews (a)–(c). The fix (line 210 → `-fstack-protector-strong`) is the operator's decision on their OBS build.conf.

**4. Still outstanding:** kernel.sh at 841c514 (terminal A). Send the compile gate, fresh A32 receipt, K4/K5 deltas and caller evidence when its output arrives.



No GitHub submission from the Native Server.
