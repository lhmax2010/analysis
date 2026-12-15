# Class-A Clang build fallback · 15 December 2026

The fallback contains 780 exact-path Clang build-fix shelves from the 930-shelf
forecast. Of these, 479 are at head, one is at head with adds, and 300 require
rebase or conflict review. Each row retains the regular CL, exact depot scope,
head status and change rationale from the verified receipt and S18 catalog.
[Fallback TSV](clang-build-fallback.tsv) · [Full forecast](predicted-shelves.md) ·
[Receipt hashes](../hq_submission/evidence/20261215/SHA256SUMS)

The filter uses class A and the catalog's build-fix purpose. It excludes the
tracked GCC compiler-selection cohort, descriptions that replace hard-coded
GCC with the environment's compiler, GCC compatibility follow-ups and the
catalog's optimization, compatibility and review categories. It puts shelves
currently at head or at head with adds first. Review only against observed
LLVM failures. Recheck P4 head before using an individual shelf.
