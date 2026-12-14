# 14 December Native receipts

The raw transcript matched SHA-256 `a862c2c115c77d4f4cc44da6a524830c25d97b7f85201fad0666184559ca1e7e`. Both decoded JSON SHA-256 values matched their packet END records. [Verbatim transcript](../../../artifacts/evidence/0013bh/dec14/native-20261214-receipts.txt) · [xz packet](../../../artifacts/evidence/0013bh/dec14/xz-base-flags.json) · [U1 packet](../../../artifacts/evidence/0013bh/dec14/u1-installed-flips.json)

## Installed U1 join

Of 108 Product flip packages, five have at least one byte-identical ELF under an expected path, 33 have no expected ELF path in the image ledger, and 70 have expected paths with different ELF bytes. The five exact package matches cover eight unique image ELFs and **4,968,752 classified ARM bytes**. The same eight have **4,962,294 estimated A32 bytes** by the historical PERF method. This is the exact-package match subset. The Product provider search will account for the remaining candidate paths independently of their nominal package names. [Rendered exact-match subset](dec14-receipt-u1-installed.md)

The December Official PERF totals equal the November Official 37777148 totals. Those aggregates do not establish package provenance. The next pass matches the image ELF SHA-256 against every retained 38075781 Product RPM, including variant packages. It accounts for installed ISA using the PERF ledger for every target path.

## Shipped xz Base flags

The repaired reader recovered GNU build-ID-matched producers with zero DWARF holds. GCC liblzma recorded the standard `-O2 -mthumb -fstack-protector-strong -fno-inline-functions` set in 79 GNU C units, and GCC xz in 20. LLVM liblzma has 79 Clang units with version-only producers. LLVM xz has 19 version-only Clang units and two GNU C units with the recorded `-O2 -O2 -marm -fno-stack-protector -fgnu89-inline -fno-inline-functions` set. That set matches the two exceptional GNU C units in the GCC xz executable. It identifies those two GNU C units. The LLVM Clang units' flags remain unrecorded. [Rendered flag table](dec14-receipt-xz.md)
