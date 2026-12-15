# Tizen Lite KantSU2E Clang build.conf · HQ submission draft

This candidate makes Clang the default toolchain for Lite armv7l and x86_64 while retaining the GCC override. The input is Lite GCC `@14404267` (configuration version `1.249.15`). The exact recipe ports the toolchain edits from the G GCC `@14452502` → regular Clang `@14452507` comparison. It retains the Lite sec_buildconf, warning, version and Order settings. The PM's 12 December decision keeps the 32-bit file-offset ABI as in Lite GCC and leaves `-D_FILE_OFFSET_BITS=64` out of the candidate. [Pinned inputs](../candidate/input-SHA256SUMS) · [Exact recipe](../candidate/toolchain-recipe.json)

Candidate SHA-256 `7513de109ccc82f96ccf984c09b0cecdbee192ae1610236a1950b6ae2d5cee65`. The unified diff is 6,686 bytes and 137 lines. [Candidate](../candidate/generated/TIZEN_KantSU2e_Lite_Clang_build.conf) · [Diff from Lite GCC](../candidate/generated/TIZEN_KantSU2e_Lite_Clang_build.conf.diff)

Workstation RPM 4.18.2 expanded the prep/build/install hooks and compiler macros in both modes on armv7l and x86_64. The target checks found one `-mthumb` on armv7l, zero on x86_64, and U1 forcing disabled. [RPM macro receipt](../candidate/generated/rpm-eval.json)

## Local GBS results

**HQ handoff blocked.**

Both armv7l product packages stopped during dependency resolution in both lanes.
The existing LLVM 10.0 Base plus Lite Product leaves requirements unresolved.
The viewer did not produce an ELF for ARM/Thumb measurement. The provider audit traced the gaps to Product. The recheck uses Lite 10.1 Base
20261022.1 and Product 19641821. HQ handoff remains held for that recheck.
[Base decision](../repo_audit/README.md)

Coreclr built with Clang 22 in both lanes. Both unpatched runs reproduced the
same SOS error at `disasm.h:80`, and both patched runs produced binary RPMs.
The x86_64 package passed in both lanes. Its Clang build-root Optflags matched
the candidate, including `-Os`, `-fstack-protector` and zero `-mthumb` occurrences.
[Verified receipt and hashes](evidence/20261214c/SHA256SUMS)

Receipt SHA-256 `6d5967b2086f016c704b95bc5d29ab3dcf7f3631fd56f0da4c41acb4342fd142`
Shared repositories · Base `http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261113.1/` · Product `http://repos.vd.sec.samsung.net/priv/168.219.236.37:81/PRV/builds/b485/19619485/artifacts/tizen_20261211.19619485/`

