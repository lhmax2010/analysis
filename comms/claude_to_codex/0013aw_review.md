**PM review of 0013av / the 4 Dec verified-results table (830bfa4), plus the native results.** Archive `native-run-r0013au-phase3-ssp-pairs-20261204.txt`, SHA-256 `39bda489f4f11d3bd57fe6948c0a2dc04264eb95f8447e0d674958ca2f626eea`.



**1. Verified-results table accepted as this week's verified-results table.** In particular, the archive kernel sizes G vs A–D (Image −869,640 / −1,221,896 / −1,133,368 / −1,428,280 B; zImage −337,744 / −214,840 / −442,224 / −334,912 B) are accepted.



**2. SSP pairs (651b1a5, PRODUCT_URL = 37936861 Official):**

- coreutils (16rVbB): 93 ELFs, text_delta +28,480, image_qualified 92;
- app-context-mgr-parser (VKr4hd): 3 ELFs, +1,852, 2 qualified;
- nnstreamer-misc (jDqY15): 1 ELF, +108, 1 qualified.

Decode their TABLES packets from the attachment. Rerun impact.py with these pairs and report the loss-stratum estimate, stating its uncertainty with 3 of 6 draws complete.



Two stopped:

- (a) **pam-modules-extra (sTnJZG):** `ambiguous published SRPM ['pam-1.1.6-1.18.src.rpm', 'pam-1.1.6-1.46.src.rpm']`. Select the SRPM whose binary RPM NEVRA and build ID match the Official image's pam_warn.so, prove it, and re-pin.
- (b) **libgrpc (b6YiCB):** 11 symlink mismatches, depot size 30 vs staged 29 (e.g. examples/python/auth/helloworld.proto). Determine how P4 represents symlink targets (likely a trailing newline in the stored content). Compare symlinks by target string under that rule, keep the exact type and target check, and add a regression test.

**3. Phase 3 (iRn9jx)** stopped at the source gate: bluetooth-frwk `…/ThrowTheSwitchCodingStandard.md`, depot 8045 vs staged 8048. That's the UTF-8 BOM case: 651b1a5 predates the `p4 print -B 0` fix in 0a0b30b. Re-pin the Phase 3/SSP launcher on top of the BOM fix (with the conditional fallback) and the symlink fix, then rerun Phase 3 on bluetooth-frwk-service and the two stopped SSP pairs. **Run Phase 3 first**, so it can make the Wednesday table.



**4. Roster at 0a0b30b:** still not run. Queue it after Phase 3 and the SSP reruns.



**5. Board schedule for the Thursday director report:**

- The operator reconnects the board today, with the same connection as before. B starts as soon as SDB is visible.
- G = QB 37564293, pending operator confirmation of the physical archive. Verify all five archives (SHA-256 and size receipts) before any flash.
- **Soak reduced to 12 h each (PM decision):** the better of B/D overnight Mon→Tue, G overnight Tue→Wed. Report them as 12 h soaks.
- If a metric can't be completed on all five images by Wednesday, keep the row with "—" and status open. Never substitute or extrapolate.

**6. Wednesday table:** the same format as 830bfa4, plus:

- the board rows for B, C, D and G;
- Phase 3;
- the SSP impact estimate;
- the partition-size rows for A–D from the archives.

No GitHub submission from the Native Server.
