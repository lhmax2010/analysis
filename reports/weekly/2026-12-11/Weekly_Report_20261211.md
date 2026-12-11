# Tizen LLVM Adaptation — Weekly Report (11 Dec 2026)

Dec 11, 2026 · @Hao

Live doc: https://claude.ai/artifact/2Sq1YjjCmeGi4QU4XKwvbw (backup copy, rev 11)

## Summary

Both no-outline LLVM images (Official A′ and Custom C′) now match or beat GCC on the board: same cold boot time, 13.9–17.6 MB more free memory at 480 s, and 4K playback to EOS. The `-moutline` images are on hold because the LLVM ARM outliner miscompiles code that keeps a live value in the link register; the director report was delivered on 10 Dec. A new Tizen Lite KantSU2E LLVM line started on 11 Dec.

| Work item | Result this week | Verification level | Next step |
| --- | --- | --- | --- |
| Board comparison G vs A′ vs C′ | Cold boot 114.9 / 114.6 / 114.6 s; MemAvailable +13,880 / +17,568 KiB vs G; gzip equal; xz +9.6% / +10.8% slower | Per-trial receipts, medians recomputed by the PM | xz cause; repeat on the 11 Dec rebuilds |
| C′ stability | \~2 h idle soak with no leak signal; 12/12 4K loops to EOS (2 h 6 min of hardware playback) | Same boot, evidence pinned | 12 h run before release |
| `-moutline` (B, D′) | D′ 4K playback failed. Root cause: the outliner inserts a call while LR holds a live value; 23 sites in 10 kernel functions on D′, 0 on the C′ control | PM analysis of the D′ kernel; CFG scan of all functions | All outline builds held; LLVM fix in progress |
| Size | Kernel Image −7.1% / −9.3%, zImage −6.0% / −7.8% (A′ / C′ vs G); user space `.text` −3.53% | Image file measurement | — |
| Hardening (SSP) | LLVM build.conf uses `-fstack-protector`; GCC used `-strong` | Census + paired rebuilds (last week) | Decision needed |
| U1 user-space Thumb-2 | Both GCC and Clang build.conf `Optflags` already contain `-mthumb`; U1 re-scoped to packages that bypass optflags | build.conf text, ISA audit of shipped image | Baseline ISA packet (running) |
| Tizen Lite LLVM line | Inputs pinned; GCC Lite QB has only 1 failed package (`coreclr-diagnostics`); the Clang 22 fix already exists in our LLVM Base | Build report + OBS | Daily baseline source; Lite Clang build.conf |

## 1. Board results (KantSU2E, HDMI disconnected)

The two no-outline LLVM images boot as fast as GCC, leave more memory free and play 4K to the end; xz is the only benchmark where LLVM is slower. Images: G = GCC QB 37564293, A′ = Official LLVM no-outline QB 37992109, C′ = Custom MLGO no-outline QB 37992127.

| Metric | G (GCC) | A′ (Official LLVM) | C′ (Custom MLGO) |
| --- | --: | --: | --: |
| Cold boot, median (IQR), s | 114.924 (1.236) | 114.624 (0.209) | 114.611 (0.601) |
| MemAvailable at 480 s, KiB | 1,054,120 | 1,068,000 (+13,880) | 1,071,688 (+17,568) |
| gzip bench, s | 0.43 | 0.41 | 0.41 |
| xz bench, s | 0.83 | 0.91 (+9.6%) | 0.92 (+10.8%) |
| 4K H.264 630 s clip, decode to EOS, s | 630.244 | 630.270 | 630.270 |

- **C′ idle soak:** about 2 h on Home; MemAvailable rose from 1,073,508 to 1,087,836 KiB over four samples, PSS sum fell slightly. No leak signal.
- **C′ 4K follow-up:** 12/12 loops reached EOS on the same boot, 2 h 6 min of hardware playback (decode-to-EOS median 630.286 s). No fatal or OOM markers in the retained logs.
- **CPU busy during 4K** is not comparable between images: A′ and C′ exit to TV Viewer, G to Home. No CPU gain is claimed.
- **xz lead:** the GCC build uses `-O2 -fno-inline-functions`, while LLVM build.conf line 210 uses `-Os`. This is a lead only; a check of the real xz compile lines in the QB build logs is running.
- **B** (Official + outline) was skipped and **D′** (Custom + outline) failed 4K; see section 3.

## 2. Size and hardening

LLVM makes the kernel 6–9% smaller than GCC and user-space code 3.5% smaller; part of the user-space gain comes from weaker stack protection, which needs a decision.

| Item | A′ vs G | C′ vs G |
| --- | --: | --: |
| Kernel Image | −7.1% | −9.3% |
| Kernel zImage | −6.0% | −7.8% |

User-space `.text` is 3.53% smaller than GCC.

- **Stack protector:** Official LLVM build.conf line 210 uses `-fstack-protector`; GCC used `-fstack-protector-strong`. Switching LLVM to `-strong` restores the check in all sampled binaries at a measured cost of +31,838 B `.text` over 118 package ELFs (last week). **Decision needed:** basic or strong. Any build.conf change must be submitted by HQ.

## 3. `-moutline`: compiler issue, all outline builds on hold

The D′ 4K failure is a code-generation bug in the LLVM 22.1.8 ARM MachineOutliner, not a board or driver problem. Every `-moutline` configuration is held until the compiler is fixed.