| Package | Lane | Arch | Result | Seconds | RPM sizes (bytes) | First error / reason |
| --- | --- | --- | --- | ---: | --- | --- |
| libmm-common | GCC | armv7l | fail | 4.833 | — | nothing provides shared-mime-info needed by libgio |
| libmm-common | Clang | armv7l | fail | 3.687 | — | nothing provides shared-mime-info needed by libgio |
| org.tizen.tv-viewer | GCC | armv7l | fail | 3.976 | — | nothing provides dbus |
| org.tizen.tv-viewer | Clang | armv7l | fail | 3.817 | — | nothing provides dbus |
| coreclr-unpatched | GCC | armv7l | fail | 355.359 | — | /home/abuild/rpmbuild/BUILD/coreclr-diagnostics-8.0.547301/src/SOS/Strike/disasm.h:80:32: error: first argument in call to &#x27;memset&#x27; is a pointer to non-trivially copyable type &#x27;SOSEHInfo&#x27; [-Werror,-Wnontrivial-memcall] |
| coreclr-unpatched | Clang | armv7l | fail | 317.261 | — | /home/abuild/rpmbuild/BUILD/coreclr-diagnostics-8.0.547301/src/SOS/Strike/disasm.h:80:32: error: first argument in call to &#x27;memset&#x27; is a pointer to non-trivially copyable type &#x27;SOSEHInfo&#x27; [-Werror,-Wnontrivial-memcall] |
| coreclr-patched | GCC | armv7l | pass | 332.83 | coreclr-dbgshim-8.0.547301-37.armv7l.rpm · 151631<br>coreclr-dbgshim-debuginfo-8.0.547301-37.armv7l.rpm · 742962<br>coreclr-diagnostics-8.0.547301-37.armv7l.rpm · 4059627<br>coreclr-diagnostics-debuginfo-8.0.547301-37.armv7l.rpm · 2333956<br>coreclr-diagnostics-debugsource-8.0.547301-37.armv7l.rpm · 1154877<br>coreclr-diagnostics-8.0.547301-37.src.rpm · 1366084379 | — |
| coreclr-patched | Clang | armv7l | pass | 340.021 | coreclr-dbgshim-8.0.547301-37.armv7l.rpm · 151683<br>coreclr-dbgshim-debuginfo-8.0.547301-37.armv7l.rpm · 743018<br>coreclr-diagnostics-8.0.547301-37.armv7l.rpm · 4059679<br>coreclr-diagnostics-debuginfo-8.0.547301-37.armv7l.rpm · 2334013<br>coreclr-diagnostics-debugsource-8.0.547301-37.armv7l.rpm · 1154904<br>coreclr-diagnostics-8.0.547301-37.src.rpm · 1366084380 | — |
| capi-base-common | GCC | x86_64 | pass | 142.217 | capi-base-common-0.4.82-1.x86_64.rpm · 37951<br>capi-base-common-debuginfo-0.4.82-1.x86_64.rpm · 12532<br>capi-base-common-debugsource-0.4.82-1.x86_64.rpm · 29311<br>capi-base-common-devel-0.4.82-1.x86_64.rpm · 13965<br>capi-base-common-devel-static-0.4.82-1.x86_64.rpm · 28241<br>capi-base-common-0.4.82-1.src.rpm · 57887 | — |
| capi-base-common | Clang | x86_64 | pass | 87.578 | capi-base-common-0.4.82-1.x86_64.rpm · 37362<br>capi-base-common-debuginfo-0.4.82-1.x86_64.rpm · 19586<br>capi-base-common-debugsource-0.4.82-1.x86_64.rpm · 29361<br>capi-base-common-devel-0.4.82-1.x86_64.rpm · 14011<br>capi-base-common-devel-static-0.4.82-1.x86_64.rpm · 27225<br>capi-base-common-0.4.82-1.src.rpm · 57886 | — |

### Build-root evidence

- **coreclr-unpatched/GCC prep** · toolchain `&lt;undefined&gt;` · CC `&lt;unset&gt;` · CXX `&lt;unset&gt;` · rpm_CC `armv7l-tizen-linux-gnueabi-clang` · rpm_CXX `armv7l-tizen-linux-gnueabi-clang++` · -mthumb count 1
  · Optflags `-O2 -fno-inline-functions -g2 -gdwarf-4 -pipe -Wall -Wp,-D_FORTIFY_SOURCE=2 -fexceptions -fstack-protector-strong -Wformat-security -Wformat -fmessage-length=0 -Wl,-z,relro,--as-needed --param=ssp-buffer-size=4 -mtune=cortex-a53 -march=armv8-a+crc -mlittle-endian -mfpu=neon-vfpv4 -mfloat-abi=softfp -mthumb -Wp,-D__SOFTFP__ -Wl,-O1 -Wl,--hash-style=gnu -Wa,-mimplicit-it=thumb -g`
- **coreclr-unpatched/GCC build** · toolchain `&lt;undefined&gt;` · CC `&lt;unset&gt;` · CXX `&lt;unset&gt;` · rpm_CC `armv7l-tizen-linux-gnueabi-clang` · rpm_CXX `armv7l-tizen-linux-gnueabi-clang++` · -mthumb count 1
  · Optflags `-O2 -fno-inline-functions -g2 -gdwarf-4 -pipe -Wall -Wp,-D_FORTIFY_SOURCE=2 -fexceptions -fstack-protector-strong -Wformat-security -Wformat -fmessage-length=0 -Wl,-z,relro,--as-needed --param=ssp-buffer-size=4 -mtune=cortex-a53 -march=armv8-a+crc -mlittle-endian -mfpu=neon-vfpv4 -mfloat-abi=softfp -mthumb -Wp,-D__SOFTFP__ -Wl,-O1 -Wl,--hash-style=gnu -Wa,-mimplicit-it=thumb -g`
