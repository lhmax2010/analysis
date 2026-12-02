# 0013ak · Native commands for PM review

**2 Dec update.** Phase 1 PM accepted. Both images have 26 RX R_ARM_RELATIVE sites in bt-service alone and zero local-exec TLS DSOs. IE/TPOFF families and per-path counts agree. Object attribution awaits native linker evidence. Phase 2 FatLTO fixture next. [Accepted Phase 1 result and package-owner follow-up](0013ak_phase1_result.md)

## 1. A32 control

```bash
(
set -eu
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013ak-get.XXXXXX")
p=2d7039bdd0fedb3b2b5b49cecf9b11ab3f5c402e
export PRODUCT_URL="${PRODUCT_URL:-http://repos.vd.sec.samsung.net/priv/168.219.246.227:81/PRV/builds/b357/19486357/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261130.2/}"
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013ae/run.sh.txt" -o "$d/run"
printf '%s  %s\n' 25022198e2411d5a6b2fda63f983226fe5930071339acbb81c4655c957c997bb "$d/run" | sha256sum -c -
bash "$d/run" "$p" control
)
```

Run in the attended native terminal. K1-unpatched and K1-patched run serially with the same 37864535 Product, Official Base and pinned source. The two GBS builds can take hours. Admission per lane requires 105 GiB free and 32 GiB available RAM, with at most six pinned cores. The expected kernel values are 8,214,312 .text bytes and 20,324 helpers. The code-section comparisons cover entry-armv.o, backtrace-clang.o and traps.o.

AZfTZb resolved secureboot-signer and vd-kernel-dtb-devel. It stopped before compilation. Its four source references were the traps.h declaration at 59, the entry-armv.S branch at 362, the kernel-doc line in traps.c at 2008 and the definition at 2015. The source check now classifies actual C comments using the full file and retains all four raw lines. It requires the one branch in entry-armv.S and the exact declaration and definition in their respective files. A new code reference, including a C call or address-taken use, fails the gate. The object cross-reference and disassembly checks remain in place.

## 2. Tier-2 canary first

```bash
(
set -eu
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013ak-get.XXXXXX")
p=2d7039bdd0fedb3b2b5b49cecf9b11ab3f5c402e
export PRODUCT_URL="${PRODUCT_URL:-http://repos.vd.sec.samsung.net/priv/168.219.246.227:81/PRV/builds/b357/19486357/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261130.2/}"
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013a/run.sh.txt" -o "$d/run"
printf '%s  %s\n' 92925ba5c8f6722eff6cd28b6526d30fa8b1a5709913f81730f1c971047ba524 "$d/run" | sha256sum -c -
bash "$d/run" "$p" d711b54087f528022ebe2a90c3502459ed97988f6b7691b3bb3578093b74f2cd pkg
)
```

Run in a second attended native terminal with a P4 ticket and sudo keepalive. The package worker takes the pkg lock. Kernel work has priority. Per-lane admission waits for 74 GiB free and 28 GiB available RAM, with a 60 GiB run floor. The first org.tizen.webserver pair must pass before the queue advances. Allow tens of minutes to hours per pair.

The worker checks the operator URL, publication ID, Clang build.conf and exact Official Base 20261113.1, and fetches Product repomd before the canary. A Product 404 emits `NEED new LLVM Official QB product URL`. It records `PRODUCT_SUBSTITUTED` and the publication XML. Only the workspace GBS config uses the live dependency URL. The source cohort still uses the 37777148 VCS and SRPM pins. Header fallback on the live URL must match the retained RPM digest.

## 3. Reconcile the retained lFqRpQ ledgers

```bash
(
set -eu
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013ak-get.XXXXXX")
p=2d7039bdd0fedb3b2b5b49cecf9b11ab3f5c402e
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013ak/readback.sh" -o "$d/run"
printf '%s  %s\n' 922b415c00237125e7b2571f7d45288bbcaffd7d28a0b4dc097c8b13bc19c1ed "$d/run" | sha256sum -c -
bash "$d/run" "$p"
)
```

Native, one idle-priority process. The readback uses retained files only after the small script downloads. Allow several minutes for reading Official regular files and archives. It checks the original audit bundle SHA, the PQnb3T archive SHA, and the retained Official ELF hashes. It returns the per-hit TSV in a compressed terminal line. Both the readback script and the three pinned dependencies are identical at 84bf2df and 2d7039b.

| ARM32 DSO/PIE audit | GCC 37564293 | Official 37777148 |
|---|---:|---:|
| ELFs audited / eligible | 4,684 / 4,684 | 4,782 / 4,782 |
| ELF with a TEXTREL marker | 1 | 1 |
| Dynamic relocations into read-only or executable segments | 26 | 26 |
| DSOs with local-exec TLS evidence | 0 | 0 |
| Unknown owner in original audit | 136 | 4,395 |

The GCC row comes from the terminal transcript. The Official row comes from the PM addendum. Each lane reports 13 files in the hit-owner summary. This summary also includes TLS observations such as initial-exec/TPOFF. Individual hits and their flags must be read from the ledger.

PQnb3T itself reported 4,404 ambiguous or missing Official owners across its broader census. Its published fallback table has 84,378 entries. The old audit read only installed-comment. The revised join uses installed-file-owners, fallback-owner-index, published-comment and installed-comment. A unique published path claim is labelled separately from an RPM payload digest match. Conflicting candidates stay open. Byte identity requires the same full-file SHA-256. An equal hash can establish shared bytes across images but cannot establish vendor authorship. A changed hash alone does not identify a new relocation. The per-hit comparison keeps the address, bounds and permission bits for each target PT_LOAD and distinguishes LLVM-side excesses from an address shift.

The GCC platform.img is parsed as a GPT container. The extractor checks distinct, bounded, non-overlapping ranges named pltf_t and prd_t; the older log printed only the first two dd arguments and omitted its offset. GCC's original audit returned zero missing, mismatched and extra scanned paths. The offline readback independently compares every newly extracted /prd/ path and digest with the retained census, verifies the audited subset and prints the two GPT intervals.

## Original return and tables

The transcript contains the archive digest and page command. It contains zero PART records. The exact 42 records can be returned with the following read-only native command, with no downloads, sudo or build lock.

```bash
(cd /home1/chengkai/vd-tree/workspace/temp/pm0013ac-read.lFqRpQ && for n in $(seq 1 42); do python3 -B return.py.txt "$n" || exit; done)
```

Expected archive SHA-256 `0ca01798ff1d1be3f3a0d8fc8e8f108649cd0767aa8af29fb07aa2f95249b9e8`. HQ06 reports remote-management, request-support and smarthub-connection-test as NO_ELF_OR_ABSENT in the fixed cohort, with lib-ndp-pq-interface-tv a COVERAGE_GAP. HQ07 reports 480 A32 rows, zero new paths, 167 historical rows gone, 382 unknown owners and 177 separately counted modules. Full table exports and binary-by-binary attribution await the payloads. No migration finding has been established from the aggregate equality.

## Validation

Python 3.10.12 fixtures accepted the kernel-doc line and the sole assembly call, and rejected a C call and an address-taken reference. The Product fixture tested staged substitution, mismatched Base and HTTP 404. Owner tests distinguished MD5 content evidence, a path-only claim and conflicting packages. Launcher dependency digests were checked locally. PM review of this revision and native build results are outstanding.

The workstation decoder checks all 42 per-page digests, sequence and archive digest before copying the two named markdown exports. Applying it to the supplied transcript returned missing PARTs 1–42. The comparison fixture checked duplicate relocation counts, address-only shifts and an extra Clang-marked read-only relocation.
