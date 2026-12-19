# Tizen Lite KantSU2e – LLVM Linux kernel + kernel modules: status backup (2026-12-19)

Owner of this line: Claude (PM / "LLVM session"). This file is a backup for Codex so the work can continue
if the Claude session is lost. It contains no product source code (product source must stay on the Native Server).

## 1. Goal and scope
- Build the Linux kernel (vdlinux) and **all kernel-module packages** of the Tizen Lite KantSU2e image with
  LLVM 22 (Custom MLGO). The rest of the image stays GCC -Os.
- Kernel base: vdlinux INT @14565580. Module packages: exactly the CLs pinned in the GCC manifest
  `/home1/chengkai/vd_tree/qb_manifest/KantSU2e_Os_Full_QB.txt` (GCC -Os Native Server `riscv-Alienware-Aurora-R16`,
  130 lines, md5 47e248275534). Our manifests will be `KantSU2e_Os_LLVMKernel_A_Full_QB.txt` / `_B_` in the same
  directory (not created yet; created only after the local builds pass).
- Two bases, manifests identical except the Base URL:
  - A = our OBS `tizen-10.0-base-dev-llvm-standard_20261217.2`
  - B = HQ `bbs/tizen-rsa/tizen-10.1-base/standard/tizen-10.1-base-standard_20261216.5`
- An "LLVM kernel vs GCC kernel" difference is valid only between images on the same base and manifest.
- Userland baseline (from the GCC session, 2026-12-19): the GCC -Os manifest with 91 PACKAGE + 11 SHELVE lines,
  md5 of `grep "/...@"` = a136f94c58f0f72d5e5f0e7ded02bddb. It adds 4 userland shelves (libtpl-egl 14584779,
  isf 14523810, system-resource 14584860, nagsam-mw 14584861). Cause of the RELEASE_20261218.1 crash loop (verified
  by the GCC session, not the kernel): libtpl-egl -Os left `tpl_getenv` (plain C99 inline) undefined, enlightenment
  exits, /run/.wm_ready never appears, tvs-daemon / settings-service are killed by the watchdog. Kernel @14565580
  is fine on the board (78 modules loaded, vermagic "14565580, perf SMP preempt mod_unload ARMv7 p2v8").
- Our LLVM manifests = that baseline with only (a) the Base URL changed to A or B and (b) the vdlinux shelve
  14582983 added to the SHELVE LIST (+ module shelves later). Generated on the GCC server by
  `/home1/chengkai/vd_tree/llvmk/r1.py` (fingerprint check + gate: every SHELVE has a PACKAGE line of the same path,
  PACKAGE CLs submitted, SHELVE CLs pending+shelved with files only under their path).
- The userland shelves were verified on bbs 20261215.2 only: re-verify on A and B (B: older c-ares/openssl...;
  vd-net-config @14578444 needs c-ares >= 1.34.0).
- Note for full-image LLVM later: the plain C99 inline pattern also breaks with clang whenever a call is not inlined.
- **No LLVM-kernel QB** until the GCC -Os image built with the 2026-12-19 manifest is clean on the board
  (the user submits that QB).

## 2. Rules (from the user)
- No -Wno-error, no -Wno-xxx, no `#pragma clang diagnostic ignored`: every clang warning is fixed in the code.
  Test-only flags are allowed only in inventory runs, never in deliverables.
- Fixes on production paths keep the GCC runtime behaviour; real bugs are fixed and reported to owners; UB
  (uninitialised values etc.) is fixed.
- P4: shelve only (TEST-ONLY CLs), never submit; one shelve CL per package path; client `DEV-Toolchain-Tizen_Lite`
  (always `p4 -c DEV-Toolchain-Tizen_Lite`). build.conf cannot be shelved: HQ submits it.
- Local GBS in a fresh build root before any QB; only armv7l counts.
- Every OBS write needs user approval. osc must run without the HTTP proxy variables
  (`env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY osc ...`).
- Nothing may be uploaded to GitHub from the intranet / Native Server.
- Conclusions only after verification; anything unverified is marked unverified.
- Disk cleanup of the workspace is Claude's/Codex's responsibility.
- VD memory measurements always start with `echo 3 > /proc/sys/vm/drop_caches`.

## 3. Machines and paths
- LLVM Native Server: host `risc-v-Alienware-Aurora-R16`, user `chengkai`, P4 user `hao.lin`.
- Work root: `ROOT=/home1/chengkai/vd-tree/workspace/temp/lite-llvmkernel` (all scripts check the hostname).
- Scripts in `$ROOT/bin` (installed by heredoc install blocks, run as `bash $ROOT/bin/<x>.sh`):
  k5v3.sh (kernel GBS), m1post.sh, st3.py (`p4 -G print` of a depot dir at @CL), d3.sh + d3pkgs.tsv
  (54 packages = 53 module packages + vd-kernel-dtb), b1.sh (base A/B/C comparison), m41b/m41c.sh,
  m42.sh / m42fix.py / m42acm.py, m43.sh / m43fix.py / m43b1.py / m43b2.py, m44.sh / m44fix.py / m44b1-3.py.