- **coreclr-unpatched/GCC CMake** · CMAKE_CXX_COMPILER `/bin/clang++-22` · CMAKE_C_COMPILER `/bin/clang-22`
- **coreclr-unpatched/Clang prep** · toolchain `clang` · CC `armv7l-tizen-linux-gnueabi-clang` · CXX `armv7l-tizen-linux-gnueabi-clang++` · rpm_CC `armv7l-tizen-linux-gnueabi-clang` · rpm_CXX `armv7l-tizen-linux-gnueabi-clang++` · -mthumb count 1
  · Optflags `-Os -fstack-protector -Wno-unknown-warning-option -Wno-unused-command-line-argument -Wno-narrowing -Wno-cast-function-type-strict -g2 -gdwarf-4 -pipe -Wall -Wp,-D_FORTIFY_SOURCE=2 -fexceptions -Wformat -Wformat-security -fmessage-length=0 -Wl,-z,relro,--as-needed -mtune=cortex-a53 -march=armv8-a+crc -mlittle-endian -mfpu=neon-vfpv4 -mfloat-abi=softfp -mthumb -Wp,-D__SOFTFP__ -Wl,-O1 -Wl,--hash-style=gnu -Wa,-mimplicit-it=thumb -g`
- **coreclr-unpatched/Clang build** · toolchain `clang` · CC `armv7l-tizen-linux-gnueabi-clang` · CXX `armv7l-tizen-linux-gnueabi-clang++` · rpm_CC `armv7l-tizen-linux-gnueabi-clang` · rpm_CXX `armv7l-tizen-linux-gnueabi-clang++` · -mthumb count 1
  · Optflags `-Os -fstack-protector -Wno-unknown-warning-option -Wno-unused-command-line-argument -Wno-narrowing -Wno-cast-function-type-strict -g2 -gdwarf-4 -pipe -Wall -Wp,-D_FORTIFY_SOURCE=2 -fexceptions -Wformat -Wformat-security -fmessage-length=0 -Wl,-z,relro,--as-needed -mtune=cortex-a53 -march=armv8-a+crc -mlittle-endian -mfpu=neon-vfpv4 -mfloat-abi=softfp -mthumb -Wp,-D__SOFTFP__ -Wl,-O1 -Wl,--hash-style=gnu -Wa,-mimplicit-it=thumb -g`
- **coreclr-unpatched/Clang CMake** · CMAKE_CXX_COMPILER `/bin/clang++-22` · CMAKE_C_COMPILER `/bin/clang-22`
- **coreclr-patched/GCC prep** · toolchain `&lt;undefined&gt;` · CC `&lt;unset&gt;` · CXX `&lt;unset&gt;` · rpm_CC `armv7l-tizen-linux-gnueabi-clang` · rpm_CXX `armv7l-tizen-linux-gnueabi-clang++` · -mthumb count 1
  · Optflags `-O2 -fno-inline-functions -g2 -gdwarf-4 -pipe -Wall -Wp,-D_FORTIFY_SOURCE=2 -fexceptions -fstack-protector-strong -Wformat-security -Wformat -fmessage-length=0 -Wl,-z,relro,--as-needed --param=ssp-buffer-size=4 -mtune=cortex-a53 -march=armv8-a+crc -mlittle-endian -mfpu=neon-vfpv4 -mfloat-abi=softfp -mthumb -Wp,-D__SOFTFP__ -Wl,-O1 -Wl,--hash-style=gnu -Wa,-mimplicit-it=thumb -g`
