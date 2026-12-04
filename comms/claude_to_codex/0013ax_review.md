PM review of 0013aw (05c3e90; worker 56a443c; queue 8f7d297), plus the 4 Dec queue results.

Archive both attachments:
- native-run-r0013aw-phase3stop-ssp-reruns-20261204.txt, SHA-256 ad14d808830c00dd870b17004ccdb2d05135ae925b629b678b042eed12591b1e;
- native-run-r0013aw-stops-detail-20261204.txt, SHA-256 cf3b836ef541d16b3b3ee4d0c626e810cac4edf1072ee2252069e5007911dcea. The native copy's in-file hash is 3dbedb1a…d1c2, without the command echo.
1. 0013aw accepted.
- SSP: 4 of 6 loss draws measured, all 4 regained the stack-fail reference. .text deltas: pathchk +200 B, tac +272 B, libroot-app-parser +72 B, libgstjoin +108 B.
- Three-package total +30,440 B over 97 ELFs, 95 image-qualified.
- The three TABLES tars and package-impact JSONs, archived and hash-checked.
2. Launcher reviewed and run. queue.sh bea8ddc8ef7e3cb49a4cafd23b853ef058856ad79bd1674294cea751ae41a847 at 8f7d297; worker 56a443c. Pins:
- inputs index 05ddab311630facbb36c710c72cc09fbea50f8e4f35348a2b12d09b6676eba86;
- run.sh 5cd21856…, summary.py bf381686…, impact.py d60fa1eb…, pam.py dfa3ba7a….
Safety scan clean.

3. Director table wording (reports/director/2026-12-09):
- Until 6 of 6 loss draws are measured, the "Strong SSP · recovered" row shows only "4/4 measured recovered; 2 pending".
- Remove "respondent-only projection 596/596" and "397–596" from the director table. Keep the hypergeometric interval and projections in the reply and evidence only.
- Label the cost row as measured package .text only. No image-wide cost until the other stratum has measurements.
4. Queue results.
- queue.sh exited after the Phase 3 failure (set -euo pipefail on a nonzero run_job phase3), as flagged in review.
- The operator then ran the two SSP jobs separately in the same queue directory, with the same verified run.sh, summary.py and impact.py and the identical env and pins.
- Estimator unchanged: LOSS_PARTIAL measured 4 regained 4, other stratum 0/6.
5. Phase 3 (LUGuLH).
- PKG_SOURCE_EQUIV PASS P4 476, so the BOM correction is confirmed.
- The stop expected one literal %build in the pinned spec is a real spec shape. bluetooth-frwk.spec (sha 12100ad6…bbb2) has no %build header. Its exports, cmake . and make run in %prep after %setup -q (lines 88–115). A dangling %cmake \ at line 117 precedes %install.
- Change the injection to the stage that actually compiles: immediately after the single %setup -q in %prep. Fail closed unless there is exactly one %setup/%autosetup and no %build. Do not add an empty %build.
- Prove the spec is otherwise byte-unchanged, record the injection point and stage in the receipt, and confirm from the build log that the compile commands run under the injected driver.
- Add regression tests for both spec shapes.
- Separate question, evidence only: compiling in %prep may not receive %optflags. From the Official bt-service build log, or the rebuilt default lane, show the actual compile flags for bluetooth-frwk-service: optimization level, -fstack-protector*, -fPIE/-fPIC. Say whether this explains the pre-existing bt-service TEXTREL. No conclusion in HQ wording until PM review.
6. PAM (iGFYRw).
- The single candidate, 1.18, has the same GNU build ID as Official pam_warn.so (03724ea2f9068bb627d19a7a69ab6509e89d8898), but file sha ecaae33a… vs image 434bf31e…. owner_records is empty because the owner table matches by file digest.
- 1.46 was never evaluated: there's no armv7l pam-modules-extra row. Confirm from the published list.
- Compare the RPM payload and the image file section by section. Accept 1.18 only if every SHF_ALLOC section and the program headers are byte-identical, and the differences are limited to non-alloc sections or the section header table. That's the same rule as the A32 control.
- Record the differing sections in pam-source-receipt.json and add this as an explicit second match mode. Build-ID equality alone is not sufficient.
- If zero or more than one candidate qualifies, stop and report every PAM_CANDIDATE record. No fallback to another source or a different drawn path.
- Explain why the image file differs, e.g. image-time strip or debuglink.
7. libgrpc (RHlM23).
- PKG_SOURCE_EQUIV PASS P4 12215, so the LF-framed symlink rule is confirmed.
- The new stop is SRPM_SECONDARY_UNAVAILABLE grpc-1.68.2-0.src.rpm, then unresolved Source: https://github.com/grpc/grpc/archive/v%{version}.tar.gz.
- First, locate the published grpc-1.68.2-0.src.rpm by pinned digest (Official repo, OBS, or the Product). If found, compare its Source0 tar members to the P4 tree.
- If it is not published, propose an alternative proof for PM approval before any run. Candidates: the P4 tree vs the upstream v1.68.2 archive member digests, plus the existing weak-baseline image qualification. Do not relax the gate on your own.
8. Carried review items:
- (a) The next queue records the Phase 3 rc and continues to the SSP jobs. The roster stays held until Phase 3 passes PM review.
- (b) Confirm from retained p4-source-proof receipts whether any earlier P4 PASS manifest contained symlink rows. If one passed under the old rule, explain the contradiction. Add the verified symlink count to the PKG_SOURCE_EQUIV PASS line.
9. Next pin:
- One attended queue: Phase 3 → PAM → libgrpc (only if item 7 resolves without needing PM approval) → estimator, plus the regression tests.
- Give all hashes for PM review before the operator runs it.
- Return the decoded results (Phase 3 lane/review, PAM receipt, libgrpc gate with symlink count, the updated estimator) and the Wednesday table update.
10. Board:
- The operator reconnects SDB and confirms G = QB 37564293. B is first after verification of all five physical archive receipts (SHA-256 and size).
- 12 h soaks: the better of B/D Mon 7 → Tue 8 Dec, G Tue 8 → Wed 9 Dec.
- If a metric can't be completed on all five images by Wednesday, keep the row with "—" and status open. Never substitute or extrapolate.
No GitHub submission from the Native Server.