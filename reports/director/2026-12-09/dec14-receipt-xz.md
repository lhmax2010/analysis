## Shipped xz/liblzma Base flags

| Lane | Component | Optimization | ARM/Thumb | SSP | LTO | Inline |
| --- | --- | --- | --- | --- | --- | --- |
| GCC 5.8.1-1.15 | xz | -O2 / -O2 -O2 (DWARF) | -mthumb / -marm (DWARF) | -fstack-protector-strong / -fno-stack-protector (DWARF) | Unrecorded | -fno-inline-functions / -fgnu89-inline -fno-inline-functions (DWARF) |
| GCC 5.8.1-1.15 | liblzma | -O2 (DWARF) | -mthumb (DWARF) | -fstack-protector-strong (DWARF) | Unrecorded | -fno-inline-functions (DWARF) |
| LLVM 5.8.1-1.65 | xz | -O2 -O2 (DWARF) | -marm (DWARF) | -fno-stack-protector (DWARF) | Unrecorded | -fgnu89-inline -fno-inline-functions (DWARF) |
| LLVM 5.8.1-1.65 | liblzma | Unrecorded | Unrecorded | Unrecorded | Unrecorded | Unrecorded |

Slash-separated entries are distinct recorded option sets. Each cell names its evidence source.

- LLVM · No release-bound OBS compile argv found in the logs queried
