# Lite Base provider audit · 14 December 2026

**HQ handoff remains blocked.** In the verified GBS matrix, LLVM 10.0 Base
`20261113.1` plus Lite Product `19619485` could not resolve
`shared-mime-info` for libgio or `dbus` in either lane. Both patched coreclr
lanes and both x86_64 lanes passed. [GBS results](../hq_submission/README.md#local-gbs-results)

## Native audit for PM review

The single paste block reads the pinned GBS `summary.json` and all four
`gbs.log` files for libmm-common and tv-viewer, covering both lanes.
It retains the matching lines, hashes and any solver messages requiring
manual review. It also queries all active Preinstall, Required, Support
and VMinstall entries from the verified Lite Clang build.conf for armv7l
and x86_64. It includes the Clang/LLVM Keep entries and compiler-rt/libomp
as toolchain cross-checks. For armv7l cross-host packages the provider
architecture check expects x86_64 or noarch.

| Repo | Metadata source |
|---|---|
| LLVM 10.0 Base | `tizen-10.0-base-dev-llvm-standard_20261113.1` |
| GCC Lite 10.1 Base | `tizen-10.1-base-standard_20261210.3` |
| Lite Product | GCC Lite QB `19619485` |
| Regular Product | Retained `workspace/qb-evidence/38075781-20261211.1` |

HTTP reads go directly to the internal repo host with proxies and redirects
disabled. The audit checks the compressed metadata against repomd.xml,
reads Primary XML and uses Filelists XML when a capability is a file path.
It queries both RPM package names and declared provides and compares
version ranges with system librpmio. The report retains provider name, EVR,
architecture, provide constraint and metadata location. The repomd hashes
for LLVM Base and Lite Product are compared with the GBS receipt. Missing or
ambiguous mirror metadata is reported as unavailable. A retained mirror only
establishes coverage of its indexed contents. [RPM version API](https://rpm.org/docs/latest/api/group__rpmver.html)

The command performs no builds, downloads no RPMs and reads no P4 or OBS
state. It needs system Python 3.12 and librpmio. The `zstd` utility is used
only for a repo that advertises zstd-compressed metadata. It creates one
fresh `workspace/temp/lite-repo-coverage-*` directory for `coverage.json`.
To recover more numbered parts, use the same block in `export` mode.
[Paste block](native-repo-coverage-command.txt) · [Whole-command hash](SHA256SUMS) · [Embedded Python hash](embedded-payload.sha256)

## Base decision

The blockers rule out the tested LLVM 10.0 Base and Lite Product combination
as configured. The first LLVM Lite QB needs Base/Package inputs that resolve
the armv7l failures and deliver the required Clang/LLVM tools and runtimes on
both architectures. Which Base supplies those capabilities is pending the
Native provider receipt.

- If the GCC Lite 10.1 Base supplies the missing dependencies and an approved
  LLVM toolchain set, validate both architectures with that Base. The existing
  10.1 Base is then a candidate, and the migration depends on those results.
- If 10.1 supplies the missing dependencies and lacks the required toolchain,
  qualify a Lite LLVM-capable 10.1 Base or an equivalent vetted Base. Without
  an equivalent published input, OBS Lite migration steps 1–5 are on the
  critical path. The 10.1 migration stays in a separate Lite project.
- If metadata shows providers already present in the tested pair or reports
  gaps in both Bases, inspect the resolver selection or remaining gaps before
  choosing a Base. The regular Product mirror is evidence for comparison.

Render a complete repository packet on the workstation with
`/usr/bin/python3 -B lite/repo_audit/read_coverage.py coverage-transcript.txt`.
The result names eligible providers by repo, summarizes the 10.1 toolchain
coverage and records the conditional Base decision. Even complete metadata
coverage needs a dependency-resolution and GBS rerun before HQ handoff.
[OBS Lite migration steps 1–5](../README.md#llvm-101-base只写方案不执行)

## Other receipts

For the approved shelf-head audit, use the `forecast.json` packet with
`/usr/bin/python3 -B lite/shelf_mapping.py predict --packet forecast-transcript.txt`
to preview before updating the forecast. The supplied 14 December transcript
contains only the earlier date-gate stop. [Shelf audit procedure](../qb_plan/shelf-head-review.md)

For the coreclr TEST-ONLY shelf, retain the emitted header and the following
JSON line. Use the workstation manifest generator with the transcript and
`--gbs-sha256 6d5967b2086f016c704b95bc5d29ab3dcf7f3631fd56f0da4c41acb4342fd142`.
It verifies the receipt hash and emits one candidate line on stdout for PM
review. [Shelf manifest generator](../qb_plan/make_shelve_manifest.py)
