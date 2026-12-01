# 0013af · Offline S12 command for PM review

```bash
(
set -eu
pin=4927bc69691586d1e6480592cc11ac1bec2615b0
t=/home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$t/pm0013af-get.XXXXXX")
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$pin/artifacts/scripts/r0013af/run.sh.txt" -o "$d/run.sh"
printf '%s  %s\n' 26dcadab8982b999c254b564123885cc41e2d773132ba0a1a3bb1b7610205a46 "$d/run.sh" | sha256sum -c -
bash "$d/run.sh" "$pin" Official:37836579=37836693 Custom:37836654=37836727
)
```

Run on the native server after review. Budget 10–40 minutes (estimate), one idle-priority process and several GiB of workspace scratch. Only the launcher and checksum-pinned scripts are downloaded. S12 reads publication metadata and RPMs exclusively from the retained captures, including the two historical comparisons. Every `S12_OFFLINE` line reports `fetched 0`. A missing receipt, metadata file or RPM stops the affected comparison with a reason. No build lock or sudo is needed. For a fully disconnected rerun, invoke the saved launcher with `S12_SCRIPT_CACHE` set to the prior printed S12 WORKDIR.

For the remade QBs, retain each publication using the approved command at `4d71d0e` while its URL is live. Then substitute the four newly retained IDs in the last line, keeping the reference on the left of each equals sign. S12 checks each published LLVM Base, distinct Product identities and the filelists/primary join. For the four current and two historical captures it also verifies the archived manifest digest. Write all new measurements to the printed WORKDIR.

## How to interpret the result

The source CL is the decimal field before the first comma in module vermagic. The release is the unique dotted version token following it. Each of the 317 currently inventoried modules must agree with the kernel banner release and CL 14293732. Both banner variants are accepted when their version tokens agree. The original failure preceded kernel comparison on all four snapshots. [Native diagnostic](../../artifacts/evidence/native-run-r0013ab-s12-diag-bg2E2h-20261201.txt)

| Output | Decision |
|---|---|
| `S12_DECODER_CONTROL` | Runs first for K0, K1 and jEMVH7. Checks each retained ELF build ID, ELF .text and nm helper count. Decodes the matched Image or decompressed zImage when available, with allocated ELF .rodata as a secondary source. If the ELF lacks embedded kallsyms, the test encodes that ELF's actual nm text symbols in a test table and reports `NM_REENCODED_NO_EMBEDDED_TABLE`. This validates the decoder on those symbol sets; it does not establish that kallsyms shipped in those controls. |
| `S12_SNAPSHOT` | Checks IKCONFIG or the same publication's kernel-devel PERF .config, logging the config source and SHA-256. The Image must match the CRC-checked uImage payload and the decompressed zImage. The decoder checks names, markers, dictionary, token index, relative addresses, and the sorted symbol permutation before reporting distinct helper addresses and the `_etext − _stext` interval. |
| `S12_MODULE_HELPERS` | Requires all 115 tztv-kernel-perf modules per snapshot with readable symbol tables. The reference must have zero shipped helper bodies and the candidate must have at least one. The complete module comparison includes per-path .text deltas, module set, vermagic, signature presence, loader relocations and Module.symvers CRCs. |
| `S12_PAIR … PASS` | Both references require zero kernel helpers. Official requires 20,304–20,344 candidate helpers inclusive. Custom requires at least 10,000 and a smaller candidate kernel .text. Both lanes require measured module evidence. The build ID of each candidate must differ from its same-day reference. |
| `S12_PAIR … PASS_FALLBACK` | The PM's alternate gate when the kernel has no decodable symbol table. Reports the reason. Requires measured module helpers, matching configuration mode, all module compatibility checks, **smaller raw Image and larger compressed zImage**, the K0→K1 direction. Both sizes are printed as INFO on the primary route. A validated symbol table that violates a measurable criterion still fails. Corrupt or ambiguous tables, missing configs and unreadable module symbol tables fail closed. This result leaves the kernel helper total and .text comparison unproved for the affected image. |
| `S12_K1_MATCH` | INFO for Official. Exact .text and helper agreement determines IDENTICAL. Missing metrics give UNAVAILABLE. The jEMVH7 and QB build IDs are printed only as context for this comparison. |
| `S12_REPRO` | INFO against retained 37777148 / 37777264. Prints differences and unavailable metrics separately from size and module-helper deltas. |

The old Official PERF config was recorded with KALLSYMS disabled. The workstation test also found no kallsyms dictionary in the CRC-verified historical Official boot payload (build ID `419813f2…`). The native command determines this independently for each new QB. [Config evidence](0012l_reply.md) · [Linux v6.12 kallsyms layout](https://github.com/torvalds/linux/blob/v6.12/scripts/kallsyms.c) · [ARM linker bounds](https://github.com/torvalds/linux/blob/v6.12/arch/arm/kernel/vmlinux.lds.S)

Full module rows are in `modules.json`. The terminal prints its SHA-256, the packet path and part count. To return more than one part, run `sed -n '2p' /absolute/path/from/S12_PACKET`, substituting the requested part number and the printed path. Concatenate the numbered payloads in order before base64 decoding and zlib decompression.

## Validation and evidence

Python 3.10.12 tests passed for the upstream-generated 522-symbol table (58 helper bodies and 8,192 bytes .text), multi-marker/extended-length names, relative and absolute-percpu decoding, actual ARM ELF module symbols, release/CL checks, both gate routes, distinct build IDs and size-direction failures. A simulated remade publication verified with sockets disabled. Missing and corrupt cached RPMs failed, and verification preserved retained file modification times. [Regression tests](../../artifacts/scripts/r0013af/tests/check.py)

| Original, archived byte-for-byte | SHA-256 |
|---|---|
| [Retention and original S12](../../artifacts/evidence/native-run-r0013ab-retain-and-s12-Lw5lFM-20261130.txt) | `1fe7a8c35c361c1969d059851a55120110f09c2e2a4549a8592626b7bb4da819` |
| [Native diagnostic output](../../artifacts/evidence/native-run-r0013ab-s12-diag-bg2E2h-20261201.txt) | `bc1661924f343003d248b638e02500b20d36254ebba55c5071d2a9a912caaf66` |
| [Diagnostic command as received](../../artifacts/evidence/native-cmd-r0013ab-s12-diag.sh) | `4fb8a981449eb670d23b0f69112f806672148f377a33f44e9fd6a037f6dc8c7d` |

The K0/K1/jEMVH7 build trees and six complete QB captures are on the native server. Their new control and S12 verdicts await this run. All four current QBs retained 130 RPMs each before the Product URLs expired. The remade QBs await publication and retention.
