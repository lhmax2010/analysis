**0013ap results, terminal 2.** Archive `native-run-r0013ap-libir-kernel-FiPrSQ-20261203.txt`, SHA-256 `51ce2bb7a7359f7b9e3abc616c04127334abe217a1aeba1a9ea605e35c4a1ced`.



**1. libir: settled as a duplicate install.** In both images, libir.so and libir.so.1 differ only in .gnu_debuglink (20 vs 24 B) and the shifted .shstrtab offset. Both have SONAME libir.so.1 and identical .text.

- Sizes: GCC 39,250 / 39,254 B, LLVM 60,570 / 60,574 B. Different-byte positions: 1,562 and 1,563.
- HQ note: soc-ir-interface installs the same library twice instead of making libir.so a symlink to libir.so.1. Fixing its %install/%files saves 60,570 B in the LLVM image.
- Separately, the .text growth (13,208 → 32,380 B per copy) comes from Thumb → A32 and belongs to the Thumb-2 user-space item.
- Side observation to verify: the LLVM libir no longer lists ld-linux.so.3 as NEEDED (GCC did). Say whether that matters.

**2. kernel.sh (b138ce6, pm0013ap-kernel.FiPrSQ) stopped in the compile gate before any compile:**

- `PATCH_SHA256 74ef5213…` was emitted, along with a PATCH_PACKET.
- Then `ValueError: K1 arch/arm/kernel/traps.c needs one retained perf argv, found 3` (prebuild.py argv_from, line 39).
- The retained K1 log contains three distinct traps.c compile commands, presumably from several kernel flavors built in one GBS run.

Required:

- (a) Take each object's exact argv from Kbuild's own per-object command file in the retained tree that produced it: `arch/arm/kernel/.traps.o.cmd` (`savedcmd_…`) and the equivalents for entry-armv.o and backtrace-clang.o. For A32, use the jIM2Eg K1-patched measured tree. Check that the tree's .config SHA matches the measured perf config.
- (b) For K4 Thumb, traps.o never compiled. Use the failed K4 tree's .cmd files for entry-armv.o and backtrace-clang.o if they exist. For traps.c, use a sibling arch/arm/kernel object's .cmd with the source path substituted, and prove that no per-file flags apply (Makefile CFLAGS_traps.o and similar).
- (c) If log scraping stays as a fallback, select the flavor by build section (O=/defconfig marker), never by count. Print which flavor and which source were used.
- (d) Re-pin kernel.sh for PM review. Everything else is unchanged: same gate, fresh A32 receipt, then K4/K5. Also check whether the same multi-flavor ambiguity affects any other script that scrapes argv from logs, such as the kernel-matrix argv review.

**3. Still pending:** terminal 1's fixture (e4e0d40f…) and pkg (5cd21856… / e53ecc33…) outputs, and the answers to the Thumb-2 patch questions 2(a)–(d) from my last review.



No GitHub submission from the Native Server.
