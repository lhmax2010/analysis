# 0013ag · S12 on the remade pairs · PM review

```bash
(
set -eu
pin=da800b9694f81a0c07505b491c9fb8504b7ccf0c
d=$(mktemp -d /home1/chengkai/vd-tree/workspace/temp/pm0013ag-get.XXXXXX)
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$pin/artifacts/scripts/r0013ag/run.sh.txt" -o "$d/run.sh"
printf '%s  %s\n' 2396cb2d6f1944923c3dfa0988aa302af12ba7e776b347d5e8ff4eade8b2095b "$d/run.sh" | sha256sum -c -
bash "$d/run.sh" "$pin" Official:37864535=37864724 Custom:37864601=37864774
)
```

Native server, after PM review. Allow about 10–40 minutes, one idle-priority process and several GiB of workspace scratch. The command downloads only the pinned scripts. All four remade QBs already returned 130 retained RPMs and zero fetches each. Their S12 inputs remain usable after Product URL expiry. Results are written in the printed WORKDIR. Return the compact terminal output including both `S12_PAIR` rows and the final `S12` line.

## What the flavour evidence establishes

| PERF kernel measured locally | Embedded mode | Identical NUL-terminated literals | Byte offset in decompressed Image |
|---|---|---:|---:|
| Official 37736448 | perf | 1 | 8,578,460 |
| GCC 37564293 | perf | 1 | 9,378,600 |

Both payloads passed uImage header/data CRC checks and reproduced the decompressed zImage bytes. Both carry the complete literal `14293732, perf SMP preempt mod_unload ARMv7 p2v8 ` with a final space. The failed remade run recorded a `debug` literal before printing its owning RPM or member. The evidence therefore supports **perf** for the two measured PERF builds. The remade PERF, release and debug labels require native readback. [Payload hashes and offsets](../../artifacts/evidence/local-r0013ag-perf-literals-20261201.json) · [Original remade run](../../artifacts/evidence/native-run-r0013af-s12-1EQPZC-20261201.txt)

The new output identifies the source of each observation:

- `S12_FLAVOUR_INFO` shows the QB, owner RPM, kernel member directory and embedded mode literals with offsets for retained boot members. Missing flavours are explicit. `S12_FLAVOUR_CONTROL_INFO` reads the separately hash-pinned perf/release/debug zImages from jEMVH7 when available, as historical controls.
- `S12_MODULE_VERMAGIC_INFO` groups module literals by PERF RPM ownership and external ownership, with counts and example member paths. `S12_VERMAGIC` requires exactly 115 PERF-owned modules under the PERF module directories, one byte-identical value including its trailing space, and that complete string followed by NUL in the same QB's CRC-checked PERF payload. It prints the module count, representative member, kernel member, match count and first offset. Both members of each pair must have identical PERF vermagic.
- The leading CL must equal 14293732 in every selected module, including external and historical modules. The independently read banner release is displayed as INFO and must agree within each pair. Decoder controls, shipped helper criteria, existing primary/fallback verdicts, ABI checks and historical INFO comparisons retain their prior rules.

Python 3.10.12 tests passed for mixed ownership with 115 PERF modules, wrong CL, mode/whitespace differences, absent NUL, suffix collisions, separate banner comparison, fallback and primary verdicts, and offline retention with sockets disabled. The native 0013af run passed the K0/K1/jEMVH7 decoder controls before stopping at the previous release parser. The new pair verdicts await native execution.

Archived byte-for-byte evidence SHA-256 `f9131ddcfe8d53df787acc6064b29c9637dbfd4fbdca305a62e10ab2285f4b88`. [PM correction](../claude_to_codex/0013ag_codex_s12_vermagic_exact_match.md)
