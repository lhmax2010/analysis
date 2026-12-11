# U1 follow-up · shipped ISA first

**PM review only. Nothing goes to HQ.** The Native audit on rebuilt Official QB **38075781** (CL 14427407, release 20261211.1, Base 20261113.1) passed 1a, 1b, all seven macro probes, the published config identity and 6,770-row roster, and both Base-wrapper checks. The exempt scan and several GBS rows failed. About 20 cases ran out of budget and are out of scope for this follow-up. Operator-reported receipt SHA-256 is `ba855b0bc6c100f444eba3c28e1e65d489cd628d354de944991b69138e87f92d`, from `pm-u1-audit.cyftjt`. The full attachment was not available on the workstation.

**Revised U1 scope (11 December).** G's GCC and Official's Clang build.conf already include `-mthumb` in `Optflags: armv7l`. Clang also includes `-Wa,-mimplicit-it=thumb`. Standard-optflags user-space code is already built as Thumb-2. Existing LLVM image-size and memory measurements already reflect that build mode. The GCC comparison is not a Thumb-on versus Thumb-off experiment, so it does not isolate a Thumb benefit. U1 now targets only packages where relevant user-space code bypasses the standard optflags and is verified to still emit ARM. No global forcing patch is proposed.

The November probe demonstrated that driver defaults and effective platform flags can disagree. Bare Clang emitted ARM, the same compiler with platform optflags emitted Thumb-2, and bare GCC emitted Thumb-2 in that historical root. It does not establish the current publications' defaults. A captured `clang.cfg` without `-mthumb` is likewise not decisive. [November Native evidence](../../../artifacts/evidence/native-run-r0006-fullscan-thumbprobe-20261119.txt#L551-L597)

## One pinned Native command

Run **baseline** first after PM approval. It samples up to nine armv7l RPMs per lane from Product first, then Base, including utilities, zlib, freetype, dali and tv-viewer when present. It keeps the actual NEVRA, source repository and SHA-256 per RPM and counts mapped ARM and Thumb regions and named function entries separately. The sample does not prove every package's ISA. An unreadable or ambiguous input is a hold, not an inferred value. No binaries from the RPMs are executed. An early `U1_BASELINE_THUMB_OBSERVED` line is worth sending to the PM immediately. The full result distinguishes isolated Thumb observations from a broadly Thumb sample.

The baseline also prints the exact config's armv7l Optflags line and captures compiler `-### -c x.c`, installed driver configs, expanded `%{optflags}` and bare and with-optflags object mapping symbols inside two fresh unpatched GBS roots. GCC is checked against the published G 37564293 config and GCC Base, not the LLVM root. Use the baseline to corroborate the config with actual compiler output and shipped ISA on both lanes. Report exceptions and missing evidence separately. Do not send U1 to HQ before the baseline is reviewed.

Use the **same command** with `followup` only if the PM asks for the prior audit diagnostics after reviewing the baseline. It does not qualify the old global patch for HQ or establish the package exception list by itself. It reads the retained U1 logs and object rosters, separates ARM emitted by explicit assembly from other ARM and unresolved objects, and rechecks the eight requested package cases. It lists evidence per candidate from the exempt scan, keeping actual kernel-object builds, header-only dependencies, and unresolved cases separate. Only confirmed kernel-object cases are proposed as exemptions. It reports each requested first compiler or linker error and runs at most six exact unpatched controls. A U1-only failure needs a retained, digest-matched original diagnostic and a successful control from the same source fixture. No results are inferred for builds that time out.

The launcher uses one low-priority GBS CPU at a time. It caps baseline at 4,000 seconds and follow-up at 8,100 seconds, with up to 25 minutes per driver probe or 20 minutes per control. It checks for 50 GiB free before each GBS invocation. Network use is limited to hash-pinned GitHub script downloads and read-only Product/Base repository access in the approved GBS workflow. Only that workflow may use its existing sudo prompt. All new files, logs and build roots stay under Native workspace `temp`.

Return the early Thumb line if printed and the complete `U1_ISA_FOLLOWUP_BEGIN`, numbered parts, and `U1_ISA_FOLLOWUP_END`. Keep the fresh `NATIVE_WORKDIR` and the retained audit workdir. Each packet records what was actually classified. The full object ledger is retained locally if the compact return is capped.

```bash
(
  set -euo pipefail
  cd /home1/chengkai/vd-tree/workspace/temp
  read -r -p 'Phase [baseline]: ' phase
  phase=${phase:-baseline}
  case "$phase" in
    baseline) budget=4000; pm_args=() ;;
    followup)
      budget=8100
      read -r -p 'PM baseline disposition authorizing follow-up: ' disposition
      test -n "$disposition"
      pm_args=(--pm-baseline-disposition "$disposition")
      ;;
    *) exit 2 ;;
  esac
  w=$(mktemp -d "$PWD/pm-u1-isa.XXXXXX")
  mkdir "$w/tmp" "$w/cache"
  export TMPDIR="$w/tmp" XDG_CACHE_HOME="$w/cache" LC_ALL=C
  get() {
    local rev=$1 path=$2 expected=$3 target=$4
    curl --proto '=https' -fsSL --connect-timeout 12 --max-time 90 \
      "https://raw.githubusercontent.com/lhmax2010/analysis/$rev/$path" -o "$w/$target" || return 1
    printf '%s  %s\n' "$expected" "$w/$target" | sha256sum -c -
  }
  get 2ba7b2406743a503e08d7708e1680c5ab13772b2 artifacts/scripts/r0013bh/native-u1-isa-followup.py 93250501bd95e296354955814c9b440c4926681ba5dc08777c3db2c0d67fadec followup.py
  get 73278fc83b6e7437e4556c822c71f7a7b2134ab5 artifacts/scripts/r0013bh/native-u1-audit-rebuilt-product.py b93774cae3d85909415e86b6fd62361c7eb7dcda752fd1d9286c01696c2cd27d audit.py
  get 79f77a578c5ac6945dce6bff254f676b1d34c4fe artifacts/scripts/r0013bh/native-xz-nevra-receipt.py ba16993d2953c52c9ff273c3a04edfa321521a1e4d00bc4cfacfe24d345b5712 repo-helper.py
  python3 -Bu "$w/followup.py" --phase "$phase" --work "$w" --budget-seconds "$budget" "${pm_args[@]}"
)
```

Python 3.10 fixtures checked repo selection, source-to-object argv, strong versus header/ambiguous kernel evidence, exact-log hash binding, RPM spec preprocessing, and the phase gate. Real ARM and Thumb cross-compiled objects verified both mapping-symbol and defined-function counts. These are workstation checks, not a Native run. No board commands, flashing, HQ request, or GitHub submission from Native.
