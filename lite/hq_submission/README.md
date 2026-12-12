# Tizen Lite KantSU2E Clang build.conf · HQ submission draft

This candidate makes Clang the default toolchain for Lite armv7l and x86_64 while retaining the GCC override. The input is Lite GCC `@14404267` (configuration version `1.249.15`). The exact recipe ports the toolchain edits from the G GCC `@14452502` → regular Clang `@14452507` comparison. It retains the Lite sec_buildconf, warning, version and Order settings. The PM's 12 December decision keeps the 32-bit file-offset ABI as in Lite GCC and leaves `-D_FILE_OFFSET_BITS=64` out of the candidate. [Pinned inputs](../candidate/input-SHA256SUMS) · [Exact recipe](../candidate/toolchain-recipe.json)

Candidate SHA-256 `7513de109ccc82f96ccf984c09b0cecdbee192ae1610236a1950b6ae2d5cee65`. The unified diff is 6,686 bytes and 137 lines. [Candidate](../candidate/generated/TIZEN_KantSU2e_Lite_Clang_build.conf) · [Diff from Lite GCC](../candidate/generated/TIZEN_KantSU2e_Lite_Clang_build.conf.diff)

Workstation RPM 4.18.2 expanded the prep/build/install hooks and compiler macros in both modes on armv7l and x86_64. The target checks found one `-mthumb` on armv7l, zero on x86_64, and U1 forcing disabled. [RPM macro receipt](../candidate/generated/rpm-eval.json)

## Local GBS results

Pending operator execution and PM review. Attach the audit receipt with the selected Base and Product, five package/variant pairs, pass/fail, first errors, elapsed seconds, RPM sizes, build-root macro evidence and viewer ARM/Thumb coverage. For coreclr, record whether the unpatched Clang run reproduced the SOS diagnostic and whether both patched runs passed. [Audit procedure](../gbs_verify/README.md)

HQ submits the file after the local build findings are resolved and PM approves the candidate. QB verification follows the HQ submission.
