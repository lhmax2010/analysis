# Monday PM review · S18 shelf head audit

Review the [single Native paste block](native-shelf-head-command.txt) and
[both command hashes](shelf-prediction.sha256) before giving it to the operator.
The audit is for Monday 14 December Pacific time or later, on Native
`chengkai@risc-v-Alienware-Aurora-R16`. The operator confirms PM approval and
an active `p4 login` at the audit prompt. The command uses `/usr/bin/python3`
and the Python standard library.

It reads the pinned armv7l snapshot and the retained x86_64 QB 19619485 full list.
The armv7l count and SHA-256 are fixed. The x86_64 byte count is fixed and its
SHA-256 is recorded at collection. The embedded S18 manifest is checked against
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

The first QB remains coreclr-only until PM decides. The audit makes no P4,
OBS or QB changes and writes no manifest files. [Forecast](predicted-shelves.md)
