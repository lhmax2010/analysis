Thank you for the measurement. We agree with the conclusions: the static reduction is real, and with this protocol a used-memory difference is not established. Our own data and the next step:

**1. Same picture on KantSU2e (clang 22.1.8 + LLD + MLGO vs product kernel, 3 valid boots per image)**
- Kernel text −4.15 % (8505K → 8152K in the boot `Memory:` line), close to your −4.11 % on X24UL.
- MemTotal +316 kB on both boards. The boot `Memory:` line explains it: reserved 21292K → 20960K (−332 kB) and init 404K → 388K (−16 kB); the System RAM range in `/proc/iomem` is identical. The same line on X24UL should close your MemTotal hypothesis (+248 kB).
- Kernel-side counters (Slab + KernelStack + PageTables + Percpu) plus loaded modules changed by −0.5 MB and +1.1 MB on the two boards. The larger idle Mem Used differences (−8.5 MB, −20.6 MB) came from user-space PSS of apps with the same version, i.e. run-time state, so we did not attribute them to the kernel either.
- Loaded modules: with the module unwind tables discarded (vdlinux shelve with the `module.lds.h` rule) the clang modules use 57 KB less than the GCC modules; with the tables, 360 KB more.

**2. Boot-to-boot variation.** These are the controls we use (even with them, idle Mem Used still varies by 10–40 MB between boots of one image, so we compare medians of 3 valid boots and kernel-side counters separately):
- a settle phase after flashing: warm reboots with network until two consecutive boots show no app-version change (CSSP and CSAccount self-update in the first minute);
- in every measured boot, outbound network blocked except the debug connection, and the TV source switched to an empty HDMI input, so no update, stream or decoder runs;
- memory sampled 5 times between 600 and 900 s, each after `echo 3 > /proc/sys/vm/drop_caches`; median per boot, 3 valid boots per image;
- a boot is invalid if any non-kernel process uses more than 10 % of one core in the CPU windows, or if a package is installed after isolation.

We can share the procedure and the collector if you want to use it on your board.

**3. Confounds.** In a kernel-and-modules swap on the same image, user space is unchanged, so the base cmake default does not enter this measurement. What remains is compiler (clang 20 → 22.1.8), linker (GNU ld → LLD), MLGO model and the module source shelves.

A note on the modules: in this QB the external modules are built with clang (tztv-kernel-devel builds them with `LLVM=1`). 79 of the 212 `.ko` have the same md5 on both sides; could you share that list? They should be prebuilt objects or packages that were not rebuilt (the QB built 2138 of 2231 packages).

**4. Official vs custom MLGO.** We agree it needs a matched baseline. Your base does not yet contain the Multi-Select model, so we will build it on our LLVM OBS base: the same clang 22.1.8 + LLD, the same base, vdlinux CL and shelves, and only the MLGO model differs (official vs custom; MLGO off as a third reference if the build allows it). Static sizes first, then board measurements (kernel micro-benchmarks, idle memory with the protocol above). We will send the results.
