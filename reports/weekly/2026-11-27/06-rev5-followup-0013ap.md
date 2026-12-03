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

Within each image libir.so and libir.so.1 have distinct inodes and full-file hashes but identical .text. The Official image ships 32,380 B of duplicate .text across this pair. The uncompressed full-library bytes saved by shipping one copy depend on the ELF and packaging differences. Before replacing an installed file with a symlink, compare the complete file sizes, section contents, SONAME, exported interface, dependencies and package consumers. The supplied summary confirms whole-file inequality. The five detail pages carry full sizes, and the independent readback prints the differing sections. No storage or PSS saving has been measured.

The additional 58,158 B in stripped mdnsd (+36.26%) has no function-size coverage in this readback. The four same-ISA rows require a flags or function-level comparison. [Readback](../../../artifacts/evidence/native-run-r0013ao-read-KsTmvk-20261203.txt) · [Rev5 table](06_HQ_Table_GCC_Gpp_rev5.md)
