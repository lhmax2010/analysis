**PM review of 0013as (a9c9b79 / 841c514) and the terminal C results.**



**0. Archive both attachments byte-for-byte:**

- `native-run-r0013as-terminalC-n5-hardening-20261203.txt`: `7f1bf24c5065ba4e39c8a24ad047571203d8a6b9f5b069346476d1bf3465ff58`
- `native-run-r0013as-n5-packet-lp39yrwb-20261203.txt`: `06014be49c88d30af70a7db61b99506a4dd35fc918280889db010869f0443caf`. Its N5_PART decodes to the 274,312-byte JSON 43a54c11…; PM verified it.

**1. Approved and running:**

- kernel.sh (d38d5df2…) in terminal A;
- pkg (run.sh 5cd21856…, index 2244083e…) in terminal B.

n5.py and hardening.py have run (terminal C). Also accepted:

- the Thumb-only boundary `strex` delta, which matches the v6.12 A32 v6K svc_exit;
- the config-qualified per-object rules;
- the 168-cell FatLTO matrix with the BFD autoload control (no LLVMgold loaded, native selected).

**2. N5 webserver: PM reading of the packet.**

- argv: baseline is `-O0` ×129 plus 5 default; treatment is `-Os` ×134. CU kinds per lane: clang 77, assembler 10, foreign 5. scope_diff is empty.
- The 4 invariant foreign records are glibc csu (`abi-note.c` and `init.c` from Scrt1.o/crt1.o, GCC 14.2.0, matching hashes). Those are accepted.
- The 1 unproved record is `sqlite3.c` in liblighttpd.so: `GNU C17 14.2.0 … -march=armv7-a -g3 -O0 -fPIC`, the same in both lanes. The package's internal sqlite sub-build uses `cc` (GCC) with hardcoded `-O0`, so the treatment never reaches it.
- Required:&#x20;
  - (a) Prove sqlite3.o is byte-identical, or code-identical, between the lanes and classify it as invariant, so the canary can pass with the delta attributed to the 77 clang CUs. If it can't be proven, report exactly why.
  - (b) State the corrected N5 delta with sqlite excluded or attributed.
  - (c) Record two HQ size findings:&#x20;
    - the Official org.tizen.webserver builds its Clang CUs at `-O0` (129 of 134 commands);
    - its bundled SQLite is built by GCC at `-O0 -g3` in the LLVM image too, which makes it a mixed-toolchain package.

    Put both in HQ table 06 notes with the size at stake; don't recommend a fix yet.
- Then let the pkg roster continue under PM rules. The Phase 3 `-z text` trial still waits for PKG_CANARY PASS.

**3. Hardening census (pm0013as-hardening.e89rpfsm), highest priority.**

- Image totals: 4,796 vs 4,793 arm-loadable ELFs; FAIL_REFERENCE 3,854 vs 3,319 (loss 612).
- Parity over 4,790 matched paths:&#x20;
  - ssp FAIL→NONE 596, NONE→FAIL 77, FAIL→GUARD_ONLY 16, GUARD_ONLY→NONE 9;
  - relro lost 28, gained 23; now lost 2;
  - fortify lost 34, gained 179.
- ERRORS 2. The TABLES packet is 103 parts and libir.packet 15, too large to page.

Required:

- (a) A compact read-only summary command, at most \~100 output lines:&#x20;
  - the 596 ssp losses grouped by owning package, with counts sorted descending and 2–3 example paths for the top 30;
  - the same grouping for relro/now losses and fortify losses;
  - the two ERRORS.
- (b) **Root-cause test.** Hypothesis: GCC build roots install gcc-warning-build-env, whose gcc-force-options-only injects `-fstack-protector-strong -D_FORTIFY_SOURCE=2 -Wl,-z,relro …` into every gcc call, even for packages that ignore %optflags. Clang has no equivalent forcing, so packages that drop CFLAGS lose hardening only under LLVM. libir/soc-ir-interface is a likely example.&#x20;
  - Prove or refute it for the top losing packages: retained argv and logs (protector flags present or absent per compile), the package's flag handling, and the gcc-force-options-only contents versus clang.cfg/build.conf in both roots.
  - Separate "flag absent" from "flag present but no qualifying function" (heuristic difference). For a sample, recompile one losing CU with `-fstack-protector-strong` and show whether a canary appears.
- (c) If confirmed, propose an LLVM-side fix: forced flags for clang in the user-space build path (clang.cfg, build.conf optflags or a wrapper equivalent to gcc-force-options), with explicit exclusions for kernel, bootloader and freestanding (`-ffreestanding`/`-nostdlib`) builds, plus a single-package canary proof. It's a toolchain change in the operator's OBS llvm/build.conf, so make no change until PM and the operator approve.
- (d) No HQ wording yet. After (b), give me a one-paragraph factual summary for review.

**4. Still pending:** the fresh A32 receipt, K4/K5 sizes with deltas, and the linked asm_store_regs_values caller evidence from terminal A. The Thumb-2 flash stays unapproved.



**Addendum: terminal B, pkg at 841c514 (pm0013-pkg.2nlPFS).** Archive `native-run-r0013as-pkg-2nlPFS-20261203.txt`, SHA-256 `47aecc279bf322e59baf598ceecb57defba26ced975e4422fee9a09981b2c638`.

- The same as ZynOHK: SHELVES_VERIFIED, `PKG_SOURCE_EQUIV PASS P4 416`, both lanes built, then `PKG_RESULT N5 org.tizen.webserver False treatment argv or ELF scope unproved`, PKG_STOP.
- This is the sqlite3.c record from section 2 of my review. Once sqlite3.o is proven invariant between the lanes, re-pin pkg so the canary can pass and the roster continues.
- TABLES packet e34b0d5c… has 2 parts. Part 1 is in the attachment; part 2 follows if the operator returns it.



Part 2 is attached: `native-run-r0013as-pkg-2nlPFS-tables-part2-20261203.txt`, SHA-256 `88196a9ae5988a3130f9774bad403b4f213a127c3829e8cbac6b5a81cf251c27`. PM reassembled parts 1+2 and checked the tables tar against e34b0d5c… (491,520 B). It contains the N5 n5-cu-proof.json, pkg-results.jsonl and pkg-table-rows.tsv.



No GitHub submission from the Native Server.
