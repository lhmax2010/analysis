# native-home QB build failure: analysis

**Package:** native-home 1.0.53, `//TIZEN_APP/[TV]/[Eden_Prj]/[INT]/NATIVEAPP/native-home/...@14573570`
**Affected build:** X24UL QB b146 / 19756146 (O2), 2231 packages: 2138 succeeded, 1 failed (native-home), 92 not built
**Compared with:** X24UL QB b344 / 19755344 (-Os rebuild), the same package built successfully

## 1. Summary

native-home does not fail in compilation. The Tizen Studio CLI (`tizen`, package sdk-core 6.5.0-2.1) runs every command under a fixed 1200-second (20-minute) timeout. The O2 build of native-home on the QB worker needed 21 min 04 s, so it was stopped at exactly 20 min 00 s and rpm reported `Bad exit status (%build)`. The successful -Os rebuild finished the same step in 19 min 49 s, only 11 s under the limit.

So the failure depends on build time and is intermittent: whether native-home passes depends on how fast the worker is at that moment. The O2 configuration is the more exposed of the two, because O2 compiles more slowly than -Os. The package source, the base, the build.conf and the LLVM kernel changes are not involved.

## 2. Evidence

### 2.1 The limit in the SDK CLI

In sdk-core-6.5.0-2.1 (installed into the native-home build root from tizen-10.1-base-standard_20261223.5), `/usr/tizen-studio/tools/ide/bin/tizen.sh`, line 153:

```
$RETRY_CMD $TIMEOUT_CMD 1200 eval "$EXEC"
```

`/usr/tizen-studio/tools/ide/bin/tizen` is a two-line wrapper that execs `tizen.sh`. native-home.spec line 412 calls it in %build:

```
tizen build-native -a %{__sdk_arch} -c gcc -C "$SDK_CONFIG" -- . -j 16
```

### 2.2 Timeline of the failed build (b146) and the successful build (b344)

Times are seconds since the start of the package build.

| Step | b146 (O2), FAILED | b344 (-Os), SUCCESS |
|---|---|---|
| Worker | A1401DKG, 2026-12-25 13:26:53 UTC | A1410LMG, 2026-12-25 09:40:35 UTC |
| `tizen build-native ... -j 16` starts | 149 s | 182 s |
| rpm: `error: Bad exit status from ... (%build)` | **1349 s = start + 1200 s** (make at [98%], ma_home objects) | none |
| make reaches `[100%] Built target ma_com.samsung.tv.csfs` | 1414 s (output still arriving after the error) | 1373 s |
| CLI `Total time:` | **00:21:03.946** | **00:19:48.846** |
| After the CLI | nothing (`%build` already failed) | `+ printf Release`, `+ exit 0`, `%install`, 4 rpms written (1485 to 1566 s) |

In b146, rpm reports the failure exactly 1200 s after `tizen build-native` started, while the compile is still at 98%. The make output then continues to 100% and the CLI prints its total time of 21:03.9. This is what a wrapper timeout produces: the command run by the CLI is ended at 20:00, rpm sees a non-zero exit status, and the output of build steps that were already running is still flushed to the log.

### 2.3 What is not the cause

| Candidate | Result |
|---|---|
| Compiler or source error | 0 compiler `error:` lines in both logs (259 warnings in each). |
| `Output path : .../Release (binary:null)` | Printed in both the failed and the successful build, so it does not cause the failure. |
| Toolchain or SDK difference | Same installed versions in both: sdk-core 6.5.0-2.1, sdk-rootstraps 4.5.0-5, SDK GCC 14.2 (`/usr/tizen-studio/tools/arm-linux-gnueabi-gcc-14.2`), gcc 14.2.0-1.14, cmake 3.31.2-1.15, binutils 2.43-1.14, app-signer 0.0.7-0. |
| "No such file" messages from the build-root setup scripts (e.g. `pkgmgr-label-initial-image.sh`) | Printed in both logs. The only error rpm reports is the %build exit status. |
| Package CL, base, build.conf | A local GBS build of native-home @14573570 with the same product repo (X24UL RELEASE_20261223.7) and build.conf (TIZEN_X24UL_build.conf@14565651) succeeds both on tizen-10.1-base-standard_20261223.5 and on tizen-10.0-base-dev-llvm-standard_20261225.1. |
| LLVM kernel / kernel module changes in the QB | native-home is an application built with the SDK GCC 14.2. It does not use the kernel, kernel-devel or any kernel module package. |

## 3. Why it is intermittent

The build-native step takes about 20 minutes on a QB worker, which is right at the limit:

- -Os on A1410LMG: 19:48.8, success.
- O2 on A1401DKG: 21:03.9, stopped at 20:00.

The spec requests `-j 16`, while the worker runs the build with `--define jobs 8`. The real build time therefore depends on the worker's load at that moment. Any QB that rebuilds native-home can hit the limit again, and O2 configurations more often than -Os.

## 4. Recommendations

1. **Short term:** rebuild the failed package or resubmit the QB. This usually passes when the worker is less loaded, but it cannot be guaranteed.
2. **Fix in the SDK CLI (sdk-core owner):** do not apply a fixed 1200-second timeout to `build-native`. Either remove it for builds, raise it well above the current build time, or make it configurable for builds in the build system.
3. **Alternative fix in native-home (package owner):** build without the 20-minute CLI wrapper, for example by running the CMake build that the CLI generates (`sdk-cmake-<config>`) directly in %build. Another option is to reduce the build time so it stays well below 20 minutes; this is only a workaround.
