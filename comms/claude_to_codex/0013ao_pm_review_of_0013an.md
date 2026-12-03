**PM review of 0013an (f4cb84b / 25b2648 / 9aa13a4).**



**0. Archive these attachments byte-for-byte and check their SHA-256:**

- `native-run-r0013am-pkg-puqOnk-progress-20261202.txt`: `59110c9ecabd50515558f5b15d610365cd5391f437ede43ec081c26f2a98bff5`
- `native-run-r0013am-pkg-puqOnk-canary-errors-20261202.txt`: `c2b3a3b06fc9545be825dabc16ad524e6c92b94c7ea81b9cc74ef05e2533a5cc`
- `native-run-r0013am-pkg-puqOnk-canary-diag-20261202.txt`: `cdc07b8b0f7b0df0b0748521218ff4d211600e3f7b35367646f99a144b4b93fc`

**1. Commands 1–4 are approved and running.** Command 1 is the receipt at 25b2648 (run.sh d13518ad…). Command 2 is K4/K5 at 25b2648, run right after command 1's receipt. Command 3 is the fixture at 25b2648 (run.sh 47151073…). Command 4 is read.sh at 9aa13a4 (e80cf108…). The operator returns their outputs.



**2. pkg canary failed in the baseline lane. This is a harness defect.**

- puqOnk passed SHELVES_VERIFIED: c89e2317…, excluded CL 14337558, owner libdeflate, 1 file.
- PKG_PLAN: 104 packages, canary org.tizen.webserver.
- The canary's **unmodified baseline** build then failed: GBS %build, make Error 2, PKG_STOP "canary failed". Source pin: SRPM org.tizen.webserver-0.4-1 from `//TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/CONNECTIVITY/Web-server/webserver#14131900`, SHELVES 14452802.

PM diagnosis from the attached read-only outputs:

- (a) **Confirmed: P4 escape bug in source staging.** The staged tree contains `po/ks_IN%40devanagari.po`; it is the only file with `%` in its name, and there are 123 po files. CMake requires `po/ks_IN@devanagari.po` (`No rule to make target`). The stager writes depot-escaped names instead of decoding `%40 → @`, `%23 → #`, `%2A → *` and `%25 → %`.
- (b) **Not missing source.** `Log.h` and `Thread.h` exist in `webserver/src/common/inc` and were copied to `output/Tizen/intermidiates/common/include`. The `'Log.h' file not found` errors for main.cpp and WebServer.cpp come from build order, parallelism or the earlier failure. Determine which by comparing with the Official 20261130.2 build log for the same package: -j level, module order, and the `line 140: PREFIX: command not found` spec line.
- (c) **Cascade, not the wrapper.** lighttpd's configure failed because its CFLAGS/LDFLAGS link libsqlite3.a, libfcgi.a and libcommon.a, which were never built. The `-V` and `-qversion` errors are normal autoconf probes. The pm12 driver is not implicated by this evidence. Keep a wrapper-transparency probe anyway: an autoconf-style compile+link with and without the wrapper in the same root, with identical results.

Required:

- Fix the escape decoding everywhere depot paths become local paths.
- Add a pre-GBS gate: the staged source file list and hashes must equal the Official SRPM for the same package; stop on any difference.
- Re-establish the canary baseline. If org.tizen.webserver still fails after (a), explain (b) with the Official log comparison, or propose a simpler canary with evidence.
- Send the fixed pkg pin for PM review. Rules are unchanged: manifest receipt, P4 ticket, sudo keepalive, single low-priority worker, no native Git.
- Phase 3 (`-z text` trial) stays gated on PKG_CANARY PASS.

**3. TV Viewer (PM decision).**

- L1 on A is 0/5 because TV Viewer is already running before the first launch after every boot. Record L1 as **N/A: platform prelaunches TV Viewer at boot**, with A's evidence.
- L2, relaunch with a prelaunched process, is the launch metric: A median **1.412 s**, IQR 0.090 s.
- On B–D, check once per boot whether the prelaunch still happens. Report any image where it doesn't as a finding; don't silently switch metrics.

**4. 4K accepted.** Functional pass and CPU busy 18.36% over 60 intervals. State the clip's own duration so the ±10% check (630.361 s observed) is explicit.



**5. Board order is unchanged.**

- Morning, operator present: finish A (CIFS, safe module lifecycle, suspend/resume).
- Then one verified flash of B (37864724), the identity and module check, and B's 5 cold boots one at a time. Then C and D, and the soaks on B and D.

**6. Next message:**

- K4/K5 results with deltas against the receipt;
- the plugin fixture matrix;
- command 4's findings: lld PIE mechanism, S13 source guard, LLVMgold owners and versions, rev4 06/07 tables;
- the fixed pkg pin;
- A's operator pass and B's progress.

No GitHub submission from the Native Server.
