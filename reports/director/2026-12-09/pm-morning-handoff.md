# PM morning handoff · C′, xz and U1

**PM follow-up supersedes the U1 checklist below. Do not apply the tv-viewer patch.** [Current U1 operator steps](u1-operator-followup.md).

- **Board campaign:** A′, G and C′ accepted. Review publication `5c53899f79e93a7a57d0bcadc328eafc27e1132a`; Base-label correction `42a7663dce4e3c4389153231a2aaca3567bcf616`. [Verified table](verified-results.md) · [Director draft](director-report-draft.md)
- **C′ overnight:** Not started. Ping and TCP 26101 responded but SDB handshake failed after retries and a workstation-server restart. No warm reboot was issued. No memory series, 4K loops, or new-warning samples. This does not diagnose a crash. [Preflight verdict](../../../artifacts/evidence/board/0013bh/37992127/night-soak-20261209T165540Z/preflight-retry-verdict.json)
- **xz:** Open regression. G median 0.83 s, A′ 0.91 s (+9.6%), C′ 0.92 s (+10.8%). The C′ extra series reproduced 0.92 s after independent NO_SIGNAL confirmation; A′ lacked that confirmation. No cause established.
- **U1:** Composed from the pinned Base macro. The normal and prep-compiling ARM RPM fixtures passed. The exact local workstation build.conf is not available. The retained anchors pass a zero-fuzz patch test, which is not a full preimage check. Verify the full build.conf hash and dry-run below on the approved checkout before shelving. U2 remains on hold.
- **Report:** Benchmark summary, per-metric results, and open items are in the director draft. The “Outline hold: technical cause (PM)” section is reserved for the PM. No Native Server submission.

## xz desk findings and next measurement

The shipping G armv7l RPMs identify xz and liblzma as `0:5.8.1-1.15`, both from `xz-5.8.1-1.15.src.rpm`. Earlier Official and Custom LLVM boards 37736448/37736427 had xz 5.8.1 releases 1.65 and 1.67. Those are not A′ or C′, so their releases cannot be substituted for the current boards. The exact xz SRPMs/specs and effective compile lines for A′ and C′ were not present in the retained evidence. Direct Product reads from the workstation timed out.

Retained published policy documents show the GCC reference's `__global_cflags` include `-O2 -fno-inline-functions`, while the recorded LLVM config defaults to `-Os` for Clang and separately defines GCC flags. These are policy inputs, not proof of the compiler, optimization level, or link route used by the shipping xz/liblzma. In particular, compare all expanded spec conditionals before assuming that an LLVM-labelled Product compiled this package with Clang. Also distinguish PM's 20261113.1 product service grouping from the GCC build-data Base 20260919.1 and the LLVM build Bases 20261113.1 (A′) and 20261118.1 (C′).

On return, compare each exact xz SRPM release, spec and patch set, configure or CMake options (selected checks, ASM, CPU dispatch), generated defines, and final xz/liblzma compile and link argv. Follow compiler guards and optimized assembly or intrinsics through to the actual ARM target. Establish the compiled and selected CRC32/CRC64 implementation using the config and matching ELF symbols/disassembly. Do not assume a GCC-only path was selected or an x86-only implementation can affect armv7l.

## One pinned Native command for PM review

Run from Native Server only after PM review. It uses the three pinned Product repositories, reads package metadata, source/logs if published, and can return the exact U1 preimage if present. It writes no files, builds nothing, uses no SDB, and does not submit to GitHub. The SHA-pinned script and repository reads require network access. Allow up to six minutes. Paste the complete bounded packet, including its header and footer. A missing publication is reported as a hold, not a negative result.

```bash
(
  set -euo pipefail
  cd /home1/chengkai/vd-tree/workspace/temp
  u=https://raw.githubusercontent.com/lhmax2010/analysis/2129156064fc80bfc4d2b4f28a2faf72f2edfb6b/artifacts/scripts/r0013bh/native-xz-receipt.py
  p=$(curl --proto '=https' -fsSL --connect-timeout 12 --max-time 45 "$u" && printf '.')
  p=${p%.}
  want=511216d4b0278d2fa82d55ce92e18aa99be695111a5e1b7756b53b9eeb84ca59
  got=$(printf '%s' "$p" | sha256sum)
  test "${got%% *}" = "$want"
  printf '%s' "$p" | timeout 370 nice -n 19 python3 -B -
)
```

