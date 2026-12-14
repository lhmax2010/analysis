# Director report draft · Wednesday 9 December

## Benchmark summary

The archived no-outline LLVM kernels are smaller than GCC reference G 37564293. The uncompressed kernel payload is 869,640 bytes smaller for Official A (−7.1%) and 1,133,368 bytes smaller for Custom C (−9.3%). The corresponding compressed kernel files are 337,744 bytes (−6.0%) and 442,224 bytes (−7.8%) smaller. These are archive-size comparisons on the identified QBs. The separate 57-ELF static cohort reports a 3.53% reduction in package .text across 22 matched packages, using Official comparator 37777148. [Verified results](verified-results.md)

The Wednesday fixed-protocol series is separate from historical Official A 37864535, which had a 113.372 s cold-boot median, natural-Home memory readings and 4K EOS at 630.361 s. D′ boot, memory and benchmark measurements remain valid observations. [Verified results](verified-results.md)

**Fixed-Home memory.** A′ had 11,724, 8,708 and 13,880 KiB more MemAvailable than G at 360, 420 and 480 s, respectively. Both images had qse-daemon and mbr-daemon failures on all five cold boots. The PM groups these failures under the shared 20261113.1 product/service baseline (distinct from G’s GCC build Base 20260919.1), so the comparison uses raw values. G’s separate svc_db_backup failure occurred on the flash boot and did not repeat on the five cold trials. C′ had 17,628 (+1.7%), 12,436 (+1.2%) and 17,568 KiB (+1.7%) more than G at the same timepoints. Comparisons with B, C′ or D′ span different product bases and service sets. [Qualified memory comparison](../../../artifacts/evidence/board/0013bh/37564293/g-qualified-memory-comparison.json)

**Boot.** A′ median 114.624 s (IQR 0.209 s) and G median 114.924 s (IQR 1.236 s), each over five qualified cold boots. No measurable difference in these five-boot cohorts. The observed 0.300 s difference is within G’s IQR. [Comparison review](../../../artifacts/evidence/board/0013bh/a-prime-g-pm-comparison-review.json)

**xz regression to investigate.** A′ measured 0.92, 0.91, 0.91, 0.92 and 0.90 s. G measured 0.82, 0.81, 0.83, 0.83 and 0.83 s. The median gap of 0.08 s (+9.6%) exceeds both 0.02 s ranges. Each IQR was 0.01 s. G met the independent NO_SIGNAL check and A′ did not have a matching receipt. C′’s independently NO_SIGNAL-qualified follow-up is listed below. [Comparison review](../../../artifacts/evidence/board/0013bh/a-prime-g-pm-comparison-review.json)

**C′ vs G.** Both standard series independently confirmed Home NO_SIGNAL. C′ had a lower gzip median (0.41 vs 0.43 s), matched G on file I/O (0.38 s), and had higher medians on 1-byte reads (1.06 vs 0.98 s) and the 1-byte pipe (2.63 vs 2.54 s). The latter two differences are smaller than the larger per-test IQR. The extra xz measurements reproduced the standard C′ median of 0.92 s, 10.8% slower than G. That supports investigating a compiler contribution, not attributing the gap to the compiler. Product bases and service sets differ. [C′ and G results](verified-results.md)

**4K CPU not comparable.** A′ measured 15.94% and G 25.31%, using identical whole-board counter arithmetic and 60 complete interior intervals of approximately 10 s. Both started from Home, and the player was foreground in all 61 retained samples on each. TV Viewer was seen earlier on both boots. A′ returned to TV Viewer and G to Home. The captures do not establish the background activity during playback, so no CPU gain is claimed. Both functional EOS passes stand. [Comparison review](../../../artifacts/evidence/board/0013bh/a-prime-g-pm-comparison-review.json)

C′ also reached functional hardware EOS and reported 19.17% CPU busy over the same 60-interval window. The player was no longer running when queried, and TV Viewer held focus after playback. Treat the CPU percentage as descriptive because background activity was not instrumented. [C′ playback evidence](../../../artifacts/evidence/board/0013bh/37992127/c-prime-completed-summary.json)

<!-- Wednesday verified board receipts -->

**A′ 37992109** recorded 114.624 s median cold boot, fixed-Home MemAvailable of 1,066,596/1,062,808/1,068,000 KiB at 360/420/480 s, gzip/xz/file I/O/syscall/pipe medians of 0.41/0.91/0.36/1.00/2.55 s (standalone, NO_SIGNAL unverified), 4K PASS at 630.270 s to EOS. [A′ evidence](../../../artifacts/evidence/board/0013bh/37992109/series.json)

**G 37564293** recorded 114.924 s median cold boot, fixed-Home MemAvailable of 1,054,872/1,054,100/1,054,120 KiB at 360/420/480 s, gzip/xz/file I/O/syscall/pipe medians of 0.43/0.83/0.38/0.98/2.54 s, 4K PASS at 630.244 s to EOS. [G evidence](../../../artifacts/evidence/board/0013bh/37564293/series.json)

**C′ 37992127** recorded 114.611 s median cold boot, fixed-Home MemAvailable of 1,072,500/1,066,536/1,071,688 KiB at 360/420/480 s, gzip/xz/file I/O/syscall/pipe medians of 0.41/0.92/0.38/1.06/2.63 s, five additional NO_SIGNAL-qualified xz runs of 0.91, 0.92, 0.93, 0.92, 0.92 s (median 0.92 s, range 0.02 s, IQR 0.00 s), 4K PASS at 630.270 s to EOS. C′ was 0.09 s slower than G in the extra series. This strengthens the case for investigating a compiler contribution, but different product bases and service sets prevent attribution. [C′ evidence](../../../artifacts/evidence/board/0013bh/37992127/series.json)

## Open items

**xz regression.** A′ +9.6% and C′ +10.8% against G. The source lookup is on hold with a conclusion. The shipped LLVM xz 5.8.1-1.65 spec uses `%{optflags}` plus `-fPIC`. The recorded GNU C flags belong to glibc startup units. Historical Clang Optflags and compile argv remain unproven, so the regression has no established cause. [Source receipt and conclusion](dec14b-receipt-xz-source.md)

**C′ overnight soak.** Not started. The board answered ping and its SDB port accepted TCP, but SDB did not attach after reconnect and workstation-server restart. No warm reboot was issued. There are no memory trend, loop or warning results, and no basis to make a stability claim. [Preflight verdict](../../../artifacts/evidence/board/0013bh/37992127/night-soak-20261209T165540Z/preflight-retry-verdict.json)

## Outline hold

D′ 4K failed because of a compiler issue in `-moutline`, as confirmed by PM analysis. The no-outline C′ build was clean in that analysis. Kernel outlining, U2 user space and outlining on LTO routes are blocked pending the compiler fix. The standard GCC and Clang armv7l optflags already request Thumb-2. The reported LLVM size and memory results already reflect this build mode and do not isolate its contribution. U1 now targets only user-space packages that bypass the standard optflags and still emit ARM. Shipped ISA confirmation is pending, and nothing goes to HQ before it is reviewed. D′ playback will not be repeated and B playback is skipped. The PM is handling the technical cause and fix. [Verified results](verified-results.md)

### Outline hold: technical cause (PM)

*PM to fill in.*
