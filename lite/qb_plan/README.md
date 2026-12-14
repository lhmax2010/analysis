# First LLVM Lite QB · operator plan

Start after HQ submits the PM-approved Lite Clang build.conf and the operator confirms its submitted depot identity and availability to QB. The operator has no permission to submit build.conf. Keep the candidate SHA-256 `7513de109ccc82f96ccf984c09b0cecdbee192ae1610236a1950b6ae2d5cee65` with the HQ record. [HQ draft](../hq_submission/README.md)

The 14 December receipt confirms the SOS fix in both lanes. Libmm-common and the viewer stopped during dependency resolution. Base selection and the HQ handoff are on hold for PM's review of the provider audit. [Base decision](../repo_audit/README.md)

## Inputs and pre-QB checks

1. Take the PM-reviewed latest-CL base snapshot. Each base line is `//depot/path/...`, under the workmate's latest-CL rule. Record its timestamp, SHA-256, union count and armv7l/x86_64/shared counts. Check that the coreclr-diagnostics project is in the base. Retain the resolved revisions returned by QB for later comparison. [Baseline procedure](../latest_cl/README.md)
2. Confirm the Monday GBS receipt and PM's HQ decision, including both patched coreclr lanes, the unpatched Clang diagnostic and viewer ISA evidence. Record the submitted build.conf revision selected by QB. [GBS reader](../hq_submission/read_receipts.py)
3. Verify the pending TEST-ONLY shelf description, the spec edit and the SOS patch add. Use the shelf kit's receipt JSON or complete terminal transcript as input to the workstation generator `make_shelve_manifest.py`. The generator emits exactly one `//depot/path/...@CL` line for the verified coreclr shelf. Record the output SHA-256 and use that file as the separate shelf manifest after PM approves. [Shelf kit](../coreclr-diagnostics/shelve_kit/README.md)
4. Confirm the QB job uses armv7l and x86_64, the approved Lite repositories and the submitted build.conf. Inspect its effective inputs with the operator before launch.

Use the [regular-line shelf forecast](predicted-shelves.md) to triage likely Clang failures and compiler-selection gaps. The initial shelf manifest stays coreclr-only pending PM's decision.

## Post-QB checks

1. Capture the job ID, selected build.conf revision, full package and resolved-CL lists, and failures per architecture. The corrected GCC Lite QB `19619485` armv7l Build_Report lists one actual failure, `coreclr-diagnostics-8.0.547301-37`. Confirm the LLVM run builds the shelved coreclr package and emits a binary RPM. Review every other LLVM failure against the corrected GCC report and capture the corresponding first error.
2. Compare the resolved source lists and classify changes driven by the coreclr shelf and any latest-CL movement. Use paired same-day GCC/LLVM lists where available. Record the two snapshot times and differences when the only GCC reference is the older `19619485` job.
3. Spot-check the installed main `org.tizen.tv-viewer` ELF from its armv7l RPM. Record the precise installed path, build ID, ARM and Thumb mapped bytes, and unmapped bytes. A stripped binary can use symbols from the same build ID. Compare actual mapping against the GBS receipt and the GCC reference when available.
