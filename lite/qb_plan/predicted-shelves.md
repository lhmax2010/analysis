# Predicted regular-line shelves for the first LLVM Lite QB

S18 contains 930 regular-line shelves. The recovered manifest matches SHA-256
`c89e2317911e12a9725e81e63c9cc9b9aa8ec8d04f1dfb85a4609f083deb6736`.
The [shelf catalog](regular-shelf-catalog.json) records every CL and its regular-line reason.
It joins S18 comments to the historical tracker, curated shelf cases and the 27-package HQ inventory.

Class A means the regular shelf scope exists in Lite on at least one architecture.
Class B means a case-sensitive package name matches a different Lite depot path.
Class C means neither lookup matched. The mapper checks the tracked package name
and the regular scope leaf against the Lite scope leaf and any name in the QB record.
The armv7l baseline has path names only. Same-name matches need source review.
Each class counts shelves, and a Class B shelf can list multiple Lite paths.

The [first QB plan](README.md) stays coreclr-only pending PM's decision.
A regular shelf at head still needs applicability review. An at-head Class B
result describes the regular depot path and gives no freshness evidence for the Lite path.
See the [27 compiler-selection cases](gcc-hardcoded-review.md) and [25 Base changes](base-inheritance.md).

## Membership pending the Monday receipt

| Class | Shelves |
|---|---:|
| A · Exact path | Pending |
| B · Same name | Pending |
| C · Absent | Pending |

The workstation has S18 and supporting history. The exact Lite armv7l and x86_64
rosters are on Native. Armv7l is the 2,242-path first snapshot
`20261212T102359.603158Z` with SHA-256
`2fad7003ad5b211d6e6991126c6c29b39af5622af974e31f954564dc8fd9814b`.
The retained x86_64 full list is from QB `19619485` and is 5,377 bytes.
Its confirmed SHA-256 is `91d3434bca6afdae3b95fc4f46f9adc09c6a8d686c47806708736257b1db00fc`.
The receipt reader expects 43 x86_64 and 39 shared paths.

The [Native audit](shelf-head-review.md) returns a verified receipt containing the full membership.
Run `/usr/bin/python3 -B lite/shelf_mapping.py predict --packet forecast-transcript.txt --write-plan`
on the workstation to populate this report with the full A/B table, counts and the head result for each candidate.
With workstation copies of both rosters, use `predict --arm base-manifest.txt --x86 qb-x86.xml`
for the same table with P4 status pending.

## Proposed review order

1. **Exact-path build fixes.** Review the first QB candidates against Lite head and the first LLVM diagnostics.
2. **Same-name build fixes.** Confirm source identity and port the fix when the Lite source still needs it.
3. **Compiler-selection checks.** Verify the 27-package cohort at Lite head to catch builds that silently use GCC.
4. **Compatibility and unclear cases.** Review ABI, dependency and behavior changes with evidence from Lite.
5. **Optimizations and experiments.** Defer these to a later QB.

## Evidence

- S18 manifest reconstruction from retained `all-cl-descriptions.tsv` in the 17 November handover.
  The path-and-CL bytes match the historical S18 hash. The catalog stores the input hashes.
  [Native manifest capture](../../artifacts/evidence/native-run-r0004-20261118.txt)
- The curated tracker identifies runtime or ABI cases separately from compile failures.
  The description-derived reason and classification are triage evidence.
  [Curated shelf cases](../../artifacts/shelf-cases.csv) · [Historical tracker](../../artifacts/historical-tracker)
