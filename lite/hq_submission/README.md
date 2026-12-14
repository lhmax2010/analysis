# Tizen Lite KantSU2E Clang build.conf · HQ submission draft

This candidate makes Clang the default toolchain for Lite armv7l and x86_64 while retaining the GCC override. The input is Lite GCC `@14404267` (configuration version `1.249.15`). The exact recipe ports the toolchain edits from the G GCC `@14452502` → regular Clang `@14452507` comparison. It retains the Lite sec_buildconf, warning, version and Order settings. The PM's 12 December decision keeps the 32-bit file-offset ABI as in Lite GCC and leaves `-D_FILE_OFFSET_BITS=64` out of the candidate. [Pinned inputs](../candidate/input-SHA256SUMS) · [Exact recipe](../candidate/toolchain-recipe.json)

Candidate SHA-256 `7513de109ccc82f96ccf984c09b0cecdbee192ae1610236a1950b6ae2d5cee65`. The unified diff is 6,686 bytes and 137 lines. [Candidate](../candidate/generated/TIZEN_KantSU2e_Lite_Clang_build.conf) · [Diff from Lite GCC](../candidate/generated/TIZEN_KantSU2e_Lite_Clang_build.conf.diff)

Workstation RPM 4.18.2 expanded the prep/build/install hooks and compiler macros in both modes on armv7l and x86_64. The target checks found one `-mthumb` on armv7l, zero on x86_64, and U1 forcing disabled. [RPM macro receipt](../candidate/generated/rpm-eval.json)

## Local GBS results

**HQ handoff blocked.** Run `lite-gbs-verify-20261212T153311Z-7j7yxnw6` stopped
on `[Errno 13] Permission denied` in the staged specs before GBS started.
Repository metadata matched before and after the audit. The rerun uses
LLVM Base `tizen-10.0-base-dev-llvm-standard_20261113.1` and GCC Lite QB
`19619485` Product dependencies in both lanes. [GBS rerun](../gbs_verify/README.md)

| Package / variant | Architecture | GCC | Clang | Staged spec |
|---|---|---|---|---|
| libmm-common | armv7l | Blocked | Blocked | `libmm-common.spec` |
| org.tizen.tv-viewer | armv7l | Blocked | Blocked | `org.tizen.tv-viewer.spec` |
| coreclr-diagnostics, unpatched | armv7l | Blocked | Blocked | `coreclr-diagnostics.spec` |
| coreclr-diagnostics, patched | armv7l | Blocked | Blocked | `coreclr-diagnostics.spec` |
| capi-base-common | x86_64 | Blocked | Blocked | `capi-base-common.spec` |

Build times, RPM sizes, build-root compiler and Optflags evidence, viewer
ARM/Thumb counts, and coreclr patch checks are pending the rerun.

GBS packet SHA-256 `0a9afe9fe198a40eb5316e3533b13a26c1c2d83c15fb1a10f5309ef059ee2ca6`.

## HQ submission

HQ submits the file after the local build findings are resolved and PM approves the candidate. QB verification follows the HQ submission.

On the workstation, run `read_receipts.py gbs RECEIPT` to preview the section and add `--write-hq` to update this draft. The reader accepts the Native JSON file or a complete terminal packet. A detached packet needs `--sha256` from the original GBS packet header. Exit 3 marks an HQ blocker.

Use `read_receipts.py base RECEIPT CURRENT_BASE FIRST_BASE` to reconcile the architecture counts and list added and removed paths against `20261212T102359.603158Z`. The first baseline can also be reconstructed from the pinned original GCC armv7l full list with `--first-arm-qb`. The base reader accepts raw files or the existing Native export packets.
