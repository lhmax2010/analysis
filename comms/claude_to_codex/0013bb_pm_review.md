PM review of 0013az (a58187e) and 0013ba (e4f847a), the bt-map native result, new product URLs and the board plan.

Attachments. Archive both, verifying the SHA-256 the operator's terminal printed:
- native-run-r0013az-btmap-roots-20261207.txt: the original directory listing, 0af5206bfec855638c5a622a0a6f8bbe86be559ab6f9b72383dc2eade7cca8f3;
- native-run-r0013ba-btmap-hold-20261207.txt: the bt-map packet, page 1. PACKET_SHA256 is b71e3f01d45e0a5320f6ff4accad85dd21a7fcb6f7c0adac2e3797bd77d34994, 1,015 B.
1. Accepted:
- The Phase 3 control findings: bt-service -O2/-fPIC, no SSP; strict failure "read-only segment has dynamic relocations"; the source object still open.
- PAM, and the estimator at 5/5 recovered with 1 pending.
- 04 rev3, the kernel table revision and the director table update.
- The U1–U3 fixture.
- The bt-map shared-root fix (launcher 98686a5, review.sh 1ff14d51…; worker 3c60134).
- clang-force-options published in Base 20261113.1.
- U2 outlining on all three link routes (0→4 helpers); keep liballshare-core in the post-QB census.
2. bt-map native result: RELINK_HOLD on both links.
- Link 0: the first differing allocated section is .note.gnu.build-id (baseline d2e81062…, replay 5757f58e…).
- Link 1: program_header[0] byte 4 differs, plus the build-id.
Changes:
- (a) Report all differing allocated sections and program-header fields per link, not only the first.
- (b) PM rule (same as the A32 control): a relink qualifies when program headers and every SHF_ALLOC section are byte-identical except .note.gnu.build-id. Build-ID covers non-alloc bytes such as debug info, which can differ between the treatment-built objects and the baseline's. Record the build-ID exemption in the receipt.
- (c) Once link 0 qualifies, map the 26 R_ARM_RELATIVE writes to their input sections and archive members, then repeat with strict text policy.
- (d) Explain link 1's layout difference, and say which captured link is the shipped bt-service.
Re-pin bt-map with the new PRODUCT_URL (item 4) and give the hashes.

3. U1/U2/U3/ZT build.conf patches: blocking defect. gcc-warning-build-env (preinstalled by this build.conf) installs macros.gcc_warning_force (gcc-contrib r2, see artifacts/historical-reports/base-changes-part-02.md §A.6). It already defines:
- %__spec_build_pre as %{___build_pre} + %{set_build_flags} + %{gcc_warning_incompatible} + %{?clang_force_incompatible};
- %__spec_prep_pre.
Your patches redefine %__spec_prep_pre in build.conf, which overrides the package macro and drops its existing prep hook. Fix:
- Retrieve the exact macros.gcc_warning_force from the Base 20261113.1 gcc-contrib RPM (record its SHA-256).
- Compose %__spec_prep_pre as its full existing body plus %{?clang_force_incompatible}.
- Do not redefine %__spec_build_pre; it already calls the hook.
- Prove in the GBS fixture that both the gcc-warning step and clang-force run in %prep and %build, using a %prep-compiling spec (bluetooth-frwk shape) and a normal one.
Re-issue U1/U2/U3/ZT patches and their hashes. The operator creates the QBs only after PM review of the fixed patches.

4. New QBs and product URLs. The 3 Dec URLs are 404. The operator remade the QBs on 7 Dec:
- All native re-pins use 37992109 as PRODUCT_URL; the worker generates gbs.conf from it. Verify the identities through product.py.
- The running grpc keeps 9fe0f69. If it stops on the product download, re-pin grpc only, with 37992109.
5. Board: PM decisions.
- The running image is accepted as B. Product 20261203.3 with kernel build ID f675e88dca380568fafb497e900b4ed0e72f2410 is QB 37936959, the 3 Dec rebuild of CL 14507546 (Official + -moutline) on base 20261113.1. Confirm the QB from on-device product/platform identity, record that as the binding (its archive URL expired), and label every cell "B · 37936959".
- Run B's full unattended A-protocol set now.
- Download PERF flash images now for 37992109, 37992127 and 37992177 (A′, C′, D′) to the workstation, using the earlier method; these URLs also expire. Per file record size and full SHA-256, plus any server checksum. Also record the PERF kernel build ID and the base/CL identity. A mismatch is a hold.
- Equivalence: compare the A′ PERF kernel with A 37864535 (build ID 226428f8…, decompressed Image 11d745ac…61e1), plus the platform package NEVRAs. If only build-ID/timestamp fields differ, A's accepted board results stand, labeled "A (37864535), equivalent to 37992109"; otherwise A′ joins the schedule. Record the same comparison for C′ vs C (440d9996…) and D′ vs D (b1db341c…) where kernels are available.
- Schedule: 
  - Today: B now, then request the D′ flash and run D′.
  - Tonight: 12 h D′ soak.
  - Wed: G from its USB archive (verify against artifacts/evidence/board/g1-37564293/usb-inventory-and-hashes.txt), then C′, then A′ if needed. Final director table Wednesday evening.
  - Thu: U1, once its QB exists. Fri: U2.
- The G soak is dropped for this report. Missing cells stay "—".
6. Production LTO route (needed before Wednesday's table): the missing implicit LLVMgold path and the x86-64 bfd-plugins link suggest GNU ld may use fat-object native code. Show from Official build logs (final link argv, plugin load or LTO codegen markers) for 2–3 LTO packages which route production uses, and which route produced table 05's on/off deltas. No HQ wording until PM review.

7. Held:
- The 4-lane pilot. The U QBs come first; propose it again only if a QB fails or attribution is needed.
- ZT and the plugin packaging: static review only this week; no smoke boot until PM review.
No GitHub submission from the Native Server.