# Lite latest-CL daily workflow · 11 December 2026

**The PRECEDENCE daily command at `7313349` is obsolete and must not be run.** Its historical bytes are unchanged. The team now uses the latest CL for the Lite base and HQ releases. A particular CL or shelf is used only when the team announces it. There is no daily Lite release to select.

## One Native paste block

PM reviews the updated dual-architecture command before the next run. Paste the entire file as one block in an interactive Native terminal. It verifies the embedded payload before running `/usr/bin/python3` 3.12 with the standard library. [Native command](native-latest-cl-dualarch-command.txt) · [Command SHA-256](SHA256SUMS) · [Embedded payload SHA-256](embedded-payload.sha256)

| Prompt mode | Operator input | Result |
| --- | --- | --- |
| `base` (default) | Absolute path to the GCC Lite QB full package list | Unpinned base and previous-day comparison |
| `base-x86` | Absolute paths to the GCC Lite armv7l and x86_64 full lists | Unpinned union, per-arch counts and previous-day comparison |
| `both` | Absolute paths to both full lists, plus the common QB UTC day | Baseline and QB-pair audit in the same new snapshot |
| `both-x86` | Both GCC full lists, the LLVM armv7l full list, and the common QB UTC day | Unpinned base union and armv7l QB-pair audit |
| `pair` | Same two lists and common QB UTC day | Only the QB-pair audit, not another base snapshot |
| `export` | An archived UTC timestamp, report filename, and optionally a numbered part | Bounded zlib+base64 terminal readback, no writes |

Use the **full** GCC list, such as the full list from QB 19619485, not its failed/passed subset. The parser accepts UTF-8 XML with either an enclosing element or a sequence of `<package revision="//depot/path/...@CL"/>` elements. It hashes the original bytes and records physical input lines, package elements, duplicates removed, distinct paths and CL conflicts. An empty or malformed package list is rejected, not archived as an empty baseline.

The QB 19619485 x86_64 list is `hq_alt_19619485__full_package_tizen_20261211.19619485_x86_64.xml` (5,377 bytes) under `/home1/chengkai/vd-tree/workspace/temp/lite-t0-20261211T133106Z/`. The receipt records its SHA-256 and input counts, each architecture's count of unique paths, and the number of shared paths. The armv7l-only modes retain the `534f08d` receipt and base format. The next daily run should show the 12 December dual-arch snapshot as its reference. [Recorded snapshot](baseline-20261212.md)

## Snapshot layout

All new files go directly under `/home1/chengkai/vd-tree/manifest/lite/<UTC timestamp>/`. No symlink is followed in the output directory chain or for an archived baseline. Snapshots and files are created exclusively. The command never overwrites, renames, deletes or migrates an existing entry. A failed partial run remains untouched and does not become a comparison baseline.

- `base-manifest.txt` is sorted and deduplicated. Every line is exactly one unpinned `//depot/path/...` scope. It comes from the GCC list even in `both` mode.
- `base-diff.tsv` lists added and removed scopes against the **latest complete base snapshot from an earlier UTC day**, including across skipped days. Same-day snapshots, pair-only reports, and partial runs are excluded. The receipt identifies the actual reference day and snapshot. If there is no eligible baseline, the report records `no_previous_day_baseline` with no added or removed counts. A change only to a resolved CL leaves the path diff empty.
- `qb-pair.tsv` lists every different resolved CL and each path unique to a lane, with both CL columns. Repeated identical records are deduplicated. Conflicting CLs for a single path are listed and prevent a parity pass even if both lanes have identical conflicting sets. The XML does not establish build date, so the receipt records the operator's common-day assertion separately from the comparison result.
- `receipt.json` is written last and includes the input SHA-256, output SHA-256 and counts, the previous snapshot if available, and any pair result.

The active `/home1/chengkai/vd-tree/manifest/lite/shelve-manifest.txt` stays separate and is never read, merged or changed by this command. It is empty for now; [the empty repo template](shelve-manifest.txt) is not copied automatically. Announced or LLVM-specific shelves use `//depot/path/...@CL` only in that separate manifest.

Exit `0` means the requested reports were written (or exported) and any requested QB source-parity comparison matched. Exit `2` means the request stopped on an input or archive error. Exit `3` means the QB lists did not establish source parity, with the full differences retained. The terminal prints short counts plus a bounded packet. Large reports can be returned by numbered parts using the same command's `export` mode.
