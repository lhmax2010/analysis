# Lite latest-CL daily workflow · 11 December 2026

**The PRECEDENCE daily command at `7313349` is obsolete and must not be run.** Its historical bytes are unchanged. The team now uses the latest CL for the Lite base and HQ releases. A particular CL or shelf is used only when the team announces it. There is no daily Lite release to select.

## One Native paste block

PM reviews [the complete replacement command](native-latest-cl-command.txt) and both hashes in [SHA256SUMS](SHA256SUMS) before the operator runs it. Paste the entire file as one block in an interactive Native terminal. It verifies the embedded payload before running `/usr/bin/python3` 3.12 with the standard library. There are no repository, P4, OBS, SDB, or publication service calls.

| Prompt mode | Operator input | Result |
| --- | --- | --- |
| `base` (default) | Absolute path to the GCC Lite QB full package list | Unpinned base and previous-day comparison |
| `both` | Absolute paths to both full lists, plus the common QB UTC day | Baseline and QB-pair audit in the same new snapshot |
| `pair` | Same two lists and common QB UTC day | Only the QB-pair audit, not another base snapshot |
| `export` | An archived UTC timestamp, report filename, and optionally a numbered part | Bounded zlib+base64 terminal readback, no writes |

Use the **full** GCC list, such as the full list from QB 19619485, not its failed/passed subset. The parser accepts UTF-8 XML with either an enclosing element or a sequence of `<package revision="//depot/path/...@CL"/>` elements. It hashes the original bytes and records physical input lines, package elements, duplicates removed, distinct paths and CL conflicts. An empty or malformed package list is rejected, not archived as an empty baseline.

## Snapshot layout

All new files go directly under `/home1/chengkai/vd-tree/manifest/lite/<UTC timestamp>/`. No symlink is followed in the output directory chain or for an archived baseline. Snapshots and files are created exclusively. The command never overwrites, renames, deletes or migrates an existing entry. A failed partial run remains untouched and does not become a comparison baseline.

- `base-manifest.txt` is sorted and deduplicated. Every line is exactly one unpinned `//depot/path/...` scope. It comes from the GCC list even in `both` mode.
- `base-diff.tsv` lists added and removed scopes versus the **latest complete base snapshot from the immediately preceding UTC calendar day**. When there is no such snapshot, the report records `no_previous_day_baseline`; it does not substitute an older day or treat the entire current list as added. A change only to a resolved CL does not alter this report.
- `qb-pair.tsv` lists every different resolved CL and each path unique to a lane, with both CL columns. Repeated identical records are deduplicated. Conflicting CLs for a single path are listed and prevent a parity pass even if both lanes have identical conflicting sets. The XML does not establish build date, so the receipt records the operator's common-day assertion separately from the comparison result.
- `receipt.json` is written last and includes the input SHA-256, output SHA-256 and counts, the previous snapshot if available, and any pair result.

The active `/home1/chengkai/vd-tree/manifest/lite/shelve-manifest.txt` stays separate and is never read, merged or changed by this command. It is empty for now; [the empty repo template](shelve-manifest.txt) is not copied automatically. Announced or LLVM-specific shelves use `//depot/path/...@CL` only in that separate manifest.

Exit `0` means the requested reports were written (or exported) and any requested comparison matched. Exit `2` means the request stopped on an input or archive error. Exit `3` means the QB lists did not establish source parity, with the full differences retained. The terminal prints short counts plus a bounded packet. Large reports can be returned by numbered parts using the same command's `export` mode. The actual Native QB paths and listings remain to be supplied by the operator.
