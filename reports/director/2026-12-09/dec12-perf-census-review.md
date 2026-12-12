# PERF installed executable census · PM review

The comparison covers GCC **37564293**, Official MLGO **38075781**, and Custom MLGO **38075783**. The command reuses the exact r0013i census and ARM classifier shipped at `30eb2a3fc30450a6eb1eefe4973bc1c46182e484`. It counts ARM `ET_EXEC` and `ET_DYN` ELFs across the platform and prd partitions, including embedded ELFs in the same TPK/WGT/ZIP scope, and excludes debug paths. Executable bytes are the sum of file-backed executable PROGBITS sections. Estimated A32 and the unclassified ELF count use the original mapping, conditional-word and dynamic-symbol rules. [26 November census evidence](../../../artifacts/evidence/native-run-r0013i-read-a0Pmc0-0013f-HgSjf0-0013g-nkPaPY-20261126.txt) · [Historical table](../../weekly/2026-11-27/draft-data.md#installed-executable-census-and-relr)

| Review item | SHA-256 |
| --- | --- |
| [Whole Native command](../../../artifacts/scripts/r0013bh/native-dec12-perf-census-review-command.sh) | `545532eb15ba84d38ec8144bde6a2dc8b10caeb38350b0bcbc6f916d7de82668` |
| [Census payload](../../../artifacts/scripts/r0013bh/native-perf-image-census.py) at `563045cff6b60a04eadc622621b9033588217675` | `3d811558cfb292a5d746a3582907d65bafb676d4394d112b5e54fd2c40745f9c` |

The launcher pins all seven historical helpers by commit and digest. Verify the full launcher file with its final newline. The Native operator can run the single launcher after PM review.

## Inputs and method check

The command checks the staged GCC `platform.img` SHA-256 against the historical pin `b6677a554fdd48adb44dff6c70929b530f2c5aa08b6f12961a2c6ef2335229eb`. It accepts the staged image under `usb/37564293/updateSU2E/` or directly under `usb/37564293/`. For each LLVM QB it verifies the retained PERF archive SHA-256, reads `data.img` or `do_not_use.img` and `systemrw.img` sizes from the tar headers, and extracts only `platform.img` from the archive. `IMAGE_BYTES` reports the three image file sizes before sparse expansion. [Exact retained archive paths and digests](../../../handover/13_board_day_2026-12-11.md#retained-perf-archives)

The reviewed EROFS reader comes from the exact vendor `erofs-utils-1.8.10-0.x86_64.rpm` used by the original GCC lane, SHA-256 `cec29e5084c1dbae2016620d3124d209584b63f45ce91726e74c16e4cd1e8a0e`. The command first checks the retained RPM cache at `pm0013-bce.qp4O4m` and the original GCC capture. Its fallback recovers the same package from the [permanent GCC Product repository](http://repos.vd.sec.samsung.net/products/tv/development/DO_NOT_DELETE/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261113.1/repos/product/x86_64/packages/x86_64/erofs-utils-1.8.10-0.x86_64.rpm). It verifies the package hash and identity before extracting and fingerprinting `fsck.erofs` and `dump.erofs`. All three images use this reader. The command depends only on the retained image inputs, the reviewed helper payloads, and the pinned reader RPM.

The historical rootless checks verify the GPT slices, vendor EROFS compression profile, fsck result, and dump-to-extraction inode count, including verified special-node skips. The GCC reads also recheck the historical sample hashes. `GCC_METHOD_CHECK` requires exactly **735,633,578 B** before scanning either LLVM image. It also prints the historic and observed ELF counts, A32 estimates and unclassified counts. `IMAGE_CENSUS` and the JSON keep the comparison scoped to platform plus prd. The data and systemrw figures are image file sizes.

## Workdir and verification

The command uses Native `workspace/temp/pm-dec12-perf-census.*`, one serial low-priority job, and the existing 50 GiB disk reserve. Its peak scratch holds one archive platform image, its expanded image when sparse, and one partition slice and extracted tree at a time. These temporary copies are removed when each stage exits. The JSON report, per-partition ELF ledgers, fsck logs and reader receipt remain. Return the `EROFS_READER`, `IMAGE_BYTES`, `GCC_METHOD_CHECK`, `IMAGE_CENSUS` or `IMAGE_HOLD`, and `NATIVE_RESULT` lines.

Workstation checks passed for launcher syntax and pinned helper hashes, reader identity and binary extraction from a local RPM fixture, both GPT partitions and ARM ELF totals on a synthetic image with fixture readers, archive size accounting, duplicate-member rejection, scratch cleanup, and the GCC failure gate. The production reader and three retained inputs await the Native receipt.