## Board profiling plan · tomorrow only

1. Use the same hash-verified `zeros16m` fixture and xz tool/liblzma build IDs per image. Gate on fixed Home, independent NO_SIGNAL, unchanged HDMI/USB, stable frequency/thermal readings where available, and CPU 0. Record effective CPU governor/frequency and the terminal CPU state rather than changing them.
2. Run five interleaved or order-balanced blocks per image where the approved flash schedule permits, with the existing warm-up/spacing and identical command `taskset -c 0 xz -T1 -3 -c /root/zeros16m >/dev/null`. Keep baseline timings separate from profiled runs. For `perf stat`, collect task clock, cycles, instructions, branches and branch misses, and cache misses only where supported. Record counter availability, multiplexing and CPU frequency. Compare CPU time, instructions and CPI.
3. In separate runs use event sampling in userspace, with matching build-ID debug symbols on the workstation. Start at 99 Hz and repeat until call stacks have sufficient samples. Check `xz` frontend, liblzma match finder, LZMA2/range coder, CRC32/CRC64 and library copies separately. Record unresolved stacks and do not artificially assign them. Keep only relevant trace output under the approved capture location. If perf is unavailable, compare timed regions in matched TEST-ONLY package builds instead. No profiling tonight.
4. Treat a per-function difference as a lead. A causal test changes only one verified build choice (compiler, flag or path) on the same package source and product base and reproduces the direction of the timing change.

## U1 QB creation · operator checklist after PM review

1. Clone **Official A QB 37864535**, the existing U1 plan's control. Keep Official Base **20261113.1**, the original compiler, the ordered source and shelf inputs, and the kernel config unchanged. Record all original parameters and revisions. Do not silently substitute A′ or a Custom product.
2. Start a fresh **TEST-ONLY U1** pending P4 changelist. Open the exact `TIZEN_KantSU2E_Clang_build.conf@14452507` and the tv-viewer spec from the cloned source lineage. Before editing, verify full config SHA-256 `98690f234ec8b79c728ae624f3ea91b12e6db5d918c70cfacb277d798dc95e03`. If it differs, stop and return the hash and revision.
3. Fetch and verify the reviewed U1 patch `6438b421b3db60672988c2dec0a533bb2271222441893e703856f4485595a95d` and companion tv-viewer patch `a3fc755f82372ab178e6f0b539e55713799c4f001894fc97ca5ba570cf4d2a2c`. From the config file's parent run `patch --dry-run --batch --fuzz=0 -p1 < /approved/path/U1.patch`, then repeat without `--dry-run` if it matches. From the tv-viewer package root do the same with `U1-tv-viewer.patch`. Review `p4 diff -du`; the diff keeps the Base prep hook body, adds exactly one Clang-force call, does not redefine the build hook, and keeps the spec's incoming CFLAGS.
4. Confirm `clang-force-options` is present in the pinned Official Base and selected in both Preinstall and RunScripts. Verify expanded hooks in one regular and one prep-compiling armv7l spec, effective `-mthumb` for compatible userspace and no effective `-moutline` in user-space compile or link argv. Confirm exempt/kernel packages are unaffected. Shelve only U1, record the shelf CL and revision list, and do not submit it.
5. In the cloned QuickBuild definition, add only that U1 shelf to the unchanged baselines and queue one TEST-ONLY build. Return QB ID, product URL, build.xml/config Base and digests, toolchain version, changed-package build logs and compiler/link argv, plus the PERF Image SHA-256 and module identity. Compare against A's retained decompressed PERF Image SHA-256 `11d745acfcfe8d925490018f3c1150393cf7d520b201ecfea9b1649d6a8561e1`. Escalate an unexpected difference; do not flash U1 or create U2 as part of this handoff.

[U1 project patch](../../../artifacts/patches/0013bh-night/U1.patch) · [U1 tv-viewer patch](../../../artifacts/patches/0013bh-night/U1-tv-viewer.patch) · [U1 composition and fixture receipts](../../../artifacts/evidence/board/0013bh/night-desk/u1-composition.json)
