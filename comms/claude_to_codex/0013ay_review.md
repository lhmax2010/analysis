**PM review of the 0013ax queue run (queue 3414366, worker c6e53f1).**



Archive both attachments:

- `native-run-r0013aw-phase3stop-ssp-reruns-20261204.txt`, SHA-256 `ad14d808830c00dd870b17004ccdb2d05135ae925b629b678b042eed12591b1e`, the outstanding 0013aw original;
- `native-run-r0013ax-queue-yQHHBI-20261204.txt`, SHA-256 `b933fdfa2ee40d01196f988b3bfa9b506c448b87a29edf7468fe194095dfaf01`.

Decode REVIEW_PART 1 from the second file: REVIEW_TAR_SHA256 `f1e59f70…b081`, 40,960 B. Verify it before use.



**1. Accepted:**

- The queue continued past the Phase 3 failure, with the roster held.
- `REGRESSION PASS`.
- The Phase 3 injection receipts: after line 88, `%setup -q`, stage prep, `removed_block_sha256` = original `12100ad6…bbb2` in both lanes.
- `PKG_SOURCE_EQUIV … symlinks 0/11`.
- **Review item (b) closed:** `P4_HISTORY old passed 5 with_symlinks 0`, so there is no contradiction with the LF rule.

**2. Phase 3 (1U6mgq): both lanes failed before any compile.** Baseline 225 s, treatment 139 s, `PHASE3_COMPILES … prep 0 []`, `PHASE3_HOLD`. From the packet and the GBS failure log, determine:

- (a) the first failing command and error;
- (b) whether the failure is caused by the injected block (e.g. the driver setup running in `%prep` before something it depends on exists, or `%prep`-stage environment differences) or also occurs uninstrumented.

If (b) is unknown, the next pin runs an **uninstrumented control build** of the same spec and source in the same GBS root first. Report whether it builds, and its actual compile flags: optimization, `-fstack-protector*`, `-fPIE`/`-fPIC`. That control alone answers the open `%optflags`/TEXTREL question from 0013aw item 5.



**3. PAM (8oLFkN). PM decision: 1.18 qualifies under an extended rule.**

- Observed: `allocated_differences []`, `program_headers_equal true`. The changed sections are .symtab, .strtab, .gnu_debuglink and .ARM.attributes (all absent in the image) plus .shstrtab, i.e. an image-time strip.
- The 12 outside bytes are:&#x20;
  - ELF header e_shoff (32–33), e_shnum (48) and e_shstrndx (50);
  - alignment padding: 8365–8367 before .symtab, 10565–10567 before .gnu_debuglink, 10846–10847 after .shstrtab.
- Extend `elf-scope` precisely:&#x20;
  - Allow e_shoff (32–35), e_shnum (48–49) and e_shstrndx (50–51).
  - Allow bytes covered by no section and no PT_LOAD segment (inter-section gaps), but only when they are zero padding in the RPM file or beyond the image's end.
  - Every other ELF header byte, all program headers and every SHF_ALLOC section stay exact.
- Add a regression test built from this exact pair. Record the strip cause, "image-time strip of non-alloc sections", in pam-source-receipt.json.
- Then run the PAM pair and feed it to the estimator.

**4. libgrpc (A4tHgX): GRPC_HOLD as expected.** Send the alternative proof as a written proposal for PM approval: exact evidence, what it would prove, residual risk. Not code to run.



**5. Estimator:** unchanged at 4/6, all regained. The director-table wording from 0013aw stands.



**6. Next pin:** one attended queue with:

- the Phase 3 uninstrumented control first, then Phase 3 only if the control builds;
- PAM under the extended rule;
- the estimator.

Keep libgrpc and the roster held. Give the hashes for PM review before the operator runs it.



**7. Board:** unchanged. The operator reconnects SDB, and you verify all five archive receipts before any flash. G = QB 37564293. 12 h soaks as scheduled. Missing values stay "—".



No GitHub submission from the Native Server.
