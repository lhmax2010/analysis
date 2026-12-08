# 7 December · bt-map repair and QB preflight for PM review

## Attended relink

The earlier worker incorrectly searched under the baseline lane. The replacement selects exactly one package-level `GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.*` directory and reads the installed ELF from `baseline/elf-proof`. PM reports that treatment ran last in the shared root. Each captured link must independently reproduce the program-header table and every allocated section of baseline SHA-256 `7c84aaf8c2d8cf8d278baf6e00271148e19dd0024c4929ab33715fd42f13d37f`. A mismatch prints `RELINK_HOLD`, the first differing allocated section if present, and the first differing program-header record if applicable. Map ownership is read only after a complete match. Failure and success both produce an exportable packet. The source object remains open until the native relink qualifies. [Worker](../../artifacts/scripts/r0013az/bt-map.py) · [Regression](../../artifacts/scripts/r0013ba/test-bt-map.py)

| Pin | Value |
|---|---|
| Worker commit | `3c601343124fe8b940a94b6c5277151451dee4a9` |
| bt-map.py SHA-256 | `5cef4c0eaa46165a564f5dddd8a9d9ea1e75a906ef6b53e98457d4cdedf9a33c` |
| tools.tsv SHA-256 | `a58b51b53cb9ccd203078eb5a9d2174a03a687f4910902f1c27a94c3ec98983a` |
| Launcher commit | `98686a5158308c8082616b1484a0b7095bfe86d7` |
| review.sh SHA-256 | `1ff14d5165240f596bf449e2478909d15a39a01a63c05e1358f1a55f6eb985d6` |

The workstation regression accepted one shared root with the baseline proof and rejected zero or multiple shared roots even with a stale baseline root. It detected altered, missing and added allocated sections and differing program headers. Python 3.10.12, launcher Bash syntax and every tools.tsv dependency digest passed. The operator reports grpc starting under 9fe0f69. The pilot is held.

After PM reviews the new pin, use an attended native terminal. This uses one low-priority CPU, sudo for the abuild chroot, and private relink scratch. Downloads are limited to pinned scripts and their manifest. It replays at most two captured baseline links and one strict link. No GBS build is required.

```bash
(
  set -eu
  cd /home1/chengkai/vd-tree/workspace/temp
  d=$(mktemp -d "$PWD/pm0013ba-get.XXXXXX")
  p=98686a5158308c8082616b1484a0b7095bfe86d7
  curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 \
    "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013az/review.sh" -o "$d/run"
  printf '%s  %s\n' 1ff14d5165240f596bf449e2478909d15a39a01a63c05e1358f1a55f6eb985d6 "$d/run" | sha256sum -c -
  bash "$d/run" bt-map
)
```

The operator's directory listing is referenced by digest `0af5206bfec855638c5a622a0a6f8bbe86be559ab6f9b72383dc2eade7cca8f3`. Its summary is archived in the PM addendum. The original file awaits delivery.

## QB submission evidence

