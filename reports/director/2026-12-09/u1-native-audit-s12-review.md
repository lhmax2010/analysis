# U1 Native rerun · PM review

**Superseded for U1.** The A publication is unavailable. Use the [effective-hook audit pinned to A′](u1-native-audit-a-prime-review.md).

The first run returned packet SHA-256 `474f84ca24df1369c6c65c17d0490a99a3afb5edccef4e94d38b539baf8028af`. It reported a missing legacy copy and missing retired identity inputs. The Base wrapper availability check passed. The operator reports restoring the expected preimage and creating the exact legacy copy. The rerun must independently check both.

- Restored preimage SHA-256 `98690f234ec8b79c728ae624f3ea91b12e6db5d918c70cfacb277d798dc95e03` and restored legacy SHA-256 `3a518bc75e55fcd7198711a63225c0d5295b4e89044796e40a7bb4a8d557e4f4`. The audit still reproduces the legacy patch in a private directory with zero fuzz and compares its exact 10-added/2-removed output byte for byte.
- A QB 37864535 is bound to its retained `s12/build.xml`, the 20261130.2 release and publication job 19486357. The XML verifies the Product release/job behind the previously pinned route, Base 20261113.1, and `@14452507`. No dependency on `identity.json`, retained `published-build.conf`, or `rpm-identities.tsv`.
- The audit checks both Primary metadata lists in GBS order, Product then Base. It keeps every observed version in the applicable repository. Either repository being unreadable is a hold. The Product spec completeness gate remains in force. Base-only names are available to the scanner and build matrix; unmatched Base-only names are reported separately.
- If the advertised published build.conf can be read, its digest must match the preimage. If unavailable, the receipt says it was not checked. The local pinned preimage and exact in-place hook checks remain mandatory.
- No change to the prep-hook composition, RPM/Lua probes, exempt scan, Base package check, or isolated GBS/Thumb/ARM checks. An HQ submit will eventually be required for a **new test-only build.conf**. Nothing goes to HQ before every required row passes and the PM reviews it. The shared build.conf and tv-viewer spec are unchanged.

## One pinned command for PM review

Run on the Native Server **after PM approval**. The command writes only to a new private directory in the Native workspace, reads the published repositories and retained inputs, and runs the existing isolated GBS matrix. Allow up to about 3.5 hours. GBS can use its approved sudo workflow. No board commands, no HQ or P4 submission, and no GitHub submission. Return the PASS/FAIL/HOLD table and the full `U1_VERIFICATION_ZLIB_B64` line.

```bash
(
  set -euo pipefail
  cd /home1/chengkai/vd-tree/workspace/temp
  w=$(mktemp -d "$PWD/pm-u1-audit.XXXXXX")
  mkdir "$w/tmp" "$w/cache"
  export TMPDIR="$w/tmp" XDG_CACHE_HOME="$w/cache" LC_ALL=C
  get() {
    local rev=$1 path=$2 expected=$3 target=$4
    curl --proto '=https' -fsSL --connect-timeout 12 --max-time 90 \
      "https://raw.githubusercontent.com/lhmax2010/analysis/$rev/$path" -o "$w/$target" || return 1
    printf '%s  %s\n' "$expected" "$w/$target" | sha256sum -c -
  }
  get 925d1d047350665d97a3f86cbb43fe390803c8ca artifacts/scripts/r0013bh/native-u1-audit-s12.py dd4eb78413b2c73c3a1cf0547d45e2490250e0fd63acbec81d94a3375e7a39b8 audit.py
  get 79f77a578c5ac6945dce6bff254f676b1d34c4fe artifacts/scripts/r0013bh/native-xz-nevra-receipt.py ba16993d2953c52c9ff273c3a04edfa321521a1e4d00bc4cfacfe24d345b5712 repo-helper.py
  get 2129156064fc80bfc4d2b4f28a2faf72f2edfb6b artifacts/patches/0013bh-night/U1.patch 6438b421b3db60672988c2dec0a533bb2271222441893e703856f4485595a95d U1-legacy.patch
  python3 -Bu "$w/audit.py" --work "$w" --legacy-patch "$w/U1-legacy.patch" \
    --repo-helper "$w/repo-helper.py" --build-budget-seconds 10800
)
```

Workstation checks passed on local fixtures for XML binding, Product-before-Base priority, unavailable and corrupt Primary metadata, and the optional published build.conf cases. Nine existing audit functions were confirmed unchanged. This is not a Native PASS receipt.