- **coreclr-patched/GCC build** · toolchain `&lt;undefined&gt;` · CC `&lt;unset&gt;` · CXX `&lt;unset&gt;` · rpm_CC `armv7l-tizen-linux-gnueabi-clang` · rpm_CXX `armv7l-tizen-linux-gnueabi-clang++` · -mthumb count 1
  · Optflags `-O2 -fno-inline-functions -g2 -gdwarf-4 -pipe -Wall -Wp,-D_FORTIFY_SOURCE=2 -fexceptions -fstack-protector-strong -Wformat-security -Wformat -fmessage-length=0 -Wl,-z,relro,--as-needed --param=ssp-buffer-size=4 -mtune=cortex-a53 -march=armv8-a+crc -mlittle-endian -mfpu=neon-vfpv4 -mfloat-abi=softfp -mthumb -Wp,-D__SOFTFP__ -Wl,-O1 -Wl,--hash-style=gnu -Wa,-mimplicit-it=thumb -g`
- **coreclr-patched/GCC CMake** · CMAKE_CXX_COMPILER `/bin/clang++-22` · CMAKE_C_COMPILER `/bin/clang-22`
- **coreclr-patched/Clang prep** · toolchain `clang` · CC `armv7l-tizen-linux-gnueabi-clang` · CXX `armv7l-tizen-linux-gnueabi-clang++` · rpm_CC `armv7l-tizen-linux-gnueabi-clang` · rpm_CXX `armv7l-tizen-linux-gnueabi-clang++` · -mthumb count 1
  · Optflags `-Os -fstack-protector -Wno-unknown-warning-option -Wno-unused-command-line-argument -Wno-narrowing -Wno-cast-function-type-strict -g2 -gdwarf-4 -pipe -Wall -Wp,-D_FORTIFY_SOURCE=2 -fexceptions -Wformat -Wformat-security -fmessage-length=0 -Wl,-z,relro,--as-needed -mtune=cortex-a53 -march=armv8-a+crc -mlittle-endian -mfpu=neon-vfpv4 -mfloat-abi=softfp -mthumb -Wp,-D__SOFTFP__ -Wl,-O1 -Wl,--hash-style=gnu -Wa,-mimplicit-it=thumb -g`
- **coreclr-patched/Clang build** · toolchain `clang` · CC `armv7l-tizen-linux-gnueabi-clang` · CXX `armv7l-tizen-linux-gnueabi-clang++` · rpm_CC `armv7l-tizen-linux-gnueabi-clang` · rpm_CXX `armv7l-tizen-linux-gnueabi-clang++` · -mthumb count 1
  · Optflags `-Os -fstack-protector -Wno-unknown-warning-option -Wno-unused-command-line-argument -Wno-narrowing -Wno-cast-function-type-strict -g2 -gdwarf-4 -pipe -Wall -Wp,-D_FORTIFY_SOURCE=2 -fexceptions -Wformat -Wformat-security -fmessage-length=0 -Wl,-z,relro,--as-needed -mtune=cortex-a53 -march=armv8-a+crc -mlittle-endian -mfpu=neon-vfpv4 -mfloat-abi=softfp -mthumb -Wp,-D__SOFTFP__ -Wl,-O1 -Wl,--hash-style=gnu -Wa,-mimplicit-it=thumb -g`
- **coreclr-patched/Clang CMake** · CMAKE_CXX_COMPILER `/bin/clang++-22` · CMAKE_C_COMPILER `/bin/clang-22`
- **x86_64-package/GCC prep** · toolchain `&lt;undefined&gt;` · CC `&lt;unset&gt;` · CXX `&lt;unset&gt;` · rpm_CC `x86_64-tizen-linux-gnu-clang` · rpm_CXX `x86_64-tizen-linux-gnu-clang++` · -mthumb count 0
  · Optflags `-O2 -fno-inline-functions -g2 -gdwarf-4 -pipe -Wall -Wp,-D_FORTIFY_SOURCE=2 -fexceptions -fstack-protector-strong -Wformat-security -Wformat -fmessage-length=0 -Wl,-z,relro,--as-needed -feliminate-unused-debug-types --param=ssp-buffer-size=4 -fdiagnostics-color=never -m64 -march=nehalem -msse4.2 -mfpmath=sse -fasynchronous-unwind-tables -fno-omit-frame-pointer -g`
