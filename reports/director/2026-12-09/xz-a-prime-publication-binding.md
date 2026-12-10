# Operator command · xz/liblzma A′ publication binding

The workstation could not connect to the private Product or Base repositories. Use this **read-only Native launcher for PM review**. It resolves A′ before running the already approved collector. It writes no files, performs no build or SDB call, and does not submit to GitHub.

- The resolver verifies A′ QB 37992109 / Product 19558630 / release 20261207.1 and the LLVM Base 20261113.1 listed in its build XML. It reads the exact `gbs.conf` repository order derived from those inputs, Product first and Base second, and checks both Primary metadata hashes.
- If one distinct ARM xz CLI and one liblzma package resolve, the launcher prints those rows as **publication-bound (gbs.conf repos), not installed-verified**, then fills the approved collector's arguments and runs it. If either repository is unreadable or the union has multiple versions, aliases, or conflicting checksums, it prints the candidates and holds before any collection.
- G's installed `xz` and `liblzma` **0:5.8.1-1.15** are embedded in the approved collector. C′'s two pinned live rows are **0:5.8.1-1.67** from same-boot RPM evidence. The query's absent epoch `(none)` is normalized to RPM epoch zero. [C′ RPM evidence](../../../artifacts/evidence/board/0013bh/37992127/4k-followup-20261210T080906Z/installed-xz-nevra.json)

Run the one command below. Paste the `A_PRIME_XZ_BINDING` line and, if the binding passed, the complete subsequent `XZ_BUILD_RECEIPT_ZLIB_B64` packet from BEGIN to END. For a resolution-only receipt, append `--resolve-only` to the last line before closing the subshell.

```bash
(
  set -euo pipefail
  cd /home1/chengkai/vd-tree/workspace/temp
  get() {
    local url=$1 expected=$2 data digest
    data=$(curl --proto '=https' -fsSL --connect-timeout 12 --max-time 45 "$url" && printf '.') || return 1
    data=${data%.}
    digest=$(printf '%s' "$data" | sha256sum) || return 1
    test "${digest%% *}" = "$expected" || { printf 'SHA-256 mismatch\n' >&2; return 1; }
    printf '%s.' "$data"
  }
  collect=$(get 'https://raw.githubusercontent.com/lhmax2010/analysis/79f77a578c5ac6945dce6bff254f676b1d34c4fe/artifacts/scripts/r0013bh/native-xz-nevra-receipt.py' 'ba16993d2953c52c9ff273c3a04edfa321521a1e4d00bc4cfacfe24d345b5712')
  resolve=$(get 'https://raw.githubusercontent.com/lhmax2010/analysis/958b7d91db516cb0ad3320d7dea83aa242e4fd56/artifacts/scripts/r0013bh/resolve-a-prime-xz-publication.py' '91a75d10f8014c5aab1b9f93ee0cc2e3d6f2555d0ad49629937cf995e4013232')
  timeout 470 nice -n 19 python3 -B -c "${resolve%.}" "${collect%.}"
)
```

A′ provenance printed by the wrapper takes precedence over the approved collector's generic `expected_installed` field name. The nominal GCC and Clang optimization levels are still a lead only. No package flag or performance cause is claimed.
