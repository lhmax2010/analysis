# 0013aw · PM review packet · 4 December 2026

The 4 December table at 830bfa4 is PM-accepted, including all eight archive kernel deltas. The Wednesday table carries the five image columns forward. Open board metrics have a dash. [Accepted Friday table](../../reports/weekly/2026-12-04/verified-results.md) · [Wednesday working table](../../reports/director/2026-12-09/verified-results.md) · [PM decision](../claude_to_codex/0013aw_review.md)

## SSP result

The pinned native estimator ran against Official 37777148. Three completed source packages supply **four of the six** randomly drawn loss paths. All four regained an undefined dynamic stack-fail reference after the change to strong SSP. All four weak baselines qualified against the shipped image. [Estimator output](../../artifacts/evidence/0013aw/impact-readback.txt)

| Source package | Drawn path | Strong − weak .text | Regained |
| --- | --- | ---: | --- |
| coreutils | /usr/bin/pathchk | +200 B | Yes |
| coreutils | /usr/bin/tac | +272 B | Yes |
| app-context-mgr-parser | /etc/package-manager/parserlib/libroot-app-parser.so | +72 B | Yes |
| nnstreamer-misc | /usr/lib/gstreamer-1.0/libgstjoin.so | +108 B | Yes |
| pam-modules-extra | /usr/lib/security/pam_warn.so | — | Open |
| libgrpc | /usr/lib/libupb_base_lib.so.44.1.1 | — | Open |

**Provisional loss-stratum estimate.** If the four observed paths represent the 596 losses, the estimated recovery is 596 and the mean linked .text cost is +163 B per loss path, or +97,148 B in that stratum. Both assume that unfinished draws resemble completed draws. With both outstanding outcomes still unknown, the completed six-path recovery estimate could be 397, 497 or 596, rounded to whole paths. Sampling uncertainty is additional. Under simple random sampling without replacement from 596, the conservative two-sided 95% interval spans **134–596** paths: invert the hypergeometric tails for each possible completed count (4, 5, 6 of 6) and take their union. Both coreutils draws belong to the same completed build. The original estimator keeps the design estimate open until completion. The other stratum has 0/6 measured, so the full-image .text cost is open.

| Completed run | Package ELFs | Image-qualified | Total package .text change |
| --- | ---: | ---: | ---: |
| [16rVbB coreutils](../../artifacts/evidence/0013aw/16rVbB-package-impact.json) | 93 | 92 | +28,480 B |
| [VKr4hd app-context-mgr-parser](../../artifacts/evidence/0013aw/VKr4hd-package-impact.json) | 3 | 2 | +1,852 B |
| [jDqY15 nnstreamer-misc](../../artifacts/evidence/0013aw/jDqY15-package-impact.json) | 1 | 1 | +108 B |
| **Total** | **97** | **95** | **+30,440 B** |

All three complete TABLES tars match their emitted SHA-256. The original exporter omitted package-impact.json from the tar. The three JSONs above were separately exported and hash-checked. The original attachment is byte-identical, SHA-256 `39bda489f4f11d3bd57fe6948c0a2dc04264eb95f8447e0d674958ca2f626eea`. The retained libgrpc failure transcript contains the first of its 21 pages and identifies five of the 11 mismatches by name. [Attachment](../../artifacts/evidence/native-run-r0013au-phase3-ssp-pairs-20261204.txt) · [Archive hashes](../../artifacts/evidence/0013aw/SHA256SUMS)

## Source gates and launch order

- **Phase 3.** iRn9jx stopped before compilation. The source manifest identifies the affected Markdown file as `utf8`, with 8,045 expected and 8,048 staged bytes. Git ancestry and the pinned input manifest show that 651b1a5 already included the `-B 0` stager. Its post-stage BOM check only ran in explicit legacy mode. The new worker checks in both modes and strips a leading EF BB BF only when the remaining size and MD5 match fstat. The default print uses `-B 0`. An explicit unsupported-option error on an empty initial stage permits a legacy print. Other errors stop staging. The retained receipt qualifies the actual correction on rerun. [Source receipt](../../artifacts/evidence/0013aw/iRn9jx.tar) · [P4 gate](../../artifacts/scripts/r0013ap/p4-gate.py.txt)
- **libgrpc.** The readlink bytes for `../../protos/helloworld.proto` are 29 bytes, MD5 `64982acbd7b093dd9ad15936cc1b8e3e`. Appending a single LF gives 30 bytes and depot MD5 `89ae30bbabb7082342134f489fb7e249`. The same calculation reproduces both digest pairs for `../include/grpc` and `../include/grpcpp`. The gate uses lstat and hashes the exact readlink bytes plus one LF without dereferencing. Regressions reject a regular file, a different target of equal length, a trailing space, CR or literal extra LF. All 11 links must qualify before GBS. [Regression](../../artifacts/scripts/r0013ap/tests/p4-gate.py)
- **PAM.** The new selector checks the Official extracted ELF against the pinned parity census, matches path and file digest to the PQnb3T owner/version table, reads each candidate binary RPM's NEVRA and SOURCERPM, and compares SHA-256 and GNU build ID of its actual pam_warn.so to the image. A single matching version is required. Both candidates and the selected version are written to pam-source-receipt.json and included in TABLES. The native receipt will determine whether 1.18 or 1.46 qualifies. [Selector](../../artifacts/scripts/r0013aw/pam.py.txt)
- **Product.** The native returns validate the 37936861 dependency Product 20261203.4 on LLVM Official Base 20261113.1. The SSP shipped-ELF reference remains 37777148. The queue uses one attended native terminal, the existing P4 ticket and sudo keepalive, the low-priority worker and its disk/memory admission checks. Allow hours per build. The first job is bluetooth-frwk-service, followed by PAM and libgrpc, the estimator, and then the original 0a0b30b roster. [Queue](../../artifacts/scripts/r0013aw/queue.sh)

**PM review command** · worker 56a443c, queue 8f7d297. Run on the Native Server.

~~~bash
(
set -eu
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013aw-launch.XXXXXX"); cd "$d"
p=8f7d2975af6c3e5eee3c64837cd111b1ccad4789
curl -fsSL --retry 4 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013aw/queue.sh" -o queue.sh
printf '%s  queue.sh\n' bea8ddc8ef7e3cb49a4cafd23b853ef058856ad79bd1674294cea751ae41a847 | sha256sum -c -
bash queue.sh
)
~~~

The full output and numbered page commands remain in the native queue directory. Each printed NATIVE_RUN contains dispatch.py.txt: `python3 -B /path/to/NATIVE_RUN/dispatch.py.txt page 1` prints the first page, with the page number advanced through the printed count. The Phase 3 packet also records the default/strict linker argv and errors for readback.

## Board

SDB returned an empty device list on the workstation. B is first after reconnect and verification of **all five** physical flash archive receipts (SHA-256 and byte size) and confirmation that the GCC archive is QB 37564293. Archive member sizes supply A–D partition rows. The Mon 7 → Tue 8 Dec soak is 12 h on the better measured B/D image. G gets 12 h Tue 8 → Wed 9 Dec. Choosing between B/D requires their measurements before the Monday soak starts. If D is still unmeasured, the selection remains open for PM. A–D keep the original archived QBs for board work. [Five-archive collector](../../artifacts/scripts/r0013av/images.py) · [PM schedule](../claude_to_codex/0013aw_review.md)
