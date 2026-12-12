# Regular LLVM Base changes · Lite inheritance review

Both Lite verification lanes use the same LLVM Base snapshot
`tizen-10.0-base-dev-llvm-standard_20261113.1` as the regular r10 line.
For the first LLVM Lite QB, inheritance assumes QB uses the same Base and
resolves the relevant RPMs from it. The older GCC Lite QB used GCC 10.1 Base.
This review combines the 16 rows in Base changes §2.1, the five setup rows in §2.2,
the two HQ build configuration rows in §3 and the r9/r10 additions in the November increment.
[Base changes](../../artifacts/historical-reports/base-changes-part-01.md) ·
[November increment and verified r10 identity](../../artifacts/historical-reports/Clang_Fix_Evaluation_Daily_Increment_1114.md)

| # | Regular change | Coverage from shared LLVM Base | Lite handling |
|---:|---|---|---|
| 1 | elfutils r2 · terminated backend register strings | Inherited by Base consumers on both arches. | No separate shelf. |
| 2 | gdb r2/r3 · enum constexpr fixes | Inherited by Base gdb. | No separate shelf. |
| 3 | vdcoreclr-diagnostics r2/r3 · disasm and DAC void-pointer casts | Inherited by the Base package `vdcoreclr-diagnostics`. | Product `coreclr-diagnostics` 8.0.547301 is a separate source. Use the SOS TEST-ONLY kit after the GBS gate. |
| 4 | binutils r2 · `arm-none-eabi` linker target | Inherited in the Base linker. | Verify the selected linker for a product bare-metal stage if one fails. |
| 5 | binutils-armv7l r2 · same target in the armv7l build root | Inherited when the build root uses the shared Base provider. | Check provider before considering a product workaround for `armelf`. |
| 6 | clang-contrib r1 · optional `clang-force-options` package | Base makes the opt-in layer available. | Keep first QB on the reviewed candidate without U1 forcing. |
| 7 | gcc-contrib r2 · restore `set_build_flags` and add optional force hook | Inherited in the Base macros. | Confirm expanded flags in each real build root. The optional hook only acts if defined. |
| 8 | LLVM r5 · Clang Requires compiler-rt and libomp | Inherited in the Base RPM dependency metadata. | Check provider resolution if a package still cannot link OpenMP, sanitizers or coverage. |
| 9 | gcc-contrib r3 · stop presetting LDFLAGS in spec pre-hook | Inherited in the Base macros. | Preserve the candidate hook and check actual environment in GBS. |
| 10 | LLVM r6 · `-D_FILE_OFFSET_BITS=64` in `clang.cfg` | The historical Base driver configuration carries the change. | Keep the reviewed omission from Lite build.conf. Inspect the deployed driver's config or expanded invocation to establish the effective macro. |
| 11 | python3 r2 · project compiler and Clang ARM `-marm` workaround | Inherited in Base Python. | Keep the package-local QEMU workaround where relevant. |
| 12 | unzip r2 · pass `CC` to upstream make | Inherited in Base unzip. | No separate shelf. |
| 13 | sdk-core r2 · LLVM 22 Studio plug-in and rootstrap choices | Base provides the updated SDK package. | Confirm a Lite TPK build selects the LLVM SDK and corresponding rootstrap when used. |
| 14 | sdk-core r3 · build ID and debugger in LLVM SDK plug-in | Inherited when that plug-in is used. | Check a Lite TPK ELF build ID if the QB builds one. |
| 15 | LLVM r7 · driver default linker build ID | Inherited by the Base compiler. | Spot-check a product ELF if a package overrides the driver/link path. |
| 16 | jsoncpp r2 · C++20 header fix | Inherited through Base `jsoncpp-devel`. | Verify header provenance when Lite consumes a prepacked SDK rootstrap. |
| 17 | Base project config r1 · Clang defaults and dependency/flag wiring | Applies to OBS builds of Base. | Lite Product QB requires HQ's separately submitted, reviewed Clang build.conf. |
| 18 | qemu_aggregate r2 · QEMU tools 9.2 | Shared Base can supply the recorded QEMU build environment. | Check the actual GBS and QB provider if an emulation-only failure occurs. |
| 19 | LLVM r2 · LLVM 22, OpenMP patch and MLGO models | The r10 Base is the successor toolchain and carries the available capability. | Defer package-specific MLGO enablement to a later QB. |
| 20 | LLVM r3 · intermediate QEMU_RESERVED_VA change | Superseded in the same Base by r4. | No Lite product action. |
| 21 | LLVM r4 · remove QEMU_RESERVED_VA setting and use Ninja | Reflected in the Base LLVM build history. | No Lite product action. |
| 22 | HQ 10-09 · remove CCC_OVERRIDE_OPTIONS and broad warning suppression | Product build configuration change. | Keep the Lite candidate's reviewed warning policy and use package-level fixes. |
| 23 | HQ 10-19 · restore standard linker flags to Optflags | Product build configuration change. | The Lite recipe ports the toolchain flag wiring. Verify the effective options in the build root. |
| 24 | LLVM r9 · Non-PIC LTO fallback | Capability is in the Base toolchain lineage. | Keep formal build fixes separate from experimental fallback shelves. No first-QB optimization. |
| 25 | LLVM r10 · GNU-ld plugin-default/-O4 handling and PIE configuration | Lite uses the r10 provider for this QB. | Verify effective driver and link defaults in that provider when relevant. Optimization changes stay deferred. |
