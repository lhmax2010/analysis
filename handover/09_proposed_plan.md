# Next execution proposal

## Current queue · 11 December 2026

1. Retain the two same-CL no-outline rebuild publications before expiry (about 14 December). On the next attended board day, run Official 38075781 then Custom 38075783 under the accepted protocol. No outline flash. [Board-day kit](13_board_day_2026-12-11.md)
2. Review the pending U1 baseline packet for G and rebuilt Official. Investigate confirmed user-space exceptions only. No global forcing, and no HQ request before baseline confirmation. Any eventual build.conf change is HQ-submitted, not shelved. [PM review sheet](../reports/director/2026-12-09/u1-baseline-packet-review-sheet.md)
3. Await the actual shipped xz/liblzma build flags and CRC evidence. Keep the xz difference open without causal attribution. [Publication-binding request](../reports/director/2026-12-09/xz-a-prime-publication-binding.md)
4. Await the user's SSP basic vs strong decision and the kernel AutoFDO T0 output. Neither is a new acceptance result.


Round 0002 defines the active 18–20 November priorities. The retained table below provides background effort estimates. See the [current reply and task states](../comms/codex_to_claude/0002_reply.md) and [D-011 through D-020](../decisions/DECISIONS.md).

[Assumption/Memory: Codex estimates] These are effort ranges for planning, not approved start dates or elapsed-build guarantees. This handover starts none of them. 10.1 remains parallel subject to shared capacity.

| Priority | Task | Effort estimate | Dependencies / output |
|---|---|---|---|
| P0 | Reconcile current MLGO OBS status without re-submitting | 0.5 day review; build wait unknown | User runs existing status-only command; retain source revision, job and publication evidence |
| P0 | Finalize HQ ABI/PIC response and dual-path scope with Claude | 0.5–1 day | Existing 56-case matrix, shelf cases and nine-row planned acceptance set; no guessed affected count |
| P0 | Freeze current image/source provenance and accepted exception scope | 1–2 days review | Build manifest, actual installed identities and original source mapping |
| P1 parallel | 10.1 architecture-matched acceleration integration | 1–3 days engineering plus build time | Existing ARM compiler/RPM evidence, correct x86 plugin/model/runtime artifacts; no rerun of passed private smoke |
| P1 | Complete AVControl target/consumer acceptance | 1–2 days plus target windows | Static closure already passed; dynamic consumers, launch and workload behavior still open |
| P1 | Nine-row PIC first batch | 1–3 days initial audit; build wait unknown | Eight RPM entries and gst-ffmpeg internal inputs; validate used archive members, object paths and actual link routes |
| P1 | Thumb source-command attribution | 1–2 days initial focus | Recover106 roster, current Clang/Rust commands and known overrides; don't repeat received43RPM/28,004CU transfer |
| P1 | Official/Customized kernel experiment | 2–5 days setup/analysis plus builds/runs | Both toolchains published; same SR runtime; prove advisor use and match kernel config/source |
| P1/P2 | Remaining compiler/Global Options/LTO rows | Batch planning required | Full986 action ledger; qualify by source package and current evidence rather than bulk default edits |
| P2 | Visibility/ThinLTO/threshold/Outliner/linker/ICF/RELR | Per-candidate 1–3 days initially | Stable controls, ABI and target gates; then combined image regression |

## Existing immediate read-only command

```bash
python3 -B /home1/chengkai/vd-tree/workspace/temp/custom_mlgo_runtime_obs_launcher_aheozjvy/submit-runtime-obs100.py --status-only
```

[Verified: retained successful submission] This is the complete-runtime rev12 launcher. Do not use model-only revision11 upload commands. Save the returned status/report and update the tracker. Running this command is deferred to the next execution round/user, not performed during this export.

## Decisions/questions for Claude and user

1. Agree the definition of done and explicit allowed GCC/prebuilt/kernel/other-language exceptions; no arbitrary overall completion percentage until this denominator is fixed.
2. Confirm required suites, endurance duration, repetition count and performance/memory regression margins.
3. Review the dual-path proposal: regular-LTO IR fallback plus producer PIC validation/repair for native reuse. A generic native machine-code rewrite is not demonstrated and should not be promised as safe.
4. Confirm whether Friday's deliverable is design details rather than implementation/adoption. The current user request promises a proposal, not a tested global rollout.
5. Apply D-019. The former account is unavailable. Match the retained Thumb reproduction to current debug and compile-command evidence.
6. Confirm native-server resource limits before parallel heavy work. 10.1 logical parallelism does not require running simultaneous large jobs.

Record feedback in `comms/claude_to_codex/0002_*.md`; Codex will preserve it, respond with evidence and update `status/STATUS.md`, progress and decisions. User directions override both agents. Unresolved disagreements are escalated explicitly.
