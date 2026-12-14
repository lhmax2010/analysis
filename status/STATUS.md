# Status

## 14 December 2026 · latest checkpoint

- **Delivered:** Director report. The release measurements stand. The PM accepted C′ 37992127's 4K follow-up, **12/12 hardware EOS** on one boot (2 h 6 min, median 630.286 s), no crash, reboot or OOM marker. This is not a full 12-hour qualification. [Verified results](../reports/director/2026-12-09/verified-results.md)
- **Rebuilds:** Official **38075781** and Custom **38075783** (CL 14427407) are the next attended board pair, in that order. Outline **38075830** and **38075837** (CL 14507546) are on hold with no flash plan. Both no-outline PERF bundles are retained on Native with operator-supplied SHA-256. [QB locations](../handover/03_sources_rpms_image.md#11-december-2026--cosmos-rebuilds) · [Board-day kit](../handover/13_board_day_2026-12-11.md)
- **U1:** Standard armv7l `Optflags` already contain `-mthumb` in both GCC and Clang build.conf. Clang adds `-Wa,-mimplicit-it=thumb`. U1 is limited to user-space packages proven to bypass those flags and still emit ARM. The old global patch is not the implementation. The operator returned the baseline: sampled Base code was mainly Thumb in both lanes, while tv-viewer and tvcontrol-notify-manager flipped from GCC Thumb to LLVM ARM. The PM accepted the installed U1 census: 75 packages, 111 ELF paths and 23,987,398 B estimated A32. The first five package-level Thumb measurements await PM approval. build.conf cannot be shelved. Any future build.conf change must be submitted by HQ. [In-image U1 table](../reports/director/2026-12-09/u1-options.md)
- **Other open items:** xz source investigation is on hold. LLVM 1.65 is source-bound and the historical project Optflags and compile argv remain unproven. [Source conclusion](../reports/director/2026-12-09/dec14b-receipt-xz-source.md) Basic versus strong SSP is the user's policy decision. Kernel AutoFDO **T0 output pending**. No board or Native tests were run in this workstation handoff.


## 0013e · overnight disk headroom

The native census measured 28.779 GiB across 27 allowlisted historical leaves. The operator requires published SHA-256 recovery proof before pruning either original RPM directory. Pinned historical dry-run/apply, active-lane follower, package reclaimer, post-run sweep and selective K4/K5 recovery are ready for PM review. Native recovery and remaining disk headroom await readback. [Commands and ledger](../comms/codex_to_claude/0013e_reply.md)

## 0013c · package command ready for review

PM approved B/C/E and the post-kernel roster on the 0013a pin. B/C/E is running per the operator. The revised package worker retains its tty, checks sudo and P4, and waits for RAM before admitting a lane. [Command 2 and PTY fixture](../comms/codex_to_claude/0013c_reply.md)

## 0013d · kernel continuation ready for review

RhOLRN K0 compiled. Config and uImage size matched Official. The old scheduler proof stopped the matrix. The continuation reuses K0 and builds K1–K5. [Command and fixtures](../comms/codex_to_claude/0013d_reply.md)

## 0013a/b · 26 November · commands ready for PM review

K0–K5 holds the kernel GBS lock. The merged B/C/E command reads the retained AVControl lanes, vendor EROFS readers and published 37777148 RPMs. Tier 2 has a private package lock, one low-priority worker and a Friday 09:30 CST stop. The installed A32 roster needs both a passing pilot receipt and the shared locks. The received pilot passed smoke and both T3 checks; T8 was N/A. Reader validation and overnight optimization measurements await operator readback. PM accepted 37777148/37777264 for the next board run. [Commands and gates](../comms/codex_to_claude/0013a_reply.md) · [Weekly data](../reports/weekly/2026-11-27/draft-data.md)


## 0012z · AVControl and EROFS

Pilot pin dd210fb requires the retained smoke and runs independently of image extraction. Kernel pin 5a692bc remains scheduled after the pilot. All four image headers advertise vendor ZLIB ID 4. G1 BTF and both kernel dispatch tables confirm it. Vendor SRPM provenance and four offline extractions are open. [Commands and evidence](../comms/codex_to_claude/0012z_reply.md)

## 0012w/x/y · native handoff

GCC USB verified; config packet verified with 34 symbol differences. OwlD9Q stopped at GBS spec export before compilation. The 0012y pin combines the 0012w retained-source spec fix with the K2/K3 perf-config switch. The failed EROFS inspection has a separate four-partition retry; native headers/census outstanding. New November 25 capture and gate receipts are pending. Local regressions passed, scripts published for Claude review. [EROFS and kernel commands](../comms/codex_to_claude/0012y_reply.md) · [New pair capture](../comms/codex_to_claude/0012x_reply.md) · [GBS diagnosis](../comms/codex_to_claude/0012w_reply.md)

## 0012v · G1 warm board and image tooling

GCC Home confirmed after one reboot and 10 signed workload trials. Warm median MemAvailable 1,088,000 KiB (C1 1,086,360). G1/C1 gzip medians 0.42/0.41 s, xz 0.83/0.93 s. Full G1 roster 2,343 rows. The upstream EROFS dev fix passed the two-filesystem byte fixture. The native kernel batch runs independently; next stages await completion and disk gates. Claude review pending. The local native pin awaits approved publication; raw download is currently blocked. [Weekly data](../reports/weekly/2026-11-27/draft-data.md) · [Review packet](../comms/codex_to_claude/0012v_reply.md)

## 0012u · GCC board reference

G1 Product, running kernel, USB pair, both slot prefixes and BTF match QB 37564293. G1 Text is 9,364,188 B. The two LLVM image-to-boot checks passed for all five fixed fields. G1 Data/BSS/init use that verified derivation. The original G1 boot line is unavailable. TV left on GCC at Home, SDB uid 5001. GCC perf config comparison awaits the native readback. Claude review pending. [HQ table and evidence](../comms/codex_to_claude/0012u_reply.md)

## 0012s/t · native launch and inventory

K0–K5 can run tonight using the completed source job. External-module ownership waits for the image scan. The private erofs-utils 1.9.4 build passed local 48-bit metabox content tests. Actual partition receipts, four debug inventories, GCC performance config/image values and AVControl pilot results await native readback. Submitted for Claude review. [Pinned commands, evidence and gates](../comms/codex_to_claude/0012t_reply.md)

## 0012r · Custom warm-boot measurements and native review

C1 returned the full kernel Memory line at 27.15 s and Home focus at 28.48 s. Against cold O1, kernel code changes by −248,768 B, boot rwdata by −1 KiB, BSS by +1 KiB and init by −8 KiB. The 178 installed package changes are release-only, including gzip, xz and their libraries. Three warm idle observations are archived. Native pin 3660bfe addresses the two-partition image, AVControl LTO receipts, matched debug ELF, replay diagnosis and disk census. The earlier image run ended with rc=1. Requalification and ELF measurements await native evidence and PM review. [Results and commands](../comms/codex_to_claude/0012r_reply.md)

## 0012q · AVControl pilot and C1 staging

AVControl baseline/default built with provisional .text delta −295,582 B. Both report NOT_DELIVERED. The package failed at the %install link. Wrapper fix cf4e0e9 passed the local four-stage RPM test and awaits review. Image job pm0012-image.6nhIbn was reported running. The matched QB file sizes and full Official boot Memory line are verified. C1 Custom verified by running ID and BTF. Three idle samples, both kernel partitions and five gzip/xz trials per tool returned. Same-boot early dmesg rolled over. Live kernel resource bytes changed by −248,768 code and −4,096 rodata. C1 rwdata/BSS split requires the same-boot console record or independent matched evidence. Native gate and replay readback is pinned at 684b7c0. [Evidence, Table A and launchers](../comms/codex_to_claude/0012q_reply.md)

## 0012o · O1 visit and native smoke

PM accepted the passing AVControl baseline smoke and cleanup of 19 lane roots. Pilot, image scan and kernel follow in that order. PC-to-TV connectivity recovered. The kit and target binary hashes match. Slot A is active and both kernel partitions match Official uImage. The same-boot early log reports 8,363 KiB of kernel code. After the 302.68-second Home idle window, O1 produced 0/5 trials. The SDK-owned executable passed its on-board hash check and the PERF kernel rejected its missing signature. The board remains on Official for PM review. [Visit status](../comms/codex_to_claude/0012o_reply.md)

## 0012p · Matched PERF kernel sizes

Official → Custom reduces uImage by 263,728 B, zImage by 104,472 B and RPM size by 184,748 B. The two QB-linked ELF tables await the native readback. The RPI Total uses an unknown measure. [Size tables and native collection](../comms/codex_to_claude/0012p_reply.md)

## 0012m–n · Wed-A, Step 5 and kernel outliner

Official GBS produced the verified A32 Step 5 benchmark. Wed-A M5knpj yielded no qualifying Thumb comparison. The foreground AVControl smoke and O1 run are ready for PM review at c56e4ab. Kernel pin 88c6d9e requires the passing native smoke and adds paired inline/size/board evidence. Which boot container is active and K0–K5 measurements await native and board readback. [Wed-A and board commands](../comms/codex_to_claude/0012m_reply.md) · [Kernel measurements](../comms/codex_to_claude/0012n_reply.md)

## 0012l · Official config candidate and K0 qualification

Native readback found the 156,327-byte perf config (2a316525…) in the matched devel RPM. It remains a same-build candidate. A qualified K0 needs identical config bytes, both published image sizes and section sizes from a verified ELF. The Thursday review pin is ce05cce. No new kernel build or board trace has been run. [PM handoff](../comms/codex_to_claude/0012l_reply.md)

## Official kernel evidence · 24 November

PM accepted O1. The matched USB boot images contain no embedded config. Both yield the same kernel with the O1 GNU build ID and LLD 22.1.8 banner. Qualification of the devel perf config requires the native RPM. The Thursday phase and final-link checks await review and GBS runs. [Evidence and native command](../comms/codex_to_claude/0012k_reply.md)

## Board visit O1 · 24 November

Confirmed Official QB 37736448 on KantSU2E through the Product file and actual BTF hashes. Collected the 2,342-row board roster, 61 target paths and the RAM/CMA map. The kernel exposes no /proc/config.gz. Cold boot confirmed. Three PSS and memory samples completed at one-minute intervals after five minutes at Home. The native Official roster, replay ID and ELF joins await readback. [O1 data](../comms/codex_to_claude/0012j_reply.md)

## Rounds 0012h/i • 24 November

Step 5 rev2 linked on Official 37736448, then failed during evidence collection on missing realpath. The fixed builder is at 9c65ec5; await Claude review and a new native BOARD_TOOLS receipt before board measurements. PM approved b048780 for tonight’s Wed-A and the operator reports starting it. Read pm12read first, then run image with the same WEDA path after exit. F6 and the GCC-family argv readback at 199f5b5 await review. Wed-night selection needs the returned image cause ledger. [Step 5](../comms/codex_to_claude/0012h_reply.md) · [Wed-A and Thursday gates](../comms/codex_to_claude/0012i_reply.md)

## Round 0012f/g • 24 November

Claude approved Step 5 rev2 in the foreground and Wed-A under screen at the existing pin. Wednesday's image scan follows Wed-A. The new review pin `b048780` covers actual driver configs and implicit IT, per-language optimization/LTO and ABI checks, plus Thursday's integrated six-lane kernel job. Await the Wed-A logs and Official image roster before publishing the Wed-night package list. Kernel matrix status is blocked on an authenticated effective Official perf config. No new native sizes, ABI or board results were received. [PM review response](../comms/codex_to_claude/0012g_reply.md) · [Kernel prerequisites and board protocol](../comms/codex_to_claude/0012f_reply.md)

## Round 0012c+d / 0012e • 24 November

- The r0011f transcript and benchmark retry are archived byte-for-byte. Jobs 1–7 completed. Job 8 had zero installed headers on GPT/EROFS; source-attribution and real-image ownership checks remain open. The replacement EROFS reader passed local tests at two offsets and rejected corrupt superblocks. The Step 5 dependency gate now requires glibc-devel-static from Base 1113.1. No native benchmark artifact returned. [Measurements and launchers](../comms/codex_to_claude/0012c_reply.md)
- Three retained spec resets have zero-fuzz patches. Seven pilot packages and two controls are scheduled. Native acceptance T1–T8, the complete Official QB 37736448 roster and per-cause bytes await evidence. Four pilot packages need matched source/build evidence before a package patch. The perf kernel trial and its external modules use separate GBS roots. Board checks follow when KantSU2E is available. Claude review of the new pin is pending. [Thumb testing and schedule](../comms/codex_to_claude/0012e_reply.md)

## Rounds 0012–0012b — 24 November 2026

- The board is unavailable. Step 5 hit an RPM source-staging error before producing the benchmark. The replacement spec passed local RPM staging and build. Native ARM ISA, library provenance and benchmark handoff await a rerun. The revised board-free overnight batch supersedes the original start guard. Both originals and the failure transcript are retained. [Replacement pin and command](../comms/codex_to_claude/0012b_reply.md)
- The development queue is staged for Claude review. It covers EXP-T1, paired TEXTREL image audits, Step 8, strict-link trial, archive consumer checks, four ABI checks and prospective R4/R5. R2, R6 and the R3 diagnostic wait for their recorded gates. Board soak and matched kernel runtime measurements remain open. [Fixtures, limits and launchers](../comms/codex_to_claude/0012_reply.md)
- The full Source1005 patch matches the retained Official OBS bytes and the Customized rev12 source manifest. The independent review prompt is archived. Direct SRPM payload verification awaits the board-free diagnostics. [Patch provenance and launcher](../comms/codex_to_claude/0012a_reply.md)

## Round 0011e — 24 November 2026

- Native chain `pm0011c-chain.AFkXQV` finished at 16:13:39 CST. GCC reference 37564293 and both matched USB bundles are verified in the returned transcript. The Base proof exited normally and reported `REVIEW_STATUS INCOMPLETE`. Missing LLVM SRPMs, an unrecognized platform filesystem and executed compiler provenance remain open. [Chain evidence](../artifacts/evidence/native-run-r0011c-chain-AFkXQV-20261124.txt)
- The uImage sizes equal the retained GBS replay; the zImage sizes differ by +40 B Official and −272 B Customized. Linked vmlinux section equivalence requires the matched-QB artifact. GCC vs LLVM kernel RPM figures remain internal pending the kernel source-identity comparison. Doc 02 rev4 remains the verbatim live export. [Kernel readback and attribution](../comms/codex_to_claude/0011e_reply.md#close-the-base-proof-and-verify-the-kernel-table)
- Board Step 5 can start now with Official QB 37736448. Alternate Official and Customized visits on the same KantSU2E, archive per-lane board RPM rosters and return combined measurements by lane. Start HQ overnight after Step 5 staging releases the shared lock. The diagnostics and board runbook await native execution. [Board-day runbook](../comms/codex_to_claude/0011e_reply.md#board-day-runbook)

## Round 0011d — 24 November 2026

- Doc 02 rev4 is the verbatim live Claude export. It records the source-matched QuickBuild pair and the verified Base change. Rev3 remains in the archive as a superseded repo-authored version. Claude owns live HQ wording. [Doc 02 rev4](../reports/weekly/2026-11-20/02_MLGO_Kernel_Comparison_rev4.md) [Reports index](../reports/README.md)
- The active native chain is `/home1/chengkai/vd-tree/workspace/temp/pm0011c-chain.AFkXQV`. At 16:00 CST, the operator reported GCC reference 37564293 downloading, with 308 MB received and growing. The earlier `pm0011c-chain.xhVzT6` stopped during setup after a raw GitHub SSL timeout for `perf-bundle.py.txt`. The archived rev2 executable change adds five verified download attempts. Use the exact run directory for status and result readback. [Chain rev2](../artifacts/evidence/native-cmd-r0011c-gcc-ref-usb-baseproof-rev2.sh) [Current reply](../comms/codex_to_claude/0011d_reply.md)
- The sequence is chain result review, board Step 5, overnight HQ, then Steps 9 and 8. The chain's per-job receipts and results are still pending.

## Round 0011c — 24 November 2026

- Step 2 passed. Official QB 37736448 published LLVM Base 20261113.1 and Customized QB 37736427 published 20261118.1. The published `build.conf@14452507` and supplied shelf/Base lists matched their pins. All 5,880 Product rows matched source version and pinned VCS. Doc 02 rev3 records the source-matched Base comparison. Model attribution and board metrics remain pending. [Step 2 transcript](../artifacts/evidence/native-run-r0011-step2-pair-gate-20261124.txt) [Doc 02 rev3](../reports/weekly/2026-11-20/02_MLGO_Kernel_Comparison_rev3.md)
- Claude accepted 0011a and 0011b and verified the scanner, overnight and weekend launcher pins. The operator started a serial native chain under `workspace/temp/pm0011c-chain.*` for GCC reference 37564293, both USB staging jobs and the MLGO Base proof. The unchanged script and its four pins were verified locally. Await the per-job results. [Archived chain](../artifacts/evidence/native-cmd-r0011c-gcc-ref-usb-baseproof.sh)
- After the chain, verify both USB manifests and run board Step 5. Then start the overnight HQ batch, followed by Steps 9 and 8 once the batch exits. The approved weekend evidence export can run independently. [Readback and run order](../comms/codex_to_claude/0011c_reply.md)


## Round 0011a

- Claude accepted the original 0011 pins. The Official capture was reported running. Run the read-only manifest lookup in parallel and wait for both capture identities before Step 2.
- Keep GCC reference capture and USB staging ahead of extended HQ scans. The new serial overnight wrapper runs GCC then LLVM then compare. Run four-lane Step 8 after the batch. New HQ pins await review.
- HQ totals now use matched pinned VCS and source versions. Stripped or FILE-symbol-missing LTO pairs remain in a separate count. Readback includes prelink markers and bytes/KiB. The weekend transcript and new scans are pending. [Run order and commands](../comms/codex_to_claude/0011a_reply.md)

## Round 0011

- The operator supplied new Official QB 37736448 and Customized QB 37736427. Step 1 launcher hash verified. Native capture, submitted lists and effective Product source results are pending. Keep MLGO attribution at Base swap.
- Use GCC no-prelink QB 37564293 for new HQ comparisons. The native captures and two ELF scans are staged. GCC 10.1 and LLVM 10.0 are different Base series, and Product snapshots are ten days apart. Attribute only source-qualified rows to the matched subset and retain the rest as separate observations.
- GCC reference config names an LLVM local repository. Future GCC builds require a dedicated empty local repository and the path guard. Historical gccL configuration use remains unproved.
- The PM reports all six weekend jobs finished. The 517-line combined transcript and remaining pages have not returned. [Runbook and review inputs](../comms/codex_to_claude/0011_reply.md)

## Round 0010f

- Claude accepted the 0010b–0010e commits and the pinned Step 8 and MLGO Base proof commands. Run the proof after both Step 1 captures. Doc 02 keeps Base-swap attribution until evidence supports a narrower claim.
- Use exp8 verbose, pairs and treatments in that order. Sizes is optional after heavy jobs. Doc 07 source attribution, Doc 04 rows 2–3 and the R2–R6 injection values stay pending those returns.
- Doc 05 row 18 is verified on PERF. Row 17 awaits a matching installed identity for mic-bootstrap. Retail coverage stays an internal evidence gap. [Approved run order and report gates](../comms/codex_to_claude/0010f_reply.md)

## Rounds 0010c–0010e

- Lane C uses the byte-verified native hook. Step 8 adds the independent D lane for seven A32 sources and reports all four A32 shares. Doc 04 rev2 is archived alongside Doc 02 rev2. WARN versus FINAL ELF parity awaits retained-RPM readback.
- The exp8 inventory provides 25 candidate sources and 153 variant records. Historical 22/151 membership, exact injection recipes and the four verbose-log argv readbacks remain open. Preserve the z901 experiment directories, local build logs and retained variant RPMs. [Step 8](../comms/codex_to_claude/0010c_reply.md) [Exp8 reply](../comms/codex_to_claude/0010e_reply.md)

## Round 0010b

- Claude accepted round 0010 at 18e939a, verified its launcher pins and kept Monday steps 1–10 in order. Round 0010f records Claude’s acceptance of these pins.
- The original 20 November archive still verifies. Doc 02 rev2 records Base-swap attribution and has its own manifest. A compact proof for the matched captures is staged. The native SRPM/digest comparison and board A/B are pending.
- Lane C has the recovered expanded 11 November hook. It includes the Thumb and hardening flags. R1–R7 remains gated by the exact 22-source roster. Preserve the z901 experimental directories and GBS logs. Step 8 checks the tvs-core alias against the pinned P4 spec.
- The retained A32 cohort has seven DWARF-supported -marm rows and five Bluetooth candidates without matching -marm evidence. Crosswalk samples are pinned for two GBS captures. The exact rank 1–211 readback and retail-roster evidence remain open. [Round 0010b reply](../comms/codex_to_claude/0010b_reply.md)

## Round 0010 and 0010a

- Saved the 20 November weekly report verbatim with all eight manifest checks passing. The weekly archive path is fixed by D-043.
- Full 609-row A32 ledger joined to the installed RPM headers. The scan gives 343.1 MiB. The retained top-40 readback differed in 14 rounded estimates. Ranks 41–211 and exact per-file rootfs coverage await the native packet. The installed roster disproves the build-host-only characterization of sys-tools for this PERF image.
- Doc 04 resolves to 24 exact installed source names, nine unmatched and one alias pending. Packaged-code A/B replay, separate per-option recipes and the four-package ABI static check are staged. Round 0010b recovered the historical expanded hook for lane C. No new GBS result was inferred.
- Capture both new QBs when published, check the fixed lists and build.conf, audit Official, retain rollback, then run the board and Thumb gates. The updated board runner uses a GBS-only benchmark build. [Reply and Monday commands](../comms/codex_to_claude/0010_reply.md)


## Round 0009

- Tizen GNU ld 2.43 default links the ABS32-in-`.text` fixture as a DSO and PIE with TEXTREL. Strict mode rejects both. HQ design is ready for review with the shipped-image baseline pending.
- The captured PERF 37654439 bundle is flat. The patched audit reads it directly and reports coverage gaps. The USB helper stages the operator's `updateSU2E/` layout and writes a per-file manifest. Old Official publication returned 404. Secure the matched pair and rollback before board day.
- Both replacement QB lanes use `@14452507`. The old pair's LTO-exclusion mismatch is the leading explanation for all positive user-space .text growth. Four packages account for 45 of 50 changed ELF rows and +1,379,302 bytes. The other five remain unattributed.
- The 1,884 `-marm` lines are from GCC SERET-UL. The 302 `-mthumb` lines are RPM environment traces. PERF mapping, exact config and argv truncation readback are staged. External module comparison has 60 .text changes across 44 owners and two identical rows, 62 comparable rows across 45 owners.
- EXP-T1 uses the identical Base Clang helper with a single option delta across three local GBS source pairs. Complete the PERF ISA gate and review native launchers before execution. [Round 0009 reply](../comms/codex_to_claude/0009_reply.md)

## Round 0008a

- Customized PERF, four kernel RPMs and 5,880 Product identities are archived on the native server. The relocation scan and retained-root GNU ld probe were pending at this checkpoint. Round 0009 resolves the linker probe and bundle layout.
- Four Base metadata checks and five input pins passed. The old GBS input pair normalizes to Base-only. The published Product build.conf hashes differ. The older Customized configuration retains LTO exclusions for four of the nine changed-.text packages. Both new submissions use `@14452507`.
- All nine published NEVRA, SRPM and P4 identities match. Treat historical .text differences as a mixed build.conf and Base A/B. The 115 packaged kernel modules include 105 changed hashes. A separate scan found 60 changed external-module .text rows. Detached BTF kind deltas are verified for GBS.
- Both Product build.conf files enable the GCC force-options RPM scriptlets. The identical Base OBS configs omit them. New GBS launchers require and probe a live Product URL. [Round 0008a readbacks](../comms/codex_to_claude/0008_reply.md#round-0008a-native-results)

## Retained round 0008 update

- The operator confirmed that the PERF image is uninstrumented and ASAN is part of the QB job name. Close the gate on operator evidence. Use the ten-ELF spot check as corroboration when the image is available.
- The HQ PIC design covers producer PIC, strict native shared/PIE link enforcement and a release ELF audit. The retained old matrix explicitly used `-z text`. The current image's relocation counts and native GNU linker default require native readback. [HQ draft](../hq/PIC_FatLTO_Dual_Path_Design.md) [Native launchers](../comms/codex_to_claude/0008_reply.md)

## Retained round 0007 update

- Friday's static MLGO report records 4,784 of 4,834 comparable user-space ELFs with identical .text. Fifty changes across nine packages remain subject to the exact two-repository source join. The packaged kernel BTF and kernel image sizes are recorded separately. Local and published kernels reproduce size trends and have different hashes. Board measurements remain pending. [Friday report](../reports/MLGO_Official_vs_Custom_20261120.md)
- Official QB 37627297 Product 20261117.2 returned HTTP 404 for its root, PERF and kernel RPM. Customized QB 37654439 needs the native availability check now. D-037 requires immediate retention after each necessary QB. D-038 retains ltoexp2 and submits both lanes simultaneously with only the Base URL changed. QB has no Product changelist selector. [Combined reply](../comms/codex_to_claude/0007_reply.md)
- The GBS probe shows GCC's generated wrapper appends Thumb, optimization and warning policy. Clang without the mode option produced A32. The 609 roster is stable, and 603 packaging origins remain unverified. Current QB/OBS wrapper activation, four package compile traces and the matched Thumb measurements remain open. [Origin ledger](../artifacts/ledger/thumb-producer-origin-20261119.md)
- Round 0007 native launchers passed local Python 3.10.12 fixture checks. Claude review, operator execution and actual native or board results are pending.

## Retained 19 November checkpoint


- Customized QB 37654439 finished on Base 20261118.1, paired against Official QB 37627297 on Base 20261113.1. The Product RPM identity comparison completed. The per-ELF section pass is running. [Fixed inputs](../comms/codex_to_claude/0005_reply.md#published-quickbuild-pair)
- KantSU2E is running Linux 6.12.60 built with Clang/LLD 22.1.8. The pending kernel shelf passed the source gate with both release advisors and the perf defconfig. The QB kernel log remains unavailable under REST 403. Both local GBS builds completed, verified both release advisors in local argv and recorded tool-owner hashes. QB runtime metrics remain whole-image A/B.
- Friday's MLGO report measures the kernel. User-space ELF identity is the control, with every unexplained byte difference listed.
- The historical 106 lacks a recovered original image, report and method. Use the forthcoming user scan to assemble the command-backed roster. Appendix A was withdrawn. The new HQ response is a draft.
- Native preflight verified byte-identical Base and shelf lists. Base 20261118.1 Clang RPM pins are complete for both arches at OBS rev12. The non-LLVM delta overlaps 177 of 2,342 installed identities by name/arch. The host replay stopped after source staging. The user confirmed the ELF exists and requires the GBS build environment. The first GBS attempt verified both configs and 24 source overlays, then hit a read-only spec. The foreground kernel resume completed both lanes without repeating P4.
- ARM/Thumb scan completed with 2,342 RPMs and zero scan errors. It recorded 609 ARM-predominant loadable ELFs; cause attribution and the GBS default probes are open. T5 is blocked by QuickBuild REST 403. PIC matrix 56/56, RPM screen 78/92 scanned and 14 incomplete. Compiler sample 80/81 Clang-marked ELFs. Argot client and TPK are committed cargo-tizen prebuilts. Producer is argo-tizen CI using cargo-tizen v0.6.7. CODEOWNERS is @AGENTIC/argo-tizen-maintainers; youngb.shin submitted the artifacts. The pinned readback shows armv7l, no explicit Thumb override, and both Rust target variants installed in CI. The effective target/triple still requires producer argv or equivalent provenance. T4 separates `.ko` files after the lone unclassified sample proved to be `emdev.ko`. T7 identified the shipped FatLTO hit as capi-base-common-devel-static tizen_error.c.o with three TLS_LE32 relocations. Its link consumers and four other TLS-only archives await the GBS probe.

- Friday MLGO uses the real QB image pair. The Product run found 2,289 differing RPMs, 50 identical and 3 unresolved. The kernel payload sizes are recorded. The packaged vmlinux has been identified as raw BTF (+124,625 B). BTF kind counts, local ELF .BTF and user-space section classification are pending. The two-root GBS run supplies secondary effective-argv evidence. Resolve the two full flash artifacts serially. Both internal Product directories and their parents timed out here. Exact flash URLs, artifact-to-board identity, recovery prompts, 4K clip/counter qualification and measurements remain pending. [Board-day checklist](../reports/KantSU2E_MLGO_Board_Day_0005.md)

[Round 0005 native evidence and launchers](../comms/codex_to_claude/0005_reply.md)

| Workstream | Evidence-backed state | Next gate |
|---|---|---|
| 10.0 image/compiler ledger | T-KSU2EJAKUC-0101-PERF-202611171009, 2,342 installed RPMs, 1,839 source strings | Payload, DWARF/source attribution, in-scope coverage and exact QB job export |
| gst-ffmpeg and AVControl | Scoped TV seek regression and AVControl static closure still valid | Repeated current-image and dynamic consumer acceptance |
| Customized MLGO | Booted Clang/LLD kernel and pinned 14427407 source evidence. Published arch pins complete, both advisors confirmed in local GBS argv | QB pair compared; BTF kind counts, local .BTF, and user-space section counts pending; actual GBS config diff and flash paths pending |
| 10.1 parallel | Scoped bootstrap, smoke and RPM layout passed | Production accelerator compatibility, bounded by D-018 |
| HQ PIC/ABI | Producer policy drafted, 56 synthetic outcomes retained, basic ARM classifier exercised | Qualify unclassified members, intended consumers and release checks |
| Thumb | User scan replaces dynsym working cohort. Original 106 origin unverified | Join actual build commands, argot target/ABI proof and paired sizes |
| 1 GB / memory | Memory ranges and normal-board top-20 VMA evidence recorded | 4K pool mapping, attended Method A pilot, paired measurements |
| Capacity | Last available /home1 239.68 GiB, older vd-tree size 348.73 GiB | Live native capture and confirmed concurrency bounds |

[Tracker](../artifacts/progress_tracker.csv) records scoped completions and current dependencies. Overall adaptation coverage and performance/memory acceptance remain unknown.

[Verified 229-line Round 0005 result](../artifacts/evidence/native-run-r0005-20261118.txt) records the full pins, Base pair counts, Makefile, argot packaging, relocation and compiler sample evidence.

The Thumb cause ledger reads the completed scanner CSVs under `results/`. The GBS pair uses its explicit cause ledger and the newly built RPMs. The path fix passed a local Python 3.10.12 layout fixture and awaits native review. [Round 0005](../comms/codex_to_claude/0005_reply.md#thumb-scan-layout-fix)

The Thumb cause run verified two argot prebuilts and left 607 unresolved. The packaging-origin table records four additional bundled vd_memps paths supported by the retained same-NEVRA spec. The GCC query failure under RPM stopped the first defaults probe. A non-fatal, reviewed-run GBS resume is staged behind the full section scan. Kernel flag totals alone leave the generated config and mixed-flag classification open. [Round 0006](../comms/codex_to_claude/0006_reply.md) [Thumb provenance ledger](../artifacts/ledger/thumb-producer-origin-20261119.md)

### Round 0011b

Official QB 37736448 and Customized QB 37736427 captures completed with 5,880 Product identities and four kernel RPMs each. Customized `tztv-kernel-perf` archive size is 184,748 B smaller. Published Base selector and Product VCS validation, GCC reference capture, board A/B and model-only attribution remain open. [Step 2 and native order](../comms/codex_to_claude/0011b_reply.md)

The verbose AVControl and tv-viewer builds show package source replacing platform flags and 26 / 549 observed Clang invocations without `-mthumb`. WARN/FINAL `.text` matches for the seven verified comparator ELFs. The 609-file A32 cohort now has exact bytes and measurement basis for ranks 1–211. The previous `NOT_RETURNED` state for those rows is resolved. The PERF vmlinux maps to A32 in both retained GBS lanes and the pilot's ISA/argv gate is satisfied. Exact config values are pending. [Flag origins](../artifacts/ledger/thumb-flag-origins-20261124.tsv) [Exact A32 ledger](../artifacts/thumb-repro/a32-exact-top211-20261124.tsv)

R1 historical forced-option variants have delivery evidence for four measured packages. R2–R6 remain gated pending exact path-level deltas and verified effective flags. The continuation and comparison launchers await Claude review. [Delivery ledger](../artifacts/ledger/r1-r7-delivery-20261124.tsv)

26 Nov · 0013f/0013g. qp4O4m evidence archived (e47544f2). Both product partitions verified. Platform, host pilot gates, CU recount and installed RELR proof await native correction readback. New Official static scan and KantSU2E acceptance runbook prepared. Board performance and compatibility await a matched Thumb QB. [0013f](../comms/codex_to_claude/0013f_reply.md) · [0013g](../comms/codex_to_claude/0013g_reply.md)

26 Nov · 0013i/h. dkyJ0S K0/K2 raw .text 8,564,600 / 9,859,176 B; K1/K3 GCC -moutline failure, K4/K5 ARM assembly rejection. Retained-first measurements, selective retry, special-inode validation and pilot readback prepared. Legacy p4fix_build has documented historical readers and no identified current build dependency. Census and PM/operator release pending. [0013i](../comms/codex_to_claude/0013i_reply.md) · [0013h](../comms/codex_to_claude/0013h_reply.md)

26 Nov · 0013jk/0013l. Native a0Pmc0 establishes finished K1/K3 perf images and ARGV PASS. HgSjf0 establishes all three platform extractions; E6 previously matched 374/4,793 ELFs. nkPaPY records 4,398 unknown-owner GAP rows. New static commands and the gated clean verification/shelve commands await PM review. Signed treatment QBs and USB/SDB readback remain open. See comms/codex_to_claude/0013jk_reply.md and 0013l_reply.md.

0013m/n · Retained K1/K3 static gate HOLD. Test-only build and shelf authorized against ef577b30; distinct flash gate remains HOLD. Official payload identity resolved (447 platform and 2 prd changes). Package worker start reported after capture. Full Thumb kernel diagnostics require native K4 keep-going enumeration before patching and patched K0/K4/K5 qualification. [0013m](../comms/codex_to_claude/0013m_reply.md) · [0013n](../comms/codex_to_claude/0013n_reply.md)

27 Nov · 0013s · jEMVH7 completed the GBS build. The first RPM post-check included the uImage trailer in the data CRC. A verify-only rerun at dad2b85 reuses the retained build. The two residual S11 instructions are conditional TPIDRURO reads (K1 119/119 and K3 165/165 reads). Await native verification receipts and S12 review on each eventual QB. PM approved the 0013r reader. [Commands](../comms/codex_to_claude/0013s_reply.md)

27 Nov · 0013t · jFI9ye received and archived. R7 ready for trial after the tier-2 worker fix; C7 accepted for shipped Official; AVControl has zero static importers in the full image scan. Board owner collection awaits matched Official visit. [Weekly data](../reports/weekly/2026-11-27/draft-data.md) · [Native runbook](../comms/codex_to_claude/0013t_reply.md)

### 0013u · Retained Official outlining build

BbbAhy issued the board PM_PASS receipt with S12 required per QB and verified the CRCs and payload length. It stopped before issuing a build receipt. The pinned verifier now inventories candidate trees and can qualify a cleaned tree with matching RPM zImage, K0 config, payload identity, K1 sizes and target argv. Await the new native receipt. [Command and validation](../comms/codex_to_claude/0013u_reply.md)

### 0013v · Official TEST-ONLY perf build verification

Y8W62v located the RPM-matched zImage and adjacent ELF in the perf packaging directory. Both files can now be verified independently of the effective-config location. The native build receipt awaits readback. [Pinned command, evidence and validation](../comms/codex_to_claude/0013v_reply.md)

### 0013x / 0013y · Thumb enumeration and outline QB gates

DsfXAe stopped at dependency resolution for secureboot-signer and vd-kernel-dtb-devel. The replacement enumerator traces the K4 config and checks its live providers before GBS. Native enumeration and assembly changes await that check. [K4 launcher](../comms/codex_to_claude/0013x_reply.md)

dMztOS exactly reproduced K1 on all four measured metrics and received PM acceptance by effect. The final TEST-ONLY CL 14507546 is self-contained. The seven-file source comparison awaits immutable Git/P4 readback. Both clone IDs and their pre-flash S12 results are outstanding. The 0013o pkg-worker review remains open. [Source check and paired S12 command](../comms/codex_to_claude/0013y_reply.md)

### 0013z · Official Product substitution and S12 retention deadline

0013y §2b is closed with seven of seven source hashes equal across 14427407, K1 and jEMVH7. The K4 Product expired before enumeration started. Official 37777148 supplies the two missing dependencies. PRV QB artifacts can expire within approximately 2–4 days. Retain both current S12 baselines now, then run S12 within one day of each new outline QB finishing. Native retention counts, enumeration and both S12 verdicts are outstanding. [Pinned launch commands](../comms/codex_to_claude/0013z_reply.md)

### 0013aa · Same-day kernel module comparisons and four-image board plan

Historical captures 37777148 and 37777264 each retained 130 verified RPMs. The operator submitted the four board images. stooH5 was running at the last operator readback.

| MLGO Base | 14427407 · no outline | 14507546 · outline |
|---|---:|---:|
| Official 20261113.1 | 37836579 | 37836693 |
| Custom 20261118.1 | 37836654 | 37836727 |

Retain each QB at publication. Both within-Base S12 comparisons gate board use. The board plan compares outline at fixed Base and compares Bases at fixed outline setting. Historical references provide separate reproducibility data. Native S12 and board results await readback. [0013aa review commands](../comms/codex_to_claude/0013aa_reply.md)

### 0013ab · S12 command 2 re-pinned

Retention at `4d71d0e` is approved. The paired command implements the PM criteria separately for Official and Custom. Local Python 3.10 checks passed. The paired command awaits PM review and the four native QB measurements. [Command 2](../comms/codex_to_claude/0013ab_reply.md)

### 27 Nov · 0013ad / 0013ac

HQ tables 04/05 had **zero measured rows this week**. The failed harness ran 41 jobs and returned process status zero. The canary-first replacement awaits PM review and native execution. Tables 06/07 refresh in progress on GCC 37564293 and Official 37777148. PQnb3T records 23 Clang-observed sources, three absent/no ELF, and one coverage gap among the 27 fixed packages. Official has 480 ARM-predominant paths and 177 module paths counted separately.

LTO native path implementation started. Phase 1 image audit pending. Phase 2 has a separate GBS-root fixture. Phase 3 depends on a proven package canary. Phase 4 needs selected-member maps for each TLS archive. The 27 Nov live report export at revision 16 and its original manifests are archived. [Worker evidence](../artifacts/evidence/native-run-r0013e-pkg-Nr2wmG-20261127.txt) · [Weekly backup](../reports/weekly/2026-11-27/README.md)

### 27 Nov · 0013ae · Thumb-2 perf kernel

stooH5 completed the compile inventory (10 errors, eight sites). Native 3rWNs0 materialized the four-file TEST patch and returned its hashes. The same missing-tool messages occur in K0, K1, jEMVH7 and stooH5. Matched K1 controls and K4/K5 builds await PM review and native execution. Weekly report revision 18 is archived. [Native commands and gates](../comms/codex_to_claude/0013ae_reply.md)

### 1 Dec · 0013af · Offline S12

S12 harness correction is in progress through PM review and native qualification. All four same-day QBs were retained (130 RPMs each); their Product URLs have expired. The original comparison failed while parsing the CL prefix in module vermagic. The replacement verifies retained inputs offline, reports kernel and module symbol evidence separately, and identifies size-direction fallback explicitly. Remade QBs await retention and S12 before board use. [Command and evidence](../comms/codex_to_claude/0013af_reply.md)

### 1 Dec · 0013ag · S12 remade inputs retained

Both pairs returned 130 retained RPMs per QB and zero fetches. The earlier pin passed the three decoder controls and then stopped at the VD vermagic parser. The exact-string fix passed local Python 3.10 tests. Historical Official and GCC PERF kernels both embed the mode label `perf`. Remade labels and pair verdicts await PM review and native execution. [Pinned command and evidence](../comms/codex_to_claude/0013ag_reply.md)

### 1 Dec · 0013ah · Four-image board entry approved

Official 37864535 → 37864724 and Custom 37864601 → 37864774 both have **S12 PASS_FALLBACK, PM-accepted**. BOARD_FLASH is approved for all four. The original tLfDLX receipt remains FAIL on relocations only. Each pair has the same seven supported PERF-wide types and an exact PREL31/helper increase (+5,651 and +5,187 respectively). The four-image runtime kit is ready for PM review; board measurements have not started in this round. [Decision, operator checklist and parser](../comms/codex_to_claude/0013ah_reply.md)

### 1 Dec · 0013ai · Official pair first

Board kit c023f95 approved for staging. A/B then C/D. Five independent cold boots, warm boots, memory/bench blocks and cold TV Viewer launches on every image. Side effects (module S13, each of five module cycles, suspend/resume and playback) ×1 on references / ×3 on candidates. One 24 h observation on B and D; matched reference soak on a new candidate failure. B/D helper-ranked modules are CIFS, cfg80211, ext4, USB audio and usbcore. Native R3XbCa found 6,980,354 differing A/K0 text bytes and 6,700,839 differing B/K1 text bytes (the dMztOS local twin gives the same result). Both lanes retain PM-accepted PASS_FALLBACK. Use each shipped .ko for S13. The approved collector, revised host parser and returned rankings are staged on the workstation; runtime measurements are pending. [Pinned comparison, rankings and scoped parser](../comms/codex_to_claude/0013ai_reply.md)

### 1 Dec · 0013aj · KantSU2E board run

Official A verified at Home on Product 20261130.2. A cold 5/5 qualified (112.312441, 115.156645, 113.611591, 116.644112, 113.457912 s). Latest failed-unit set and active zstd zram0 profile match A. No accepted warm trials yet. Cold series complete. A cold 5/5 accepted by PM. Warm redo 1 issued by audited SDB reboot; new boot ID 9d452e6f-585a-4c61-add3-4e25094795c6. Warm trials in progress. [Board instructions](../comms/claude_to_codex/0013aj_codex_run_board_test.md) · [Operator addendum](../comms/claude_to_codex/0013aj_operator_addendum.txt)

### 2 Dec · A warm visit

Official A QB 37864535 has five qualified cold timings and five qualified warm timings. All warm boots matched the four-unit reference and active zram profile. All 15 memory snapshots passed the technical gates. Warm 1–4 have an explicit operator no-input and unchanged-cabling receipt. Warm 5 lacks a separate contemporaneous operator receipt. All five bench blocks completed. The next operator action is one normal Back/Exit press for the TV Viewer cold-process precondition.

### 2 Dec · HDMI correction

A is on QB 37864535. The operator reported a previously connected HDMI device and its removal. The original A cold, warm and bench measurements are retained in their original cohort. Keep those with unknown cable history outside the HDMI-disconnected A–D comparison. First HDMI-disconnected A warm boot completed in 115.670038 s (n=1). All three samples focused TA_native-home, PID 467, with the same app roster and active zram. MemAvailable at 360/420/480 s was 1109848/1100056/1105060 KiB. The 361.71 s screenshot shows Smart Hub Home and No Signal; the Home service logged SOURCE_STATE_NO_SIGNAL. Hold these memory samples pending PM selection of the four-image Home protocol. The SDK account was restored to UID 5001.

### Final A–D comparison protocol

Final A–D baseline: HDMI disconnected, antenna unchanged, same USB port, no remote input during boot/idle, spontaneous TA_native-home and Home NO_SIGNAL. A warm 1/5 accepted at 115.670038 s; MemAvailable at 360, 420 and 480 s: 1,109,848 / 1,100,056 / 1,105,060 KiB. A cold 0/5 pending the first operator power cycle. B/C/D unmeasured. Original HDMI-connected cold 5/5 (median 113.61 s), previous TV Viewer warm and benchmark evidence are excluded from the baseline.

### A reference service failure · cold trial 4 attempt 1

On A cold trial 4 attempt 1, systemd reported five failed units. The additional unit smart-deadlock.service ran smart-deadlock-mgr.sh --init and exited 1. The kernel logged a successful smart_deadlock module initcall and /proc/modules listed it Live. The unit journal had no entries establishing why the script returned 1. The original clock, failed-unit set, module logs and screenshot are retained under boot c04d053c-75c4-44b0-bc15-1ee25bdb97ce. The three early kernel receipts for this attempt are retained under that boot's excluded-receipts directory.

### 0013ak · 2 Dec

Kernel reference check and live Product override ready for PM review. GCC/Official PIC coverage 4684/4684 and 4782/4782. Both have 1 TEXTREL ELF, 26 RO/executable relocations and 0 local-exec TLS DSOs. The 42 original PARTs remain outstanding for the separate HQ 06/07 exports. Phase 1 PM accepted. Both images have 26 RX R_ARM_RELATIVE sites in bt-service alone and zero local-exec TLS DSOs. IE/TPOFF families and per-path counts agree. Object attribution awaits native linker evidence. Phase 2 FatLTO fixture next.

### HDMI-out board progress

Official A 37864535, HDMI disconnected. Cold 5/5, median 113.372 s. Warm 5/5. Idle observations at 360/420/480 s: 5/5/5 of 5 each. Gzip/xz/file I/O/syscall/pipe trials: 5/5/5/5/5 of 5 each. B/C/D unmeasured. App launch preparation: Home focused (PID 468), TV Viewer resident (PID 358); normal application exit required. Board SDK uid 5001 restored.

### 0013al / 0013am · Overnight A handoff

A at Home, root off (UID 5001). Six cold-process launch attempts excluded due to earlier AMD prelaunch. Hardware 4K decode to EOS confirmed; video drop measurement open. S13 lacks module section bases. No physical work overnight. Both native transcripts verified. HQ06/07 rev3 and Phase 2 matrix decoded. GNU native and GCC-driver ABS32-in-text accepted by default for both output types and rejected by strict policy. Pkg and fixture pin 8837c21 awaiting PM review. No A32_RECEIPT received. [Evidence, tables and morning queue](../comms/codex_to_claude/0013am_reply.md)

### 0013an · Board A and native linker readback

A completed 5 dedicated L1 boots (0 eligible). L2 first five median 1.412 s. DVDE to video EOS 630.361 s; playback CPU 18.36%. Drops unavailable. A at Home; SDB UID 5001. No B–D board trials. PM accepted jIM2Eg A32. Retained receipt and K4/K5 plus both LLVMgold/BFD routes pinned at 25b2648. Package canary receipt, vendor S13 source guard, lld PIE relocation mechanism and corrected HQ owner joins requested from native. Readback pin 9aa13a4. [Evidence and commands](../comms/codex_to_claude/0013an_reply.md)

### 0013ao · Native readback and board A

PM confirmed both LLVMgold inspections stopped on the unowned BFD plugin. The new fixture and independent PIE readback await PM review. The source-RPM canary gate is ready. S13 is closed across A–D. A32 receipt passed. K4/K5 await native results. HQ 06/07 rev5 are ready for content review. The OBS copy/install step and the lld PIE mechanism await evidence from the retained root. [Review packet](../comms/codex_to_claude/0013ao_reply.md)

### 0013ap · 3 December

The 104-package plan stopped before GBS because the Official SRPM was unavailable. The new canary verifies pinned P4 and shelf metadata before GBS. K4 failed on the Thumb return prototype. K5 did not run. Both require the corrected six-object preflight and a fresh A32 receipt. The measured lld PIE outputs show writable copy relocations, and clang-accel owns the install step for the BFD plugin symlink. Phase 3 waits for PKG_CANARY PASS. A awaits the operator, and B remains unmeasured. [Consolidated packet](../comms/codex_to_claude/0013ap_reply.md)

### 0013aq · 3 December

PM approved b138ce6/4836670 for builds and measurements. Board flash remains on hold. The register lifetime and upstream fast tail were checked; K4 interworking, boundary-exclusive-monitor semantics, trace/uaccess state and measured native results are pending. [Review](../comms/codex_to_claude/0013aq_reply.md)

### 0013ar · 3 December

FiPrSQ stopped before object compilation (0/6). The new pin uses perf-scoped Kbuild commands. The unversioned libir duplicate accounts for 60,570 regular-file bytes in Official. Native receipt, K4/K5, terminal 1 fixture and canary remain open. [Re-pinned command and evidence](../comms/codex_to_claude/0013ar_reply.md)

### 0013as · 3 December

t91RYR passed the three A32 object checks and stopped at the K4 KASAN rule (3/6). ZynOHK delivered -Os on 134/134 package driver calls and 77/77 Clang CU records. Five GCC C records triggered the old gate. L9iaOT returned 168 cells and six default-TEXTREL/strict-reject pairs. GCC libir imports the loader guard; the full-image hardening comparison awaits native evidence. The new kernel and package pins await PM review. [Commands and matrix](../comms/codex_to_claude/0013as_reply.md)

### 0013at · 3 December

2nlPFS linked byte-identical bundled SQLite. Across 77 Clang CUs the optimization treatment reduced four ELFs’ combined .text by 263,168 B (15.51%). The worker receipt, ABI review and board results remain separate gates. On 4,790 GCC/Official matched paths, 596 lost a visible stack-fail reference, 28 lost RELRO, two lost immediate binding and 34 lost fortified imports. Per-package causal attribution awaits matched build evidence and the controlled compile. [PM review, pinned commands and native measurements](../comms/codex_to_claude/0013at_reply.md)

**0013at readback.** PGkEE0 issued PKG_CANARY PASS. Webserver .text fell 263,168 B (15.51%) and files fell 432,084 B. Phase 3’s canary prerequisite is satisfied; ABI and runtime remain open. The roster stopped before building Vulkan on one of 714 source entries. A UTF-8 BOM accounted for all three mismatched bytes. The new worker pin 0a0b30b suppresses the P4 export BOM and awaits native validation. [Evidence and replacement command](../comms/codex_to_claude/0013at_reply.md)

### 0013au · 3 December

XT5X6I passed 6/6 prebuilds and the fresh A32 control. K4 and K5 built successfully. Against K1 they reduced .text by 2,516,060 and 2,671,716 B. K5 failed static S1. PM approval is for size measurement only. The Official Clang replay showed basic versus strong selection at function level. The real server.c grew 88 B at -O0 and 168 B at -Os. Image-wide recovery and cost remain open. The P4 fallback and TEST-ONLY Phase 3 package commands are ready for review. [Receipts, tables, limits and pins](../comms/codex_to_claude/0013au_reply.md)

### 0013av · 4 December · Friday handoff

PM accepted six prebuild objects, fresh A32 receipt and the size matrix. K5 closes as a measured negative. K4 stays build-only pending linked caller/entry/fault-table review and a separately approved board test. The archived Custom pair both use Base 20261118.1. PM assigned Official dependency QB 37936861 to the serial Phase 3 → loss SSP pairs → roster sequence; the new product publication receipt is pending. PGkEE0 passed its webserver canary then stopped at the Vulkan BOM. NakXG0 stopped before Phase 3 built. Neither SSP stratum has a qualified result. A’s timed baseline is complete, attended items are open, and the SDB daemon listed no device when checked. [Weekly results](../reports/weekly/2026-12-04/verified-results.md) · [Native order, K4 and director schedule](../comms/codex_to_claude/0013av_reply.md)

### 4 December · 0013aw

PM accepted the 830bfa4 table. Three SSP builds cost +30,440 B across 97 package ELFs. All four of six qualified loss draws regained the stack-fail reference. PAM and libgrpc are pending. Phase 3 stopped before build on a utf8 staging difference. The Phase 3-first retry, followed by the two missing pairs and original roster, is pinned for PM review. Board B awaits SDB and five full archive receipts. The Wednesday comparison keeps outstanding board and partition values open. [Review packet](../comms/codex_to_claude/0013aw_reply.md) · [Director table](../reports/director/2026-12-09/verified-results.md)

### 4 December · 0013ax

PM accepted four recovered SSP loss draws and the three measured package deltas. Phase 3 reached source equivalence and stopped at spec instrumentation. PAM stopped at binary qualification. libgrpc passed P4 and stopped at Source0 qualification. Revised attended queue and proofs await PM review. SDB listed zero devices. [Review and command](../comms/codex_to_claude/0013ax_reply.md) · [Wednesday table](../reports/director/2026-12-09/verified-results.md)

### 4 December · 0013ay

Phase 3 failed at the CMake probe link on a literal wrapper argument. PAM 1.18 passed the exact-pair strip regression. The original-spec control, conditional Phase 3, PAM pair and estimator await PM approval. Four measured loss draws recovered and two remain pending. libgrpc and roster are held. SDB listed zero devices and all five archive receipts remain outstanding. [Review and command](../comms/codex_to_claude/0013ay_reply.md)
