# coreclr-diagnostics 8.0.547301-37 · TEST-ONLY draft

The operator's corrected GCC Lite QB 19619485 armv7l Build_Report records exactly **one** failure, `coreclr-diagnostics-8.0.547301-37` (source CL 12913071). The package compiled with Clang and `-Werror`, and rejected the `SOSEHInfo` constructor's typed `ZeroMemory` destination as `-Wnontrivial-memcall`. The previous ~2,100 failure estimate is withdrawn. The presence of `vdcoreclr-diagnostics(-devel)` in the LLVM Base alone does not explain this compiler error.

The public source is tag `v8.0.547301`, commit `358ff9556edceba1e8689fbfd1fc67588d8ab6cb`. This matches the package version and the reported SOS source line. The internal Source0 tarball itself was not available to compare. [Upstream release](https://github.com/dotnet/diagnostics/releases/tag/v8.0.547301)

Apply [the SOS patch](fix-clang22-disasm-nontrivial-memcall.patch) with `-p1` immediately after the existing setup in `packaging/coreclr-diagnostics.spec`. It intentionally casts the destination to `void*` without changing which bytes are cleared. The [spec draft](coreclr-diagnostics.spec.snippet) uses patch number 1001 provisionally. Confirm that number is free in the actual spec and retain its existing `Source0`, `%setup -q -n %{name}-%{version}`, `CXXFLAGS` and `./build.sh` flow.

The DAC private-header patch is **not applicable to the public tag as currently evidenced**. The tag's only DAC private headers, `src/shared/inc/dacprivate.h` and `src/SOS/Strike/dacprivate2x.h`, contain none of `ZeroMemory`, `RtlZeroMemory`, `memset`, `memcpy`, `memmove` or `bzero`. The related `DacpThreadData` zeroing call is in `src/SOS/Strike/strike.cpp:12695`, not in either header. That type is trivially copyable and the call passed the Clang 22 probe. Do not create a placeholder patch or change this caller. After the PM produces the OBS patch and the operator verifies the actual Lite Source0 tree, add `Patch1002: fix-clang22-dacprivate-nontrivial-memcall.patch` and `%patch -P 1002 -p1` only if a matching, still-needed site is found and the number is available. [Pinned DAC header](https://github.com/dotnet/diagnostics/blob/358ff9556edceba1e8689fbfd1fc67588d8ab6cb/src/shared/inc/dacprivate.h)

The whole-tag multiline scan of C/C++ sources and headers found eight direct `(ZeroMemory|RtlZeroMemory|memset)(this, ...)` sites, including both architecture branches of REGDISPLAY.

| Site | Type or context | Disposition |
| --- | --- | --- |
| `src/SOS/Strike/disasm.h:80` | `SOSEHInfo` constructor | Reproduced and fixed |
| `src/SOS/Strike/gchist.cpp:69` | `PlugRecord` constructor | Left unchanged |
| `src/SOS/Strike/gchist.cpp:80` | `PromoteRecord` constructor | Left unchanged |
| `src/SOS/Strike/gchist.cpp:92` | `RelocRecord` constructor | Left unchanged |
| `src/SOS/Strike/gchist.cpp:176` | `GCRecord::Clear` | Left unchanged |
| `src/shared/inc/contract.inl:407` | `DbgStateLockData::SetStartingValues` | Left unchanged |
| `src/shared/inc/regdisp.h:261` | `REGDISPLAY` constructor, 64-bit branch | Left unchanged |
| `src/shared/inc/regdisp.h:328` | `REGDISPLAY` constructor, ARM branch | Left unchanged |

[Workstation validation](validation.txt) used real Clang 22.1.8. The patch applied at `-p1` with no fuzz. Extracted, upstream-identical structs reproduced the original `SOSEHInfo` failure and passed after the patch under `-Werror -Wnontrivial-memcall` on armv7 and x86_64 targets. This is a syntax-only reproduction with minimal dependency stubs, not a complete package build or a verification of the other seven sites.

Fallback only, if a PM-approved temporary unblock is needed before the source fix is usable, append `-Wno-error=nontrivial-memcall` to the package's **Clang C++** flags after `$BASE_FLAGS`. Leave other diagnostics under `-Werror` and remove the exception when the source patch is verified. Do not use a global build.conf suppression. No P4 change or shelve was created.