- **Failure:** D′ (Custom + outline) failed 4K playback 1/1; repeats were cancelled. The same kernel source without outlining (C′) is clean.
- **Root cause:** the outliner inserts a call (`BL OUTLINED_FUNCTION_*`) at a point where the link register still holds a live value. The call overwrites it, so the function continues with a wrong value. In D′ this happened in the ALSA compressed-audio pointer path.
- **Scope:** a control-flow scan of every kernel function found 23 such sites in 10 functions on D′ and 0 on the C′ control.
- **Held:** B and D′ kernels, the 11 Dec outline rebuilds (38075830, 38075837), K5, user-space outlining (U2) and the outlined LTO paths.
- **Next:** a compiler fix in the outliner's LR liveness check, then the scan must show 0 sites before any outline image goes back on the board.

## 4. User space and rebuilds

Standard user space is already Thumb-2 on both GCC and LLVM, so U1 shrinks to the packages that bypass the standard flags; no global build.conf change is needed.

- **U1 re-scope:** armv7l `Optflags` in both the GCC and Clang build.conf already contain `-mthumb`. The earlier plan for a global build.conf hook is dropped, and nothing goes to HQ for U1. Remaining work: find packages that ignore optflags and still emit ARM code, using an ISA audit of the shipped image (baseline running on the Native server).
- **build.conf process:** build.conf cannot be carried as a shelve CL; it must be submitted, and only HQ has permission. Any build.conf change (SSP, xz) goes to HQ as a reviewed diff.
- **xz:** the main lead for the +10% slowdown is a flag difference (`-Os` in LLVM vs `-O2 -fno-inline-functions` in GCC). The real compile lines from the QB build logs are being collected.

| 11 Dec rebuild | QB | Release | Status |
| --- | --- | --- | --- |
| Official, no outline (CL 14427407) | 38075781 | 20261211.1 | Next board visit |
| Custom MLGO, no outline | 38075783 | 20261211.4 | Next board visit |
| Official + outline (CL 14507546) | 38075830 | 20261211.2 | Held (section 3) |
| Custom + outline | 38075837 | 20261211.3 | Held (section 3) |

Private QB publications expire after about 3 days, so the two no-outline images must be downloaded by 14 Dec.

## 5. New: Tizen Lite KantSU2E LLVM line

A second LLVM line for Tizen Lite started on 11 Dec, kept separate from the regular KantSU2E line. Goal: LLVM performance no worse than GCC, with smaller size and memory. Target arch armv7l (x86\_64 kept for build dependencies, aarch64 ignored).

- **Inputs pinned:** GCC Lite QB 38095114, Base `tizen-10.1-base-standard_20261210.3`, Product `TIZEN-26-Tizen-Lite-KantSU2e-RELEASE_20261117.2`, build.conf @14404267 (version 1.249.15).
- **Manifests:** Lite and regular share 2,137 projects; 105 are Lite-only and 107 regular-only.
- **build.conf:** Lite GCC differs from regular GCC by +8/−7 lines (Lite memory options); GCC → Clang is +96/−22 lines, all toolchain. So the Lite Clang build.conf = Lite GCC + the toolchain part only; a candidate is being generated for review, then HQ submits.
- **Base:** GCC 10.1 Base and our LLVM Base differ in about 14 source packages (rust/cargo, openssl, krb5, libcap, c-ares, libgcrypt, libxcrypt, tzdata and others). There is no 10.1 Base project on our OBS, so these will be synced into our LLVM Base.
- **GCC Lite QB:** only 1 armv7l package failed, `coreclr-diagnostics`. It is built with Clang even on the GCC line, and the Clang 20+ warning `-Wnontrivial-memcall` stops it under `-Werror`. Our LLVM Base already carries two patches for this in `vdcoreclr-diagnostics`; they will be adapted to the Lite package version.
- **Daily process:** a reviewed daily command keeps base and shelve manifests under `vd-tree/manifest/lite/`. Its first run found no daily release in the PRECEDENCE folder (only 20261117.2), so the source of the daily first build is being confirmed with the team.

## 6. Other items

- **Director report:** delivered on 10 Dec with the G / A′ / C′ board results, size, hardening and the outline hold.
- **Kernel AutoFDO (T0):** questionnaire answered; a read-only Native check of the kernel spec, configs and module packages is running tonight.
- **muse-server unit failure (reported on the Official LLVM image):** at stop, `ExecStopPost` resets the lwipc ready event twice, gets −22 and exits 255, so the unit ends as failed. G ships the same mused 0.6.1-0 and lwipc 0.5.1-1, so this is judged not compiler-related; a GCC repro is suggested to confirm. Playback relaunches normally.

## 7. Next week and decisions needed

**Decisions needed**

- Stack protector for LLVM: keep `-fstack-protector` or move to `-strong` (+31,838 B `.text` over 118 sampled ELFs). The change goes to HQ for submission.
- Lite build.conf: approve the Lite Clang candidate for HQ submission once reviewed.

**Plan**

- [ ] Board: run the 11 Dec no-outline rebuilds (38075781, 38075783) with the same protocol as A′ / C′.
- [ ] xz: compare real compile flags G vs LLVM and test the xz package at `-O2`.
- [ ] U1: review the baseline ISA packet and decide on package-level Thumb-2 follow-up.
- [ ] `-moutline`: LLVM outliner fix and a 0-site rescan before any outline image returns to the board.
- [ ] Lite: confirm the daily build source, start daily manifest updates, finish the Lite Clang build.conf and the `coreclr-diagnostics` patch, then the first LLVM Lite QB.
- [ ] Kernel AutoFDO: review the T0 output and define the profiling path.