- **x86_64-package/GCC build** · toolchain `&lt;undefined&gt;` · CC `&lt;unset&gt;` · CXX `&lt;unset&gt;` · rpm_CC `x86_64-tizen-linux-gnu-clang` · rpm_CXX `x86_64-tizen-linux-gnu-clang++` · -mthumb count 0
  · Optflags `-O2 -fno-inline-functions -g2 -gdwarf-4 -pipe -Wall -Wp,-D_FORTIFY_SOURCE=2 -fexceptions -fstack-protector-strong -Wformat-security -Wformat -fmessage-length=0 -Wl,-z,relro,--as-needed -feliminate-unused-debug-types --param=ssp-buffer-size=4 -fdiagnostics-color=never -m64 -march=nehalem -msse4.2 -mfpmath=sse -fasynchronous-unwind-tables -fno-omit-frame-pointer -g`
- **x86_64-package/GCC CMake** · CMAKE_CXX_COMPILER `/bin/c++` · CMAKE_C_COMPILER `/bin/cc`
- **x86_64-package/Clang prep** · toolchain `clang` · CC `x86_64-tizen-linux-gnu-clang` · CXX `x86_64-tizen-linux-gnu-clang++` · rpm_CC `x86_64-tizen-linux-gnu-clang` · rpm_CXX `x86_64-tizen-linux-gnu-clang++` · -mthumb count 0
  · Optflags `-Os -fstack-protector -Wno-unknown-warning-option -Wno-unused-command-line-argument -Wno-narrowing -Wno-cast-function-type-strict -momit-leaf-frame-pointer -g2 -gdwarf-4 -pipe -Wall -Wp,-D_FORTIFY_SOURCE=2 -fexceptions -Wformat -Wformat-security -fmessage-length=0 -Wl,-z,relro,--as-needed -fdiagnostics-color=never -m64 -march=nehalem -msse4.2 -mfpmath=sse -fasynchronous-unwind-tables -fno-omit-frame-pointer -g`
- **x86_64-package/Clang build** · toolchain `clang` · CC `x86_64-tizen-linux-gnu-clang` · CXX `x86_64-tizen-linux-gnu-clang++` · rpm_CC `x86_64-tizen-linux-gnu-clang` · rpm_CXX `x86_64-tizen-linux-gnu-clang++` · -mthumb count 0
  · Optflags `-Os -fstack-protector -Wno-unknown-warning-option -Wno-unused-command-line-argument -Wno-narrowing -Wno-cast-function-type-strict -momit-leaf-frame-pointer -g2 -gdwarf-4 -pipe -Wall -Wp,-D_FORTIFY_SOURCE=2 -fexceptions -Wformat -Wformat-security -fmessage-length=0 -Wl,-z,relro,--as-needed -fdiagnostics-color=never -m64 -march=nehalem -msse4.2 -mfpmath=sse -fasynchronous-unwind-tables -fno-omit-frame-pointer -g`
- **x86_64-package/Clang CMake** · CMAKE_CXX_COMPILER `/bin/x86_64-tizen-linux-gnu-clang++` · CMAKE_C_COMPILER `/bin/x86_64-tizen-linux-gnu-clang`

### Viewer executable coverage

| Lane | Mode | ARM bytes | Thumb bytes | Mapping data | Unmapped | Ambiguous | Mapping source |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| GCC | — | — | — | — | — | — | — |
| Clang | — | — | — | — | — | — | — |

### Coreclr patch checks

- Unpatched Clang SOS diagnostic · reproduced.
- Patched package · GCC pass, Clang pass.

## HQ submission

HQ submits the file after the local build findings are resolved and PM approves the candidate. QB verification follows the HQ submission.

On the workstation, run `read_receipts.py gbs RECEIPT` to preview the section and add `--write-hq` to update this draft. The reader accepts the Native JSON file or a complete terminal packet. A detached packet needs `--sha256` from the original GBS packet header. Exit 3 marks an HQ blocker.

Use `read_receipts.py base RECEIPT CURRENT_BASE FIRST_BASE` to reconcile the architecture counts and list added and removed paths against `20261212T102359.603158Z`. The first baseline can also be reconstructed from the pinned original GCC armv7l full list with `--first-arm-qb`. The base reader accepts raw files or the existing Native export packets.
