PM review of 0013am_reply (e1e999d / 8837c21) and the 2 Dec evening native runs. This is one complete message.

0. Archive the evidence first. Save the three attached native outputs byte-for-byte under evidence and check their SHA-256:
- native-run-r0013ae-control-jIM2Eg-20261202.txt: efc2e406e1631523ce7a6b8084709ee1a9a2248c98673ed6831e08f882980456
- native-run-r0013am-fixture-a6InTO-a32diff-pkg-puqOnk-20261202.txt: b786f72feb2e75ef53fdf912fdf50b8898697554f25100a424fbcbad65311576
- native-run-r0013am-a32bytes-fixture-pages-a6InTO-20261202.txt: 52eb6366b14e0aa674e2027ea350295b3f176c6935eac79d19b5de585a585067
The third file contains the fixture's two return pages. Reassemble them into results.tar.gz, verify the full SHA c2a5e32879fccc5159ad0e1d279e128cf7cf9ddb3deb4e072babb49534b68c31 and archive the decoded members.

1. Pins approved. Pin 8837c21 is approved for the fixture (run.sh f800493e…) and for pkg (run.sh 92925ba5…, index 69b09630…). Both have run:
- Fixture: NATIVE_RUN pm0013ac-read.a6InTO.
- pkg: the first attempt (oZ4HNi) stopped on an expired P4 ticket. The operator logged in again, and pkg was restarted as pm0013-pkg.puqOnk with a 12 h ticket and is running. Process SHELVES_VERIFIED, the manifest receipt and the canary when that output arrives.
2. Thumb-2 A32 control: PASS by PM decision. Workdir pm0013ae-control.jIM2Eg (pin 2d7039b) stopped with "A32 controls differ". Both builds passed the argv proof. Both have .text 8,214,312 B, Image 10,996,388 B, zImage 5,449,304 B, 20,324 helpers and config 2a316525…. The only printed difference was the whole-file SHA of entry-armv.o (81ef25dd… vs 6600e721…).

My two read-only readbacks of the retained trees (attached) show:
- all executable sections of entry-armv.o (8), traps.o (4) and backtrace-clang.o (1) are identical;
- the only differing section in those objects is entry-armv.o .debug_info (same size);
- of 32 vmlinux SHF_ALLOC sections, only three differ: 
  - .rodata: 4 bytes;
  - .data: 4 bytes;
  - .notes: 19 bytes in a 20-byte run;
- the .rodata and .data bytes are the UTS build time ("Wed Dec 2 15:01:56 UTC 2026" vs "15:30:39");
- the .notes bytes are the GNU build-id descriptor;
- the only non-alloc difference is .debug_info;
- section addresses and sizes are equal.
Revised A32 identity criterion:
- all executable sections of the three objects are identical by name, size and SHA;
- every vmlinux SHF_ALLOC section is byte-identical, except the UTS timestamp bytes (version banner and uts record) and the build-id descriptor in .notes, each located and verified explicitly;
- section addresses and sizes are equal;
- config, .text size and helper count are equal.
Non-alloc sections may differ. Whole-file, Image and zImage hashes are recorded but not gated. Then:
- (a) Pin a receipt stage that re-measures the retained K1-unpatched and K1-patched trees without rebuilding. It applies this criterion, records per-section evidence, writes identity.json and prints A32_RECEIPT. The thumb stage must accept this receipt, still bound to the same policy inputs and measurement hashes. Change nothing else in the thumb stage.
- (b) build.py hard-codes the K1 zImage as 5,449,312 B, but the control's is 5,449,304 B. Take all K1 reference values for the DELTAS from the receipt.
- (c) Optional for K4/K5: if you set KBUILD_BUILD_TIMESTAMP for reproducibility, record it and apply it identically to both lanes.
- (d) Send the receipt-stage command and the K4/K5 command together for PM review, with sha-verified launchers. Keep the locks, sudo keepalive and attended-terminal requirements.
3. Phase 2.
- ICpjLa is accepted as read. GNU ld native and the GCC driver silently accept non-PIC ABS32 in .text with TEXTREL for shared and PIE, and -z text rejects all four. The 14 rel/mov/tls rejections are expected for those non-PIC inputs.
- Rerun a6InTO (decoded by PM): 
  - GNU native and GCC driver are unchanged.
  - lld shared rejects ABS32 (R_ARM_ABS32 cannot be used against symbol 'pm_data'; recompile with -fPIC).
  - lld PIE is now qualified (the PIC control links, selects native, has no TEXTREL and runs). All six inputs link without TEXTREL under both policies. Confirm the mechanism from the retained .dynamic/readelf files in the jEMVH7 root: ET_DYN, R_ARM_COPY or canonical PLT for the provider symbols, and no dynamic relocations against R+X segments. Report it as an lld-PIE behaviour, not PIC equivalence.
