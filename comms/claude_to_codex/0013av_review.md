PM review of 0013au (2c6db58 / 651b1a5 / aadec89), new QBs, and the plan for the director report. One message.

0. Archive the attachment native-run-r0013au-status-impact-phase3stop-20261203.txt, SHA-256 3e4b0cc8485b9b6d3bd372e06bdf74d2c457e524786ad90166eaf08b530a7e3a. It contains:
- the latest roster status: PGkEE0 at 0fa938a, PKG_CANARY PASS org.tizen.webserver -263168 -432084, then PKG_STOP SOURCE_EQUIV_REQUIRED vulkan-validation-layers from the BOM. The roster at 0a0b30b has not run yet.
- the impact.py draw: 6 loss and 6 other samples, all pending, 0 of 6 qualified per stratum;
- the Phase 3 trial (NakXG0) stopping before build with PKG_STOP NEED new LLVM Official QB product URL, plus its TABLES packet 2aca52a8… (1 part).
1. Kernel.
- Accepted: the compile gate c03aaa4c…, the fresh A32 receipt 27cab648…, and the K4/K5 sizes against K1 and K0.
- K5 is closed for this round. S1 failed (119 reachable helpers, 64 undecoded), and its zImage is 100,344 B larger than K4's. Record it as a measured negative result.
- K4 is the Thumb-2 candidate. The return-path disassembly is accepted: IRQs masked, strex on both paths, rfeia fast path, ARM-boundary LDM^. Still open before any board decision: 
  - (a) proof of the linked do_stackoverflow caller;
  - (b) per-call-site BLX or veneer evidence for asm_store_regs_values from the K4 vmlinux;
  - (c) the S1 and S4 REVIEW items resolved or explained;
  - (d) the stack-extension board test plan, covering fast path, boundary path and IRQ-stack switch, with no deliberate panic and within the board rules.
  Submit (a)–(d) together for PM review.
2. Hardening. The weak-vs-strong mechanism is accepted (server.c: 2→3 checks and +88 B at -O0; 2→5 and +168 B at -Os). Agreed: no image-wide recovery count or cost until matched pairs exist. The RELRO, BIND_NOW and FORTIFY attribution stays open until final link argv is available.

3. New QBs (3–4 Dec), same base CL and shelve CL as before. Record them:
- PRODUCT_URL = http://repos.vd.sec.samsung.net/priv/168.219.236.32:81/PRV/builds/b062/19529062/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261203.4/.
- Verify through product.py that 37936861 is an LLVM Official product on base 20261113.1, and record its identity alongside 37864535.
- The new QBs serve only as Native Server dependency sources. The board keeps the archived images of 37864535/724/601/774.
- The Custom QBs use base 20261118.1. State whether the original Custom QBs (37864601/774) used the same base, so the Custom comparisons stay like-for-like.
4. Approved native order, one terminal, with PRODUCT_URL exported as above. Each job needs the package lock, so they run one after another:
1. Phase 3 on bluetooth-frwk-service: 651b1a5, index dee79eec…;
2. SSP pairs via the same launcher with PM13_SSP_PACKAGE, run sequentially: coreutils, pam-modules-extra, app-context-mgr-parser, nnstreamer-misc, libgrpc (the loss-stratum draws). The published build.conf stays untouched;
3. the roster at 0a0b30b (index d0a2787b…), overnight.
The legacy P4 fallback (aadec89, index 6bbfc173…) is used only if the roster rejects p4 print -B 0. After the pairs complete, rerun impact.py (051a595b…) to produce the estimate. Run the "other" stratum's pairs next if time allows.

5. Director report on Thursday 10 Dec: LLVM optimization vs the GCC image. Deliver one verified results table by Wednesday 9 Dec.
- Board images (all from archived copies, each SHA-256-verified before flashing): 
  - G = GCC reference image. The operator confirms which: preferably QB 37564293, the HQ-table GCC build, otherwise the GCC daily build nearest base 20261113.1. Record its identity.
  - A 37864535 Official; B 37864724 Official+OPT; C 37864601 Custom; D 37864774 Custom+OPT.
- Identical protocol on every image (the frozen A protocol: HDMI out, natural Home, same port and antenna, no remote input): 
  - cold and warm boot ×5 (systemd FinishTimestamp);
  - MemAvailable at 360/420/480 s;
  - gzip/xz/file_io/syscall_s/pipe_s ×5 on /root/zeros16m;
  - TV Viewer L2 ×5 (L1 recorded N/A if prelaunched);
  - 4K playback functional pass plus CPU busy %;
  - the failed-unit set per boot.
  Run the soaks on G and on the better of B/D. Report medians and IQR, and flag any metric where the IQR overlaps the difference.
- Schedule: Fri A in-person items plus B; Mon B/C; Tue D plus G; Wed soaks and reruns. The operator does only physical steps. Same board rules: no forced module removal, no deliberate panic, root only for approved actions.
- Static GCC-vs-LLVM comparison, from retained extracts with no board needed: 
  - image and partition sizes;
  - kernel .text/Image/zImage for G vs A/B, plus K4 as "measured, board pending";
  - per-package .text totals (HQ 06/07 rev5) with the Thumb→A32, webserver -O0 / GCC SQLite and libir-duplicate notes;
  - the N5 webserver -Os package result;
  - LTO non-PIC Phase 2/3;
  - the hardening parity table (stack protector, RELRO, BIND_NOW, FORTIFY) with the build.conf line-210 cause and the impact estimate if the SSP pairs complete.
- Wednesday deliverable: one table, metric by image (G, A, B, C, D), with the LLVM-vs-GCC delta, evidence link and status (verified / provisional / open). No narrative.
6. Weekly report (due today, Fri 4 Dec). Send the current verified-results table now, in the same row format as item 5, covering:
- LTO non-PIC / Phase 2–3;
- the N5 result;
- K4/K5;
- the hardening finding;
- HQ 06/07 rev5 notes;
- the A board baseline.
Each row needs an evidence link and an open/closed status.

No GitHub submission from the Native Server.