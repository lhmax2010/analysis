## LLVM xz 5.8.1-1.65 · HOLD with conclusion

| Evidence | Result |
| --- | --- |
| Shipped source revision | `f3f92786fb40b2566cdb3be427b4bdb1` · shipped RPM DISTURL with exact release history |
| Matching spec | SHA-256 `1d991564916e731316a2858d2ac518a0f6634dc76b9052f7ff21d35f990c8c54` · uses `%{optflags}` plus `-fPIC` |
| Historical project Optflags | project configuration history does not predate the observed build window |
| Actual compile argv | OBS log lacks both source MD5 and exact shipped binary output |

The flag-bearing GNU C units in the LLVM xz executable are glibc startup objects.

| Startup unit | Linked executable | Recorded flags |
| --- | --- | --- |
| abi-note.c | xz | -O2 -O2 -marm -fno-stack-protector -fgnu89-inline -fno-inline-functions |
| init.c | xz | -O2 -O2 -marm -fno-stack-protector -fgnu89-inline -fno-inline-functions |

The historical project configuration starts after the 12 November build. The Clang optflags and compiler command lines for xz and liblzma remain unproven. This receipt does not resolve the measured xz regression. The OBS investigation is closed.
