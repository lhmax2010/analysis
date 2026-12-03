**Addendum: command 2 (read.sh 1b5dd4c, pm0013ao-inspect.KsTmvk) results.** Archive the attachment byte-for-byte, SHA-256 `9759b0956dcc6a729f4faff96c414c8a05d5999cff56b001134a67518b6c9a10`. DETAILS d159edf4… has 5 parts; the operator returns them via PAGE_COMMAND.



**1. lld PIE is settled as copy relocations.** All 12 outputs are ET_DYN with no issues.

- abs, rel and mov: `R_ARM_COPY` of pm_data into the executable's .bss (section 28).
- writable: dynamic `R_ARM_ABS32` in writable data.
- tls: a local pm_tls definition.
- pic: no provider relocations.

Record it as: lld PIE accepts these non-PIC inputs through copy relocations, not TEXTREL; shared outputs reject them. Add a Phase 3 note: `-z text` won't catch copy relocations in PIEs, so if PIE copy-relocation exposure matters, track it separately, for example with `-z nocopyreloc` as a separate measurement.



**2. Plugin provenance is resolved, so correct the packaging note.**

- `/usr/lib/bfd-plugins/LLVMgold.so` is a symlink to `/emul/usr/lib64/LLVMgold.so` (ELF64 x86-64, da0361e4…). The `clang-accel-x86_64-armv7l-0.4-2.4` postinstall creates it, and its preuninstall removes it. It is intentional accelerator wiring, not a stray copy.
- `/usr/lib/LLVMgold.so` is ELF32 ARM, owned by llvm-devel-22.1.8-9.1.
- The defect is the driver's implicit `-plugin /usr/bin/../lib64/LLVMgold.so`, which doesn't exist in the root. An accelerated x86-64 ld.bfd also needs the x86-64 plugin, not the ARM one. qemu-accel exports `CLANG_NO_LIBDIR_SUFFIX=1` via /etc/profile, which apparently doesn't reach the rpmbuild driver.
- Re-check the driver patch (driver-pass-llvmgold-to-gnu-ld-by-default) against the accelerated-root case and propose the fix. One option is to not pass an explicit plugin when bfd-plugins auto-load applies.
- In the fixture matrix, also test `-flto -fuse-ld=bfd` with no explicit plugin (BFD auto-load), next to the explicit-path routes.

**3. HQ growth attribution.**

- Instruction-set change Thumb → ARM: libir.so and libir.so.1 (13,208 → 32,380), libfconfigd_grpc_wrapper.so (47,352 → 78,204), usb_gpio_toggle (392 → 596). Attribute these rows to the A32 build of those packages under LLVM and link them to the Thumb-2 user-space work item. Name the per-package mechanism that selects A32 (spec or build.conf flags, -marm, or per-file pragmas) where the evidence allows.
- Same ISA: mdnsd +36% (Thumb in both, stripped), fconfigd, capi-stt-wrapper-tv, capi-voice-source-manager-tv. These are still open; build flags were unavailable for all seven packages.
- libir.so and libir.so.1: distinct files with the same .text, so a duplicate shipped copy. Put both points into the HQ 06 notes.

No GitHub submission from the Native Server.
