# Lite Base provider decision · 15 December 2026

**Use Lite's own 10.1 Base for the first LLVM Lite QB.** All 85 armv7l
requirements from the failed GBS cases are Product capabilities. Every one
was absent from LLVM Base 10.0 `20261113.1` and GCC Lite Base 10.1
`20261210.3` and present in the retained regular Product mirror. The old
Lite Product `19619485` returned HTTP 404 during the audit.
[Verified provider matrix](coverage-20261215.md) · [Receipt hashes](../hq_submission/evidence/20261215/SHA256SUMS)

The audited GCC Lite Base 10.1 provides `clang`, `compiler-rt` and `libomp`
at `22.1.8-1.2` and `clang-accel-x86_64-armv7l` at `0.4-1.1`. Both audited
Bases provide every active Preinstall, Required, Support and VMinstall
capability, 85 for armv7l and 81 for x86_64. The publication indexes the
host-named accelerator RPMs as armv7l packages.

**OBS Lite migration is off the first QB's critical path.** Migration remains
the route for bringing the regular LLVM Base changes into Lite later. GCC
reference job `19641821` uses the distinct Lite Base snapshot `20261022.1`.
Check that snapshot and rerun both GBS lanes on the new Product before the
HQ handoff. [QB inputs](../qb_plan/README.md) ·
[OBS Lite migration steps 1–5](../README.md#llvm-101-base只写方案不执行)

## Base 20261022.1 recheck for PM review

The fixed read-only command checks the exact Base URL from QB `19641821`
using system Python and direct HTTP without a proxy. It verifies repodata on
both architectures and records providers, RPM versions and architectures for
the build.conf directives, Clang/LLVM Keep entries, compiler-rt and libomp.
It writes `coverage.json` in a new Native workspace directory and prints a
hashed packet. A provider gap or unavailable metadata yields exit 3 with a
receipt. The same paste block supports export of numbered parts.

[Native paste block](native-base-20261022.1-command.txt) · [Command hashes](SHA256SUMS) ·
[Embedded Python hash](base-20261022.1-payload.sha256)

On the workstation, `/usr/bin/python3 -B lite/repo_audit/read_coverage.py coverage-transcript.txt`
verifies and renders the result. [GBS Product provider gate](../gbs_verify/README.md)
