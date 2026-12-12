# x86_64 candidate review

Candidate SHA-256 `7513de109ccc82f96ccf984c09b0cecdbee192ae1610236a1950b6ae2d5cee65`. Applying the reviewed recipe to Lite GCC `@14404267` reproduced the candidate byte for byte. Every x86_64-active change in that comparison is accounted for by the recipe.

| Active x86_64 change | Lite candidate vs Lite GCC | Regular Clang @14452507 vs G GCC @14452502 |
| --- | --- | --- |
| Compiler and binutils macros | Default Clang, GCC override, AR/RANLIB and CC/CXX indirection, Optflags selector and toolchain-specific VD flag tail | Same tool and flag selection |
| RPM hooks | Prep, spec prep prologue, build and install exports in an armv7l/x86_64 guard | Same export bodies in the shared donor section |
| Required, Support and Keep | `gcc gcc-c++` move from Required into Support. Clang and LLVM packages are added to Support and Keep | Same active dependency changes in the shared donor section |
| Optflags | x86_64 now uses `__optflags`. The default drops the two GCC-only tail flags, selects `-Os -fstack-protector`, adds four Clang warning options and `-momit-leaf-frame-pointer`. The GCC override restores the GCC flags. The global GCC flags macro remains available for other targets | Same runtime flags. The donor removes the global GCC flags macro |
| VD C/C++ flags | Both macros append the toolchain-specific tail. Clang adds `-Os` and the two warning controls. The GCC tail expands empty | Same changes |
| Order | Lite retains `Order: sdk-rootstraps:sdk-core` | **Outside the toolchain recipe.** Donor removes that order line |
| GCC warning lists | Lite retains their original bytes | **Outside the toolchain recipe.** Open-source +2/−12, SR +1/−19, third-party +1/−2 token occurrences |
| Product macros | Lite retains its own values | **Outside the toolchain recipe.** Donor removes `sec_buildconf_ai_os_runtime_package_install` and `sec_buildconf_faceid_support` |
| Config item version | Lite retains 1.249.15 | **Outside the toolchain recipe.** Donor changes 1.247.2 to 1.244.5 |

Workstation RPM expansion found identical x86_64 tool, flag and hook values between the candidate and donor in both default Clang and GCC override modes. The `-mthumb` count is zero. The architecture projection evaluates active branches and omits blanks and trailing whitespace. The warning token diff retains the sequence of the changed list entries. [Lite projected diff](lite-x86_64.diff) · [Regular projected diff](regular-x86_64.diff) · [Regular warning-list token diff](regular-warning-tokens.diff) · [Input hashes and macro evidence](evidence.json)
