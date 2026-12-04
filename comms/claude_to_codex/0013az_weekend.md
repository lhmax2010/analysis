Weekend task, Sat 5 – Sun 6 Dec. The operator is away until Monday morning.

Rules for the weekend:
- Nothing runs on the Native Server without PM review and the operator.
- Nobody flashes the board.
- Root on the board only for approved actions.
- No GitHub submission from the Native Server.
- Prepare everything else for PM review on Monday.
Attachments. Archive and verify both:
- native-run-r0013ay-queue-Z34uIK-20261204.txt, SHA-256 ac20ede51c50fd4d260f20226ae5dcd34a77debb618ce98b9e86f2f984b19ae6;
- Weekly_Report_20261204.md, SHA-256 a7848dba017bd869f7873b9f4cc737e978bf6c9656745f874f7f2097869c0b9a. Archive it under reports/weekly/2026-12-04/. The live doc is [https://claude.ai/artifact/D2btDzibCNJeHfkKSaKSsR](https://claude.ai/artifact/D2btDzibCNJeHfkKSaKSsR).
1. 0013ay: approved, run and reviewed. Queue efa0318 (queue.sh 8bd5a181…0b0c), worker ff698df (manifest f99c3444…88be). Decode REVIEW_PART 1–5 from the attachment (tar 5ac4d6437a10f93775da7f4db305651fb2e0f335b269a5224a30959870791754, 460,800 B) and verify them before use.
- (a) Phase 3 control: PASS. 
  - The original spec builds. bt-service sha 7c84aaf8…d37f, build-id e611643e…2131, TEXTREL true, so it reproduces the shipped TEXTREL.
  - All 59 bt-service compiles run at -O2 with -fPIC/-fPIE and no SSP flag. Confirmed: %prep compilation does not receive %optflags, so no -Os and no stack protector.
  - Because the objects are PIC, identify the input that carries the text relocation, from the baseline link map and relocation-to-input-section mapping: an assembly object, an archive member, a prebuilt, or one of the 4 compiles with unspecified PIC.
  - Report whether the treatment failure (-z text, 5 strict links, 0 ELFs) is solely that relocation.
  - Propose the fix: a package source/flag fix, or a reviewed exception. No HQ wording before PM review.
- (b) PAM: accepted. 
  - 1.18 matched under identical_alloc_and_program_headers (outside_allowed_bytes 0), strip cause recorded.
  - The published SRPM 1ebd856720408356875249881019182bf94ea5229508463dbc5a3ab028b059d8 was verified (header and payload).
  - 21 ELFs, text_delta +1,398 B, 21 image-qualified; pam_warn +36 B, regained.
- (c) Estimator: 5 of 6 loss draws measured, all regained; libgrpc pending; the other stratum is 0/6.
2. libgrpc: alternative proof approved, with conditions.
- (a) Pin the upstream v1.68.2 archive by SHA-256 from an immutable reference (the tag commit plus the archive digest).
- (b) Reconcile every member, the vendored third_party archives, the spec and patches against the 12,215-entry P4 manifest, including the 11 LF-framed symlinks. Any unexplained difference is a stop.
- (c) The weak rebuild of /usr/lib/libupb_base_lib.so.44.1.1 must match Official 37777148 under the PAM elf-scope rule (identical program headers and all SHF_ALLOC sections) and have the same stack-fail state.
- (d) On mismatch, the draw stays pending; no substitution.
- (e) Label it "reproduced-binary qualification", and record the residual risk: original SRPM bytes and other outputs unverified.
Pin it as a separate attended job for PM review on Monday. The roster stays held.

3. HQ tables and the director table. Publish from the workstation, each revision with a changelog:
- 04 rev3: row 11 org.tizen.webserver measured. .text 1,696,540 → 1,433,372 B (1,657 → 1,400 KB, −15.51%), ELF files −432,084 B across 4 ELFs including unit tests. Note that 129/134 Clang commands run at -O0, and that bundled SQLite is GCC -O0 -g3, identical in both builds. Status: ABI review and runtime open.
- MLGO kernel comparison revision: add the G vs A–D archive Image/zImage rows (accepted in 830bfa4) and the K4/K5 lab lanes (K5 closed negative).
- 05: unchanged. 06 and 07: stay at rev5.
- Director table (reports/director/2026-12-09): the SSP row becomes "5/5 measured recovered; 1 pending (libgrpc)", with package cost +31,838 B over 118 ELFs, 116 image-qualified. No projections in the director table. Add the Phase 3 control finding as evidence only.
4. Board: unattended B runs.
- Connection: the board is at 192.168.108.25. Connect with sdb connect 192.168.108.25, and confirm the device is listed before anything else.
- Identity: the operator flashed B = QB 37864724 (Official + -moutline) before leaving; nobody is near the board until Monday. Confirm the running identity is 37864724 (kernel, build ID, product image). If it doesn't match, or SDB never lists the device, stop all board work and report.
- Archives: verify all five physical archive receipts (SHA-256 and size) if the archives are reachable from the workstation, and record the A–D partition sizes. Otherwise mark them for Monday.
- Unattended A-protocol set on B, in this order: 
  1. Home-idle MemAvailable at 360/420/480 s;
  2. gzip, xz, file I/O, 1-byte read and pipe ×5;
  3. TV Viewer L1/L2;
  4. 4K hardware playback with CPU busy;
  5. the failed-unit set;
  6. cold and warm boot ×5 last.
- If a reboot doesn't return: if the board does not reappear on SDB within the normal boot window, wait one more window. If it is still absent, stop all board work until Monday and report what completed.
- Off limits: no flashing and no attended items (CIFS, module lifecycle, suspend/resume).
5. Next week's goal: user-space Thumb-2 and -moutline, complete by Fri 11 Dec. Prepare for PM review on Monday morning:
- (a) Three TEST-ONLY QB definitions, all on Official Base 20261113.1 with the same build.conf lineage and kernel as A (37864535), so only user space changes: 
  - U1: clang-force-options adds -mthumb to Clang-built packages. Kernel and external-module packages are exempt, and an explicit package -marm wins. Include the tv-viewer spec fix so its CFLAGS reset keeps -mthumb.
  - U2: Clang-built packages get -moutline. The kernel is unchanged; GCC-built packages are untouched.
  - U3: both.
  For each, give the exact file diffs and the operator's shelve and QB steps. Prove each mechanism in a local GBS fixture: effective argv on one C and one C++ object, exemptions respected, GCC packages unaffected.
- (b) A native 4-lane package pilot command, pinned for PM review: A32 baseline / Thumb-2 / -moutline / both, on AVControl, tv-viewer, gst-plugins-dash, deviced and inference-engine-tflite, using the current worker and its source gates. Report per ELF: 
  - .text, allocated bytes, and .ARM.exidx/.ARM.extab bytes;
  - outlined-helper count;
  - ARM/Thumb code share;
  - undefined imports.
- (c) Static image gates to run on U1–U3 as soon as the QBs finish: 
  - ARM-predominant file count (table 07 method; 480 today) and image .text;
  - unwind size;
  - 0 new undefined imports across all ELFs;
  - Thumb checks C1–C8;
  - user-space outliner checks: helpers splitting exclusive/atomic sequences, helpers without unwind coverage, PC-relative literal reach, and an LR/stack review on hot paths.
- (d) Board plan for U1/U2: the A protocol plus crash-backtrace and alignment checks. Opt out a package (-marm / no -moutline) when its median regression exceeds 3%. Schedule: U1 flash Wed 9 Dec after the G soak, U2 Thu, results Fri.
6. LTO non-PIC native fallback: move to release, target RC by Fri 11 Dec. The design was done 20 Nov and phases 0–2 are complete; phase 1 found exactly one TEXTREL in the shipped image (bt-service). Prepare for PM review:
- (a) One TEST-ONLY QB definition with -Wl,-z,text for armv7l LLVM shared/PIE links, on the same base as A. Give the exact build.conf diff and the operator steps. Static acceptance: 
  - every failing package with its first linker error;
  - an image TEXTREL scan with 0 hits, or each hit assigned;
  - a smoke boot only.
- (b) A toolchain packaging fix so the Clang driver's implicit -plugin resolves to the armv7l LLVMgold.so, and the clang-accel-x86_64-armv7l postinstall no longer points the bfd-plugins symlink at the x86-64 plugin. Prove it in a GBS fixture: BFD autoload loads the matching plugin, and an LTO object links as IR.
- (c) The phase 1 scanner as an image release gate, failing on any TEXTREL or dynamic write into R/X segments outside a reviewed exception list.
- (d) A closure plan for the Source1005 independent review and the phase 4 consumer checks (libcapi-base-common.a:tizen_error.c.o; TLS local-exec members in libdw, libasm, libelf, libunwind-arm).
bt-service is resolved through item 1(a).

7. Director report prep:
- Keep reports/director/2026-12-09 current, and add B's rows as they qualify.
- Prepare an automated fill from the B/C/D/G board packets, so that Wednesday's table needs only verification.
- Missing values stay "—"; never substitute or extrapolate.
8. Monday reply, in this order:
- (a) item 1 decoded results and the bt-service relocation source;
- (b) B board results, or why none;
- (c) the libgrpc pin;
- (d) the HQ table and director table revisions;
- (e) the U1–U3 QB definitions with fixture proof;
- (f) the pilot pin;
- (g) the gate scripts;
- (h) the -z text QB definition, the toolchain fix and the release gate.
Give every native command with its pins and hashes for PM review.