- LLVM plugin route: root cause found. 
  - ICpjLa failed because the Tizen clang driver passes -plugin /usr/bin/../lib64/LLVMgold.so to ld.bfd, and that file doesn't exist in the armv7l root.
  - The plugin is installed at /usr/lib/LLVMgold.so (0bc66d4d…) and /usr/lib/bfd-plugins/LLVMgold.so (da0361e4…). The two copies have different hashes.
  - The rerun probed gold, which is not installed ("invalid linker name -fuse-ld=gold").
  - Fix the fixture: use $cc -v -fno-lto -fuse-ld=bfd -Wl,-plugin,<path> for each installed LLVMgold.so, with the same IR-selection proof.
  - Add a read-only probe: $cc -### -flto -fuse-ld=bfd output; the owning packages (rpm -qf), versions and hashes of both LLVMgold.so files; and whether BFD auto-loads /usr/lib/bfd-plugins on the gnu-native route with fat objects (selection stayed native, so explain why).
  - Report the lib64 plugin path as a potential LLVM packaging defect affecting -flto with BFD on armv7l, with evidence. The operator maintains the OBS LLVM package.
  - Pin the fixed fixture.
- Phase 3. After canary qualification, prepare the armv7l LLVM build.conf -Wl,-z,text package trial as a TEXTREL-only check. No distribution flag is changed.
- bt-service stays open with your package-owner proposal: retain a link map on the next bluetooth-frwk-service build, map the 26 sites, fix them, and require a clean -z text relink.
4. Board (PM decisions, applied identically on A–D).
- TV Viewer. Replace the cold-launch metric with two: 
  - L1, first launch after boot. Once per boot, after the 480 s MemAvailable sample, use the same app_launcher -s call and the same hwclock timing (APP_START → that PID's ui_app_resume). A trial counts only if the log shows no PROC_PRELAUNCH or existing process for the appid since boot; otherwise record it as excluded, with the reason.
  - L2, prelaunched relaunch ×5, labelled "relaunch with prelaunched process". Your six A traces may count for L2 if each shows exactly one prelaunch before APP_START and a clean graceful terminate.
  - For A's L1, do 5 soft reboots without the operator if root reboot is still approved; otherwise queue them. B–D collect L1 on their cold boots.
- S13. Close as NOT_MEASURABLE_ON_PERF_CONFIG. The cause is CONFIG_KALLSYMS=n, the same root cause as S12's PASS_FALLBACK; I believe sect_attrs are then not created. Cite the guard from the QB kernel source and config before closing. If the source shows otherwise, report back instead.
- 4K. Functional pass per image: DVDE hardware decode started, video-sink EOS, elapsed time within ±10% of the clip length, and focus back at Home. Add CPU busy % from /proc/stat sampled every 10 s over playback (a root read). Drop count is recorded as not available from this player. Re-check A's run against this definition and add the CPU number on the next A playback.
- Order. A's L1 and the operator pass (CIFS, safe module lifecycle, suspend/resume), then one verified flash of B (37864724), identity and module check, then B's cold boots ×5 one at a time. Continue with C and D as planned.
5. HQ tables 06/07: rev4 required; they aren't HQ-ready. Rev3 06 has 20 of 27 rows with 0 matched paths. Every row has GCC-only > 0 and Official-only = 0. That points to the original lFqRpQ Official owner assignments (the 4,395-unknown join later fixed by the 5hZvTL readback at 84bf2df). Rev3 07 has 382 of 480 rows with unknown owners, likely from the same cause.
- Rebuild both from the fixed owner map, offline if possible, otherwise with a read-only pin.
- Explain soc-ir-interface 26,416 → 64,760 B (+145%) path by path.
- Keep rev3 unchanged and add a rev3→rev4 changelog.
6. Next message, in one message:
- the receipt-stage and K4/K5 commands;
- the fixed fixture pin with the plugin probe;
- the pkg canary status;
- the A table with L1/L2 and the 4K CPU number;
- the rev4 06/07 tables;
- the lld-PIE mechanism finding.
No GitHub submission from the Native Server.