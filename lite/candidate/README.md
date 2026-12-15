# Lite Clang build.conf candidate · PM review only

The three source files in `~/Downloads` passed `sha256sum -c` against [the PM's supplied pins](input-SHA256SUMS). The unrelated Downloads `SHA256SUMS` did not list these files. The reviewed input identities are G GCC @14452502, Lite GCC @14404267 (build config version 1.249.15), and regular Clang @14452507. The three source files are not committed.

The [exact-edit recipe](toolchain-recipe.json) ports the donor compiler-selection macros, AR/CC exports, Clang acceleration for armv7l, buildroot dependencies, Optflags selection, and VD compiler-specific flag tails. Compiler selection, exports and dependency changes are scoped to armv7l and x86_64. Other architectures keep the original GCC Optflags and configuration. The recipe retains Lite's `sec_buildconf`, `gcc_warning`, version and `Order:` lines verbatim. It excludes the donor's ARM `-D_FILE_OFFSET_BITS=64` addition because it changes the 32-bit large-file ABI independently of compiler selection. It does not enable any U1 forcing.

- [Candidate build.conf](generated/TIZEN_KantSU2e_Lite_Clang_build.conf) SHA-256 `7513de109ccc82f96ccf984c09b0cecdbee192ae1610236a1950b6ae2d5cee65`.
- [Unified diff against Lite GCC](generated/TIZEN_KantSU2e_Lite_Clang_build.conf.diff), 6,686 bytes, 137 lines. Git numstat reports +82/−4; the unified-diff body reports +83/−5 because it represents an adjacent blank as moved.
- [RPM 4.18.2 macro receipt](generated/rpm-eval.json). armv7l and x86_64 resolve Clang by default and GCC on override, with the expected tools and hooks in both modes. armv7l expands exactly one `-mthumb` and x86_64 expands none. The eval uses explicit architecture/host definitions and a prep marker, not an OBS build or a QuickBuild.

For a workstation rerun, verify the originals using `input-SHA256SUMS` from the directory containing the three confs. Invoke `buildconf_candidate.py` with the Lite GCC input, `toolchain-recipe.json`, a fresh output directory under `lite/`, and the recipe SHA-256 `884cbfb89245d0290ed2e8f3f21760d63ca87c2eda94357b499b93a9a0a96c19`. The generator rejects input-hash or exact-anchor drift. HQ alone submits the candidate after PM review.

GCC Lite QB 19641821 identifies the same depot revision `@14404267`. The
workstation copy matches the reviewed input hash, and replaying the recipe
produced byte-identical SHA-256 `7513de109ccc82f96ccf984c09b0cecdbee192ae1610236a1950b6ae2d5cee65`.
The candidate diff is empty. [QB input record](../qb_plan/README.md)