- Work dirs (`$ROOT/gbs`): `d3-20261218T145242Z` (pinned sources of the 54 packages = git repos, base commit;
  diag files; tmp/m41c with accel trees A/B and llvm srpms), `k5-llvm-20261218T135005Z` (LLVM kernel RPMs used by
  all module builds; tmp/verify), `m43-20261219T071428Z` (batch 1+2 result, git commits m43-fixes / m43-test-k,
  clr/ = coreclr-diagnostics sources), `b1-20261219T053650Z`. `$ROOT/keep/gacm` = GCC product acm .ko for
  disassembly comparison.
- Module GBS setup: build.conf @14518614 + test line
  `Substitute: pkgconfig(tztv-kernel) pkgconfig(tztv-kernel) clang-accel-%{build_hostarch}-armv7l`
  (HQ must submit this line), repos = local kernel RPMs + product
  `26_Tizen_Lite/KantSU2e/TIZEN-26-Tizen-Lite-KantSU2e-RELEASE_20261117.2` + base A snapshot.

## 4. Kernel (done, shelved)
- Shelved CL **14582983** (25 files) on vdlinux @14565580: 9 build files (spec: llvm toolchain, clang-accel, devel
  package requires clang/llvm, `LLVM=1 LLVM_IAS=1`, exported Makefile `LLVM ?= 1`; BUILD.hooks.sh; BUILD.sh logs the
  toolchain; Makefile / init/Kconfig / 3 defconfigs: CONFIG_MLGO, MLGO_INLINER, MLGO_REGALLOC; Makefile.extrawarn)
  and 16 source fixes. Includes the real bug in smb2ops.c `smb3_zero_range` (file size not updated; dropped by
  CL 14503000, also affects GCC: report to HQ).
- K7 verification (debug/perf/release): CC_IS_CLANG, AS_IS_LLVM, LD_IS_LLD, MLGO options set; CLANG_VERSION 220108;
  banner "clang version 22.1.8, LLD 22.1.8"; in-tree .ko 122/115/111 all clang; 0 compiler warnings; largest frame
  1000 bytes (vd_dump_task). SERET-UL tinykernel stays GCC.
- vermagic in QB = `<CL>, debug SMP preempt mod_unload ARMv7 p2v8`; local GBS has an empty version part.
- HQ's compatibility question (LLVM kernel with GCC-built platform): the userspace boundary is the ARM EABI and
  uapi, independent of the compiler; the kernel/module boundary needs the same compiler, so all modules are rebuilt
  with clang and vermagic enforces it. Planned evidence (K8, not done): GCC kernel build at 14565580 with .config
  diff, uapi header diff, board test.

## 5. Kernel modules – progress
| Run | Result |
|---|---|
| D3 (inventory, test flags) | full list of clang diagnostics per package |
| M4.2 (batch 1, normal -Werror, make -k) | 36/54 OK, 18 fail; vermagic 145 .ko, 0 mismatches |
| M4.3 (batch 1 corrected + batch 2) | **41/54 OK**, 13 fail; vermagic 166 .ko, 0 mismatches; tztv-adnc builds all 5 .ko |
| M4.4 (running) | cleanup + batch 3 on 7 packages + coreclr-diagnostics with SOSEHInfo fix |

Batch 1+2 fix kinds (details in `<work dir>/fix/changes.tsv` on the Native Server): `()`→`(void)` prototypes;
self-assign removal; extra parentheses; explicit `fallthrough;`/`break;`; misleading indentation; CP949→UTF-8
strings; `#elseif`→`#elif`; zero-length arrays → flexible array members; uninitialised variables on real paths;
exhaustive if/else chains closed; error returns for unknown values (ethernet-switch); stack frames > 1024 bytes
moved to heap/static (led, pq, hdmi-sw); 1-bit signed bit-fields → unsigned (codec); function-pointer type fixes
(codec pfGetWritePoint, alsa wrapper); modules-bt no longer forces the spec gcc (`CC=$(CC) LD=$(LD)` removed);
trustzone `-std=gnu99` removed; sim nested functions moved to file scope; acm samhdcodec naked functions made
asm-only (results in r0/r1 per AAPCS; GCC product disassembly confirms r0) delivered as
`ACMD/samhdcodec-clang.patch` applied by the spec after the tarball is unpacked.
Real bugs to report: drm strncmp length, codec es_size precedence, pq bnr / debug range checks, MTK auth.c and
rlm_domain, qrinput, ethernet-switch unset values, tuner uninitialised buffers/returns, led debug SPI buffer
overflow (> 1000 bytes), sim register_kprobe deadlock (fixed at head), adnc spec hides missing .ko.

Remaining failures after M4.3 (13 packages) and the plan:
- acm (work handler cast), preinit (msg-agent callback casts), codec (one more 1-bit field), drm/tuner/MTK
  (parentheses rule did not handle spaces/comments), alsa (wrapper parameter types), tuner RT710 (empty
  else) → fixed in batch 3 (M4.4).
