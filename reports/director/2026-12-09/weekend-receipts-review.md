# Monday receipt preparation · PM review

The three Native jobs were started on 12 December and their receipts are due Monday. The workstation parser takes the operator's complete copied output or a file containing it. Each invocation emits one Markdown table set to stdout. [12 December image sizes](image-sizes-20261212.md) · [U1 options and TEST-ONLY prototype](u1-options.md)

From the repo root, run:

```bash
reader=reports/director/2026-12-09/parse-weekend-receipts.py
python3 "$reader" perf perf-receipt.txt
python3 "$reader" xz xz-receipt.txt
python3 "$reader" u1 u1-receipt.txt
```

The PERF table checks the Native method gate and the emitted GCC row against **735,633,578 executable bytes** before accepting LLVM census rows. It also renders the separate image byte-size lines when present. For xz and U1, paste the complete BEGIN, numbered PART and END lines, including both hashes. The xz table selects evidence per field for the xz CLI and liblzma, starting with build-ID-bound DWARF, then any recorded ELF switches, then release-bound LLVM OBS compile argv. The U1 table ranks up to 20 flips by LLVM ARM bytes and prints the returned local P4 build-file lines. Full evidence remains in the Native results.

Run the fixture suite with `python3 -B reports/director/2026-12-09/test_weekend_receipts.py`. The fixture tests cover valid receipts, held images, the GCC mismatch and ordering gates, both packet digests, missing parts, xz evidence precedence and release matching, and U1 ranking and source-line rendering. The packet tests use the original shared Native emitter. [Original weekend artifact SHA-256 manifest](https://github.com/lhmax2010/analysis/blob/c805ced768aad241d5f47298069b66d75bd4c687/reports/director/2026-12-09/weekend-12-14-SHA256SUMS)