**Official Base publication confirmed.** The build.xml points to Official Base 20261113.1. Its armv7l primary inventory contains clang-force-options 0:1.0.0-1.1.armv7l. The RPM SHA-256 is `f1159b50f626e21eeb1811d11095345e47ba68ccd20533d44b05585988ef2fec`, from clang-contrib-1.0.0-1.1.src.rpm. The downloaded payload includes the config writer and RPM macros. Root installation is a separate per-job check. [Base inventory](../../artifacts/evidence/native-run-r0007-capture-preflight-readbacks-20261120.txt#L195) · [QB XML and RPM digest](../../artifacts/evidence/native-run-r0008-ldprobe-forensics-usbmethod-20261120.txt#L182)

**Preimage macro check open.** The earlier Official published config at @14452507 has SHA-256 `98690f234ec8b79c728ae624f3ea91b12e6db5d918c70cfacb277d798dc95e03`. The retained lines used to construct the proposed patch omit large parts of the file. They cannot establish absence of a prep macro definition. Verify the exact clone input against its build.xml revision and whole-file digest, then inspect every definition of `__spec_prep_pre`, including %define and %global and any loaded config fragments. An existing definition requires a reviewed composition of the hook. This submission check remains open for U1/U2/U3/ZT. [Config digest and selected lines](../../artifacts/evidence/native-run-r0013at-guardsample-causes-20261203.txt#L73)

**U2 link delivery reproduced.** With the retained Tizen Clang 22.1.8 ARM root and the same 20-function source, both BFD and LLD driver traces include `-plugin-opt=-enable-machine-outliner` when `-moutline` is present on the final driver invocation. Replaying the actual linker argv on pure LLVM bitcode isolates IR code generation. BFD also linked the fat object's native code without a plugin and rejected the pure-bitcode control. [Driver argv, hashes and output symbol counts](../../artifacts/evidence/0013ba/outline-routes.json)

| Final shared object, same source | Default helpers | U2 helpers |
|---|---:|---:|
| Pure IR, driver argv, ARM BFD + explicit ARM LLVMgold | 0 | 4 |
| Pure IR, driver argv, LLD | 0 | 4 |
| Fat object, direct ARM BFD without plugin | 0 | 4 |
| Pure IR, direct LLVMgold or LLD with no final outliner option | 0 | 0 |

The U2 post-QB helper census now includes **liballshare-core**. For A and U2, take every shipped ELF owned by the matched RPM, bind its file SHA-256 and build ID to its unstripped symbol table, and count distinct defined OUTLINED_FUNCTION addresses. Record missing symbols as open. Attach the compile flags and final link argv and identify the code-generation route for the same ELF. The IR route needs the final driver option in the effective link or equivalent verified backend option. One helper count by itself cannot distinguish the two routes. [Census ledger](../../artifacts/evidence/0013ba/post-qb-census.tsv)

## Production LTO and table 05

Official 37627297 enabled four packages that Customized 37654439 excluded. For matched source, the four measured .text reductions were 134,540 B for liballshare-core, 68,170 B for nagsam-mw, 1,167,174 B for org.tizen.tv.swu and 9,418 B for ug-hbbtv-efl. They total 1,379,302 B. The historical pair establishes the size difference and a policy change. It does not identify the final linker, plugin load or input representation. [Measured table](../../reports/weekly/2026-11-20/05_HQ_Table_LTO_Enablement_rev2.md) · [Published config comparison](../../comms/codex_to_claude/0009_reply.md)

The accelerated root's missing implicit lib64 path and x86-64 bfd-plugins symlink describe one environment. A missing explicit plugin can fail a link outright. The successful fallback fixture deliberately removed the explicit option. The local ARM fixture used a working ARM plugin path. Neither run establishes what produced an Official shipped binary. The retained package receipts identify liballshare-core 1.5.9-34, nagsam-mw 26.09.22-1 and org.tizen.tv.swu 17.037.0-1 for 37627297. For each, the authoritative final command and correlated plugin/codegen or map evidence remain open. The current internal Product endpoint timed out from this workstation. Historical and current QB attribution must be recorded separately. [RPM and source pins](../../artifacts/ledger/qb37627297-source-pins-20261120.tsv)

## Board and static review

The workstation SDB identity read returned PERF release 20261203.3 and kernel build ID `f675e88dca380568fafb497e900b4ed0e72f2410`. Archived B requires `9625082e35700f01b5415fc83d6e2204704e0648`. The B session stopped at identity. The five physical archive files and their receipts await access. Board cells stay open. The current sequence is B, D, D's 12 h soak, then Wednesday G and time permitting C. Thursday U1 and Friday U2 depend on approved and verified images. G's soak is dropped. ZT and plugin packaging stay in static review this week. ZT failure census and image scan await its completed QB. [Board identity](../../artifacts/evidence/0013ba/board-id.log) · [Director table](../../reports/director/2026-12-09/verified-results.md)
