# First LLVM Lite QB · operator plan

Use GCC Lite QB **19641821** as the input template. Start after PM approves the
GBS recheck and HQ submits the reviewed Lite Clang build.conf. The operator
records the submitted depot identity and availability to QB.

| Input | GCC Lite QB 19641821 value |
|---|---|
| Product | `http://repos.vd.sec.samsung.net/priv/168.219.236.28:81/PRV/builds/b821/19641821/artifacts/TIZEN-26-Tizen-Lite-KantSU2e-RELEASE_20261215.2/` |
| Base | `http://repos.vd.sec.samsung.net/base/tizen-10.1-base/standard/tizen-10.1-base-standard_20261022.1/` |
| GCC build.conf | `//SHARED/PLATFORM_LICENSE/REL_BUILD_CONFIG/TV/TIZENPROD_Prj/TV/TIZEN_KantSU2e_build.conf@14404267` |
| External | 33 pinned scopes. [Exact list](../hq_submission/evidence/20261215/lite-gcc-qb-19641821-inputs.txt#L8-L41) |
| Shelve | `//TIZEN/[MAIN]/[BASE2026_Prj]/[INT]/VD_PKGS/glibc/...@14464283`. [Exact list](../hq_submission/evidence/20261215/lite-gcc-qb-19641821-inputs.txt#L43-L44) |
| Delete | Six scopes. [Exact list](../hq_submission/evidence/20261215/lite-gcc-qb-19641821-inputs.txt#L46-L52) |
| RPM Add & Delete | Three adds and eleven deletes. [Exact list](../hq_submission/evidence/20261215/lite-gcc-qb-19641821-inputs.txt#L54-L68) |

The GCC config from `@14404267` matches SHA-256
`878e6918fe497e0575479ebca509fad16b5a7949fd45d51f97dc7657dcbe458b`.
Replaying the reviewed recipe produced a byte-identical candidate with
SHA-256 `7513de109ccc82f96ccf984c09b0cecdbee192ae1610236a1950b6ae2d5cee65`.
The diff against the previously reviewed candidate is empty.
[Candidate provenance](../candidate/README.md) · [Input archive hashes](../hq_submission/evidence/20261215/SHA256SUMS)

## LLVM inputs and gates

1. Use Lite's own **10.1 Base 20261022.1** for armv7l and x86_64. Review the
   exact snapshot's Clang/LLVM and build.conf capabilities and the two-lane
   GBS results before opening the QB. [Base audit](../repo_audit/README.md) · [GBS recheck](../gbs_verify/README.md)
2. Use the PM-reviewed **latest-CL** base manifest with an unpinned
   `//depot/path/...` per package. Record its timestamp, SHA-256 and architecture
   counts. Copy the **External** pins at their listed CLs and in order.
   Copy the Delete list and signed RPM add/delete list verbatim.
   [Baseline procedure](../latest_cl/README.md)
3. The **Shelve** list has two entries, the inherited glibc shelf `@14464283`
   followed by the reviewed coreclr TEST-ONLY shelf. On the workstation,
   `make_shelve_manifest.py --qb-19641821 --gbs-sha256 APPROVED_SHA SHELF_RECEIPT`
   verifies the GBS receipt identity and previews the two lines. Record their
   SHA-256 for PM review. [Shelf kit](../coreclr-diagnostics/shelve_kit/README.md)
4. Record the HQ-submitted Clang build.conf revision and confirm the effective
   inputs with the operator. The regular-line forecast shelves are a fallback
   for actual Clang failures. [Fallback by scope and P4 head status](clang-build-fallback.tsv)

## Post-QB checks

Capture the job ID, Base and Product identities, effective build.conf revision,
resolved source CLs and failed packages by architecture. Compare results
against the GCC job, accounting for the two shelves, External pins and
latest-CL movement. Check the patched SOS RPM. For the viewer, record the
installed ELF path, build ID and ARM/Thumb byte counts if a binary is produced.
Use matching Build ID evidence for a stripped binary.
