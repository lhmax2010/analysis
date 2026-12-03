**Fixture oFnRII result page (126e9f57…, verified by PM).** matrix.log ends right after the object `sha256sum`. fixture.sh line 56, `rpm -qf … /usr/lib/bfd-plugins/LLVMgold.so`, failed under `set -e`, which means that file is not owned by any package. Command 4's "REVIEW lld" stopped at the same file. Both failures have this one cause.



**Fixes:**

- In fixture.sh and read.py, record ownership as `OWNED <nevra>` or `UNOWNED`, never as a fatal error.
- Also record the file type (regular, symlink or hardlink, with link target and inode), size and mtime for both LLVMgold.so files.
- Make the lld PIE mechanism check independent of the plugin lines.
- Re-pin both commands for PM review. The plugin matrix and lld PIE result are still open.

**Packaging note for the operator's OBS LLVM package:**

- the driver's implicit `-plugin /usr/bin/../lib64/LLVMgold.so` doesn't exist on armv7l;
- `/usr/lib/LLVMgold.so` is owned by llvm-devel-22.1.8-9.1;
- `/usr/lib/bfd-plugins/LLVMgold.so` is unowned and has a different SHA (da0361e4… vs 0bc66d4d…).

Identify which build step places the unowned copy.