- Need context first (printed by M4.4): sim (SIM_LOG/strPrio and format-security: fix the macro once),
  SZDrv_core (frame 1168), trustzone (`memid` set but unused), ethernet-switch (regVal/bitVal), alsa
  `func_delayed_work` (file comes from /usr/include/vd_kernel-interfaces, owner package to find) and
  `_SPDIF_SoundOut2PPU` frames, tuner Si2164B config-info frames and RT710 fine_tune, bluetooth btusb (now
  compiled by clang: urb callback const casts, unused result, bitpool uninitialised), rtl8852du (rtw_mem.o stop
  reason), MTK gl_wext_priv OID handler casts (19 in mt7668, same pattern in mt7921) and scnSendScanReqV2 frame
  (port the kalMemAlloc approach of mt7921), mt7921 errors still hidden behind mt7668.
- After all 54 build: full 54-package GBS, .ko compiler / vermagic / .ko list vs GCC product, then P4 view,
  @pinned sync, one TEST-ONLY shelve per package with English reasons.

## 6. Bases A vs B (findings)
- 441 source packages each, 10 upstream version differences. -O levels: B 373 packages all -Os; A has 38 at -O2.
  The user ran `osc rebuildpac` for 37 of them (all "ok"); waiting for the rebuild/new snapshot, then recheck
  OPTFLAGS. **Decision (user, 12-19):** when the new snapshot exists, base A moves to it (update the A manifest's
  Base URL with r1.py and re-run the gate). qemu-linux-user in A is an aggregate from `Tools-qemu9.2.x:20250819` (-O2, cannot be rebuilt here;
  build-time emulator, presence in the image not verified).
- B 16.5 has older libraries than A and C (15.2): c-ares 1.21.0, krb5, libcap, libgcrypt, libgpg-error, libxcrypt,
  nss 3.109, openssl1.1 1.1.1zh, openssl3 3.0.20 → HQ regression to report.
- llvm/clang: accel clang A and B give identical objects (plain and MLGO; MLGO differs from plain, so the model is
  active). srpm llvm.spec differs only in VCS line and Release (1.1 vs 15.4). The source tarballs differ: B has 14
  extra files under packaging/ (MLGO model tarballs for 3 arches, verify-mlgo-inputs.py, 3 driver/LTO patches,
  openmp.patch) and 5 cosmetic differences (.git_archival.txt, a logo, 2 docs, packaging/llvm.spec). Whether the
  spec uses the extra files is checked in M4.4.
- vd-net-config: head @14578444 needs c-ares >= 1.34 API (fails on B 16.5 with c-ares 1.21.0); @14400830 uses the
  deprecated API (fails -Werror on A/C). **Decision (user, 12-19): follow the latest** – keep vd-net-config
  @14578444; HQ must bring c-ares back to 1.34.3 (or newer) in B, reported with our shelve/CL table. No
  compatibility shim for the old API.
- Only in A: clang-contrib; only in B: llvm-mlgo-compiler (interim HQ workaround, not needed).

## 7. coreclr-diagnostics (product, must be solved)
- Source `//TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/COMMON/Profile/platform/core/dotnet/diagnostics` @12913071
  (= head). On base A (clang 22.1.8) the first error: `src/SOS/Strike/disasm.h:80` memset of `this` in the
  SOSEHInfo constructor (-Wnontrivial-memcall). M4.4 replaces it with value-initialisation of every member and
  builds with make -k to list the rest.
- Our old pending CL 14568622 (12/15) is an empty "temporary void* cast" shelf: to be replaced or deleted.
- Base package vdcoreclr-diagnostics: A builds BASE2026 path @12647640, B builds BASE2027 @14568187 (HQ's void*
  cast). Align and give the real fix.

## 8. Open items / blockers
1. Batch 3/4 module fixes until 54/54 build with normal -Werror.
2. coreclr-diagnostics real fix; replace CL 14568622.
3. OBS rebuild of 37 packages → recheck -O levels.
4. vd-net-config on B: decided (latest CL; HQ restores c-ares >= 1.34 in B) – add to the HQ report.
5. B2: kernel + modules local GBS on base B; K8 evidence for HQ.
6. LLVM manifests A/B: drafts created by r1.py; add one TEST-ONLY shelve per module package when 54/54 build;
   re-run the gate before every QB. Re-verify the userland shelves + vd-net-config on A and B (local GBS).
7. LLVM QB waits for the clean GCC -Os image built with the 2026-12-19 manifest (user).
8. English HQ review document (kernel CL reasons, module fixes, real bugs, B regressions, build.conf line).
9. Disk: M4.4 removes the m42 work dir and all build roots/caches under $ROOT/gbs; the regular (non-Lite)
   KantSU2E line's disk use is being located by the M4.4 inventory and will be removed after the paths are
   confirmed.
