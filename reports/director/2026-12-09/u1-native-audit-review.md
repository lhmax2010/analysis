# PM review · U1 in-place hook correction and xz rerun

**U1 command superseded.** Use the [A′-bound Native rerun](u1-native-audit-a-prime-review.md). The old command below is retained for the first-run record.

## U1 verification · do not send to HQ or queue U1 yet

The earlier U1 patch is now a **legacy input only**. Its first prep-hook definition is overridden by the existing later definition in the original build.conf. The verifier checks the exact preimage and the operator's legacy output, then composes a separate **`TIZEN_KantSU2E_Clang_U1_build.conf`** in a new private directory. It removes the inserted prep block, edits the existing line-237 body in place, and preserves its content. A byte-for-byte hook comparison, the expected old **10 added / 2 removed** diff, and corrected **6 added / 2 removed** diff are separate checks. A mismatched original and Base body is a failure, not permission to replace it.

The destination for an eventual HQ request is `//SHARED/[TizenBuild_Prj]/[INT]/buildconf/tizen/TEST/migration/10.0/TV/TIZEN_KantSU2E_Clang_U1_build.conf`. The shared config is not edited. The script can render a local HQ draft only when all gates pass, and does not submit, shelve or queue anything.

### One pinned Native command for PM review

Run only after review. It verifies both helper hashes, the legacy patch hash, and the real file bytes. It prints the original and Base hooks, wrapper expansion results for five contexts, and the gate table. It reads the pinned A/Bases and local source paths. Local GBS activity and all generated artifacts stay in isolated roots under the Native workspace. [Tizen GBS build reference](https://github.com/Samsung/tizen-docs/blob/master/docs/platform/reference/gbs/gbs-build.md). No direct sudo, SDB, GitHub submission, or HQ/P4 mutation. The GBS lane is serial on one CPU with one build thread, requires at least 50 GiB free before each isolated root, and has a three-hour build budget. Return the table and `U1_VERIFICATION_ZLIB_B64` line. If the complete corrected config does not fit the packet, keep it in the printed private directory and report that it was not returned.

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
      "https://raw.githubusercontent.com/lhmax2010/analysis/$rev/$path" -o "$w/$target"
    printf '%s  %s\n' "$expected" "$w/$target" | sha256sum -c -
  }
  pin=79f77a578c5ac6945dce6bff254f676b1d34c4fe
  get "$pin" artifacts/scripts/r0013bh/native-u1-audit.py 22f82f514caaaed0c05bb72dc23db17681f2738d755db38803727a999b098df7 audit.py
  get "$pin" artifacts/scripts/r0013bh/native-xz-nevra-receipt.py ba16993d2953c52c9ff273c3a04edfa321521a1e4d00bc4cfacfe24d345b5712 repo-helper.py
  get 2129156064fc80bfc4d2b4f28a2faf72f2edfb6b artifacts/patches/0013bh-night/U1.patch 6438b421b3db60672988c2dec0a533bb2271222441893e703856f4485595a95d U1-legacy.patch
  python3 -Bu "$w/audit.py" --work "$w" --legacy-patch "$w/U1-legacy.patch" \
    --repo-helper "$w/repo-helper.py" --build-budget-seconds 10800
)
```

A true missing exemption calls for review of each matched spec and an allowlist adjustment for confirmed kernel objects. A proven user-space build/ISA failure calls for inspection of the failing package's real compile command and a reviewed exemption or `clang_force_disable` if necessary. Rerun before preparing the HQ request. Missing logs, ambiguous objects or source gaps are not passes. The workstation passed a reconstructed-context patch test and real RPM/Lua wrapper tests, not the exact Native-file or GBS gates.

## xz read-only correction

The PM decoded the previous packet with SHA-256 `4aab783b63f81e0d628664c3f818d0c37680ba018012dc9f99f8287019d0b2a5`. All three lanes held in the original lookup. The replacement searches Product and Base, accepts xz/liblzma aliases, and resolves candidates by installed name, epoch, version, release, architecture and source RPM. It refuses missing or ambiguous exact matches. G's two pins come from its validated installed RPM inventory. A′ and C′ pins must come from their installed-board evidence, not a historical image or the newest repository version.

### One pinned read-only Native command for PM review

Add a separate `--installed 'QB|NAME|EPOCH|VERSION|RELEASE|ARCH|SOURCE.src.rpm'` array entry for each *actual* installed xz CLI and liblzma provider row on A′ and C′. Leave the array empty if those receipts are not yet available. The command then returns the candidate lists and a hold for unbound lanes, rather than making a selection. No files, SDB, builds or GitHub submission. Paste the full bounded packet.

```bash
(
  set -euo pipefail
  cd /home1/chengkai/vd-tree/workspace/temp
  u=https://raw.githubusercontent.com/lhmax2010/analysis/79f77a578c5ac6945dce6bff254f676b1d34c4fe/artifacts/scripts/r0013bh/native-xz-nevra-receipt.py
  p=$(curl --proto '=https' -fsSL --connect-timeout 12 --max-time 45 "$u" && printf '.')
  p=${p%.}
  got=$(printf '%s' "$p" | sha256sum)
  test "${got%% *}" = ba16993d2953c52c9ff273c3a04edfa321521a1e4d00bc4cfacfe24d345b5712
  installed=()
  printf '%s' "$p" | timeout 370 nice -n 19 python3 -B - "${installed[@]}"
)
```

The global GCC policy has `-O2 -fno-inline-functions -fstack-protector-strong`; the Clang policy has `-Os -fstack-protector`. This is a lead, not package argv proof or a cause. Inspect the installed-matched SRPM, spec/patches, config/options and compile/link logs. Establish the selected CRC implementation on armv7l. If the shipped packages really differ in optimization level, prepare a matched Clang build varying only `-Os` versus `-O2`, then profile/measure after U1 in a separate authorized board window. Do not alter the shipped benchmark binary or the in-progress soak.
