# U1 Native rerun · rebuilt A′ Product

The prior Native receipt `3cf3470e64a3f7f5918d1ba7770b6a877a3284122c4c4e9e3985f59300f3e3d2` passed the exact-file, Base-wrapper and corrected-hook checks. It returned corrected config SHA-256 `2702040cd03dd8d3ed9aeaa409a4c27ceadf340b0564c28a5935855219266ff9` and a **6-added / 2-removed** diff. The RPM gate expected one Macros block and failed. The then-pinned A′ build.xml returned HTTP 404, so the dependent gates held.

The new audit joins one or more `Macros:` … `:Macros` bodies in file order, after the Base macros. It prints `U1_MACROS_BLOCKS` with the count and the block/file-line locations of `%__spec_prep_pre` and each `clang_force_*` definition. All five wrapper-selection probes and both effective-prep probes are unchanged. The exact-file and in-place edit gates remain unchanged.

Pass the **new URL from the unchanged rebuild of A′ QB 37992109** with `--product-url`. The audit checks its `builddata/build.xml` for the pinned LLVM Base 20261113.1 and `TIZEN_KantSU2E_Clang_build.conf@14452507`. It prints `U1_PRODUCT_IDENTITY` with the release, publication job and observed XML SHA-256. The supplied Product and the verified Base are read in that order. Either repository being unreadable holds the rerun. The optional published-config check, the kernel/exempt scan and isolated GBS gates are unchanged.

## One pinned command for PM review

Once the rebuild publishes and the PM approves this command, run on the Native Server and paste the **rebuilt** Product URL at the prompt. Do not reuse the expired URL. Allow about 3.5 hours for the existing audit and GBS workflow. Return the check table, the two JSON lines above, the printed hook and RPM expansions, and the full `U1_VERIFICATION_ZLIB_B64` line.

```bash
(
  set -euo pipefail
  cd /home1/chengkai/vd-tree/workspace/temp
  read -r -p 'Rebuilt A′ Product URL: ' product_url
  test -n "$product_url"
  w=$(mktemp -d "$PWD/pm-u1-audit.XXXXXX")
  mkdir "$w/tmp" "$w/cache"
  export TMPDIR="$w/tmp" XDG_CACHE_HOME="$w/cache" LC_ALL=C
  get() {
    local rev=$1 path=$2 expected=$3 target=$4
    curl --proto '=https' -fsSL --connect-timeout 12 --max-time 90 \
      "https://raw.githubusercontent.com/lhmax2010/analysis/$rev/$path" -o "$w/$target" || return 1
    printf '%s  %s\n' "$expected" "$w/$target" | sha256sum -c -
  }
  get 73278fc83b6e7437e4556c822c71f7a7b2134ab5 artifacts/scripts/r0013bh/native-u1-audit-rebuilt-product.py b93774cae3d85909415e86b6fd62361c7eb7dcda752fd1d9286c01696c2cd27d audit.py
  get 79f77a578c5ac6945dce6bff254f676b1d34c4fe artifacts/scripts/r0013bh/native-xz-nevra-receipt.py ba16993d2953c52c9ff273c3a04edfa321521a1e4d00bc4cfacfe24d345b5712 repo-helper.py
  get 2129156064fc80bfc4d2b4f28a2faf72f2edfb6b artifacts/patches/0013bh-night/U1.patch 6438b421b3db60672988c2dec0a533bb2271222441893e703856f4485595a95d U1-legacy.patch
  python3 -Bu "$w/audit.py" --product-url "$product_url" --work "$w" \
    --legacy-patch "$w/U1-legacy.patch" --repo-helper "$w/repo-helper.py" --build-budget-seconds 10800
)
```

The workstation tests used a two-block fixture with the prep definition and the force-option definitions in different blocks. A later definition won, all seven real RPM probes passed, and the diff stayed 6+/2−. Repository fixtures passed the supplied-URL binding and both hold paths. Those are not Native/GBS PASS receipts. No HQ or GitHub submission from Native. Nothing goes to HQ until every gate passes and the PM reviews the evidence.
