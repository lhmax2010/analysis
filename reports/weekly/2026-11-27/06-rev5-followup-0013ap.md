# HQ 06 rev5 · growth and packaging evidence, 3 December

GCC 37564293 and Official LLVM 37777148 have 57 matched paths in 22 of the 27 packages. Their aggregate .text is 13,784,988 → 13,298,286 bytes (−486,702 B, −3.53%). The installed-file comparison counts both libir paths. The following measurements are per file.

| File | GCC .text (B) | Official .text (B) | Delta (B) | GCC → LLVM mode |
|---|---:|---:|---:|---|
| libir.so | 13,208 | 32,380 | +19,172 | Thumb → ARM |
| libir.so.1 | 13,208 | 32,380 | +19,172 | Thumb → ARM |
| libfconfigd_grpc_wrapper.so | 47,352 | 78,204 | +30,852 | Thumb → ARM |
| usb_gpio_toggle | 392 | 596 | +204 | Thumb → ARM |
| fconfigd | 61,272 | 63,260 | +1,988 | Thumb → Thumb |
| mdnsd | 160,412 | 218,570 | +58,158 | Thumb → Thumb |
| libcapi-stt-wrapper-tv.so.0.3 | 6,672 | 7,400 | +728 | Thumb → Thumb |
| libcapi-voice-source-manager-tv.so.0.1 | 15,284 | 17,156 | +1,872 | Thumb → Thumb |

Both libir files switched to A32 and grew 145.15%. The three largest positive matched symbol deltas in each file were t_ir_read_thread_soc (1,392 → 3,352 B), t_ir_read_thread_ext (1,176 → 2,632 B) and t_irb_thread (1,728 → 2,756 B). The A32 gRPC wrapper accounts for 30,852 of feature-config-daemon’s 32,840 additional bytes. Route these four paths to the user-space Thumb-2 investigation. The per-package ISA selection and optimization flags remain unresolved because build commands were unavailable for all seven investigated packages. A32 correlates with the growth. Its isolated contribution requires a matched rebuild.

FiPrSQ confirmed identical runtime sections and SONAME libir.so.1 within each image. The unversioned and versioned regular files occupy 39,250 / 39,254 B on GCC and 60,570 / 60,574 B on LLVM. Only .gnu_debuglink has different section contents (20 / 24 B), shifting .shstrtab by four bytes. In soc-ir-interface, install libir.so as a relative symlink to libir.so.1 and preserve both package paths. This removes 60,570 regular-file bytes on LLVM before filesystem compression and symlink overhead. Count both copies in the measured image. A separate cross-image change drops the direct ld-linux.so.3 NEEDED entry. Executable PT_INTERP still selects the loader. Runtime memory and consumer binding impact were not measured. [Native sections and dependencies](../../../artifacts/evidence/native-run-r0013ap-libir-kernel-FiPrSQ-20261203.txt)

The additional 58,158 B in stripped mdnsd (+36.26%) has no function-size coverage in this readback. The four same-ISA rows require a flags or function-level comparison. [Readback](../../../artifacts/evidence/native-run-r0013ao-read-KsTmvk-20261203.txt) · [Rev5 table](06_HQ_Table_GCC_Gpp_rev5.md)

### org.tizen.webserver · Official-configuration N5 replay

In the source-verified baseline, 129 of 134 non-probe Clang invocations explicitly requested `-O0`; five had no explicit level. The 77 Clang CU records in the four installed RPM paths all show `-O0`. The package also links a bundled SQLite built by GCC 14.2.0 at `-O0 -g3 -fPIC`. The identical 3,278,724-byte object (including debug information) supplied both baseline and treatment. With `-Os` on the Clang CUs, aggregate .text over the same four paths, including the unit-test RPM, went from 1,696,540 to 1,433,372 B (−263,168 B, −15.51%). The production build log was unavailable; the measured scope is the controlled replay. ABI review and board runtime results remain open. [Final link and member hashes](../../../artifacts/evidence/0013at/sqlite-members.txt) · [N5 readback](../../../comms/codex_to_claude/0013at_reply.md)

PGkEE0 reproduced the aggregate .text reduction and passed the package canary. SQLite contributed an identical 1,101,644 executable-section bytes in the input object for each lane. The package row is recorded as MEASURED_ABI_REVIEW. [Worker receipt](../../../artifacts/evidence/0013at/PGkEE0-terminal.txt)
