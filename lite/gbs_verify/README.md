# Lite Clang local GBS recheck · GCC QB 19641821 inputs

Both lanes use Product `19641821` and Lite 10.1 Base `20261022.1`. GCC
uses the SHA-verified Lite GCC `@14404267` config. Clang uses the reviewed
candidate with SHA-256 `7513de109ccc82f96ccf984c09b0cecdbee192ae1610236a1950b6ae2d5cee65`.
[QB input pins](../qb_plan/README.md)

Before P4 source staging or any build, the command checks the exact Product
armv7l Primary RPM metadata for eligible `dbus` and `shared-mime-info`
providers. If either is missing, it prints the missing capability and stops.
The provider check uses the recorded Product repomd. The receipt includes
providers and end-of-run metadata hashes. [Base capability check](../repo_audit/README.md)

The five cases are libmm-common, org.tizen.tv-viewer, unpatched
coreclr-diagnostics, SOS-patched coreclr-diagnostics and x86_64 capi-base-common.
They keep the exact P4 scopes from the verified 14 December receipt. The
audit records immutable per-file P4 head revisions during staging. Each
variant uses one local source commit in both lanes. The patch is embedded
and SHA-verified. [Previous GBS matrix](../hq_submission/README.md#local-gbs-results)

PM reviews the paste block and both hashes before operator execution. The
block uses system Python and direct internal repo connections. Build mode
requires an existing P4 ticket and may request sudo for GBS. One build runs at
a time in fresh per-lane GBS roots under Native `workspace/temp/`. The
receipt records RPMs, diagnostics, timings, compiler evidence and viewer ELF
mapping when available. Export mode returns numbered packet parts.
[Native paste block](native-gbs-command.txt) · [Command hash](SHA256SUMS) ·
[Embedded Python hash](embedded-payload.sha256)
