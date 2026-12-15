# Monday PM review · S18 shelf head audit

PM approved the [single Native paste block](native-shelf-head-command.txt) from
`f98b0ad`. Confirm [both command hashes](shelf-prediction.sha256) before execution.
The audit is for Monday 14 December Pacific time or later, on Native
`chengkai@risc-v-Alienware-Aurora-R16`. The operator confirms PM approval and
an active `p4 login` at the audit prompt. The command uses `/usr/bin/python3`
and the Python standard library.

The 15 December run completed. The verified forecast covers all 930 S18
shelves. It reports 845 class A, 75 class B and 10 class C. Across A and B,
528 are at head, two are at head with adds, and 390 require rebase or
conflict review. The class-A Clang build fallback excludes compiler-selection,
GCC follow-up and optimization work.
[Forecast](predicted-shelves.md) · [Fallback rows](clang-build-fallback.tsv) ·
[Receipt hashes](../hq_submission/evidence/20261215/SHA256SUMS)

It reads the pinned armv7l snapshot and the retained x86_64 QB 19619485 full list.
The armv7l count and SHA-256 are fixed. The x86_64 byte count is fixed and its
SHA-256 is recorded at collection. The workstation reader checks that hash
against the 12 December receipt. The embedded S18 manifest is checked against
the 930-line historical SHA-256 and supplies the matched regular shelf CLs.

The command uses only `p4 -G describe -S -s` and `p4 -G files`, in batches.
For every A/B shelf, it records the shelf file's depot path, action and base revision
alongside the visible head revision, head change and head action. An edit/delete
base below head is flagged for rebase review. A conflicting add or deleted head
is flagged for conflict or history review. Moves, integration actions, absent
records, permission failures and out-of-scope files need manual review. For
an add, `add_no_visible_head` means the server explicitly reported no file at
that exact visible path. It gives no evidence about files hidden by protections.

The file comparisons are point-in-time checks across batched queries. Newly
rebased or replaced shelves can appear at head. Recheck any selected shelf
close to QB creation. A B result covers only the regular path. Compare its
patch and target against Lite separately.

The command creates a unique directory under
`/home1/chengkai/vd-tree/workspace/temp/lite-s18-shelf-audit-*`.
It prints a compact `forecast.json` packet for the workstation reader.
`head-detail.json` retains all per-file results and P4 errors. To retrieve
more packet parts, use the same reviewed paste block in `export` mode and
give the workdir basename, artifact name and `PACKET_NEXT_PART` value.
Save the packet pages for each artifact in a separate transcript. The runtime
is dominated by P4 queries and contains no builds, board activity or GitHub writes.

On the workstation, run `/usr/bin/python3 -B lite/shelf_mapping.py predict --packet forecast-transcript.txt`
to verify and preview the A/B/C counts, full candidate table and shelf freshness.
Add `--write-plan` after review to update the forecast. The reader validates the
packet SHA-256, the S18 and Lite roster identities, and the known counts of
2,242 armv7l, 43 x86_64 and 39 shared paths.

The first QB plan retains glibc and the coreclr TEST-ONLY shelf. The audit makes no P4,
OBS or QB changes and writes no manifest files. [Forecast](predicted-shelves.md)
