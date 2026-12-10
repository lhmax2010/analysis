# U1 Native rerun · effective prep hook and A′ control

**Superseded.** Use the [rebuilt-Product command](u1-native-audit-rebuilt-product-review.md), which accepts the new URL and reads all Macros blocks in order.

The previous rerun (receipt SHA-256 `2b2f9ac112b128ba98f55b8313de826f2103647cedcd41a26e56cb6695a96c98`) passed the exact preimage/legacy-file and Base wrapper checks. The prep check failed because the build.conf and Base macro had different bodies. A’s Product Primary returned HTTP 404, so the exempt scan and GBS matrix did not run.

The PM confirmed that the build.conf definition at line 237 is effective. The revised audit preserves it byte for byte, inserts exactly one `%{?clang_force_incompatible}` line before `%{nil}`, and prints the result. No Base prep body or GCC warning call is copied in. The original build hook remains untouched.

The expected hook shape, with existing whitespace retained by the script, is:

```rpm
%__spec_prep_pre %{___build_pre}\
  export AR=%{__ar} RANLIB=%{__ranlib};\
  export CC=%{__cc} CXX=%{__cxx};\
  %{?clang_force_incompatible} \
%{nil}
```

The corrected diff remains **6 added / 2 removed**. The change drops the legacy patch’s five inserted prep-definition lines and adds one line to the existing body, leaving the other legacy changes intact. The audit also runs `rpm --eval '%{__spec_prep_pre}'` for a normal armv7l user-space package and an exempt kernel package. The probe supplies controlled tool-name values and verifies that the build-pre marker, both exports, and the selected force or unforce wrapper appear in order. It does not execute the expanded shell fragment.

The new publication and clone control is **Official A′ QB 37992109**, Product b630/19558630, release 20261207.1, Base 20261113.1 and build.conf revision `@14452507`. The audit pins the full `build.xml` SHA-256 `7b8658faf3c1da2ee420158f5f4ef20b748edba212916599db4855f6a357aba4` before reading Primary in GBS order, Product then Base. The A′ roster feeds the exempt scan and the pinned A′ Product URL feeds the GBS matrix. No fallback to the expired A publication. Unreadable Primary metadata holds; a missing advertised published build.conf is reported as not checked. The local preimage remains mandatory, and a fetched published build.conf that disagrees is a failure.

## One pinned command for PM review

The operator runs this on the Native Server only after PM approval. Existing isolated GBS and Thumb/ARM gates remain in force. Allow up to about 3.5 hours, including the GBS sudo workflow. Return the check table, printed effective hook/expansions and the complete `U1_VERIFICATION_ZLIB_B64` line. Nothing goes to HQ until every required row is PASS. The command neither submits to HQ/P4 nor pushes to GitHub, and it does not contact the board.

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
  get 37a502dbe39f3b5b030c7ebba609c34e4e7be049 artifacts/scripts/r0013bh/native-u1-audit-a-prime.py cd136cbfc65e2195cbda49ea874d4015d4974d7e33838819f37a9df8eb3d59d1 audit.py
  get 79f77a578c5ac6945dce6bff254f676b1d34c4fe artifacts/scripts/r0013bh/native-xz-nevra-receipt.py ba16993d2953c52c9ff273c3a04edfa321521a1e4d00bc4cfacfe24d345b5712 repo-helper.py
  get 2129156064fc80bfc4d2b4f28a2faf72f2edfb6b artifacts/patches/0013bh-night/U1.patch 6438b421b3db60672988c2dec0a533bb2271222441893e703856f4485595a95d U1-legacy.patch
  python3 -Bu "$w/audit.py" --work "$w" --legacy-patch "$w/U1-legacy.patch" \
    --repo-helper "$w/repo-helper.py" --build-budget-seconds 10800
)
```

The workstation passed a zero-fuzz fixture round trip, real RPM expansion for both cases, the exact retained A′ XML check, and the mocked repository/hold tests. This is not a Native or GBS PASS receipt. See the [current operator steps](u1-operator-followup.md).
