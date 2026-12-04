# 0013az · Monday PM review

Review status: prepared on the workstation, pending PM review. The measurement baseline is the retained 37777148 Official user-space image unless a row names a board QB or lab kernel. New native and QB commands below require an attended, approved session.

## A. Phase 3, PAM and the estimator

The unchanged spec built the same bt-service as the instrumented baseline (SHA-256 `7c84aaf8c2d8cf8d278baf6e00271148e19dd0024c4929ab33715fd42f13d37f`). All 59 named bt-service compiles ended at `-O2` and `-fPIC` after `-fPIE`, without an explicit SSP flag. This identifies the options reaching this target in the spec's prep build. The four compiles without a PIC option were C++ test cases for bluetooth-frwk-ets-ut. None of their objects occurs among the direct inputs to either bt-service link. The release ELF contains the previously measured 26 R_ARM_RELATIVE relocations into R+X. In the treatment the first independent error at gbs.log:1972 is “read-only segment has dynamic relocations”. The treatment recorded five strict links and produced zero packaged ELFs. The following compiler, rpm and GBS messages report that failure. [Analysis and compile groups](../../artifacts/evidence/0013az/phase3-finding.json)

**Input owner open.** Neither of the two baseline linker argv requests a map. The verified outer tar and its nested Phase 3 packet contain no map or object payload. Library search paths include the package's SBC decoder directory, and the link includes `-lsbcdec`. These identify a candidate, not its selected file, member or contribution. Attributing the relocations to that library would be premature. The strict diagnostic establishes why the observed link failed. A complete relink is needed to establish whether fixing those relocations suffices for the entire package. [Two captured links](../../artifacts/scripts/r0013az/bt-links.json) · [Tar member and part manifest](../../artifacts/evidence/0013az/0013ay-review-receipt.json)

For Monday, the **bt-map** job replays the two captured link variants in the retained GMiRL6 baseline as abuild. It redirects output, dependency file and map into private scratch. It accepts a replay only on identical program headers and allocated section identities, including the build-ID note and relocation table. It maps each four-byte relocation write to one input section/object or archive member, then repeats that link with strict text policy. If the retained inputs have disappeared, the job holds. After assignment, ask the owner to rebuild the named member as PIC or correct the absolute reference in its assembly, then rebuild the package under strict linking and rescan the installed RPM. An exception requires an identified owner, exact QB/ELF hash and all affected offsets. HQ wording awaits review. [Relink checker](../../artifacts/scripts/r0013az/bt-map.py)

PAM 1.18 passed the approved loaded-byte and program-header comparison after the image-time strip. Its verified SRPM is `1ebd856720408356875249881019182bf94ea5229508463dbc5a3ab028b059d8`. All 21 measured ELFs qualified. Package .text grew 1,398 B. pam_warn regained its fail reference at +36 B. The loss stratum now has **5/5 measured recovered, 1 pending (libgrpc)**. Other stratum 0/6. The four measured packages total +31,838 B across 118 package ELFs, 116 image-qualified. Whole-image recovery and cost remain open. [Native original](../../artifacts/evidence/native-run-r0013ay-queue-Z34uIK-20261204.txt)

Both originals and the weekly report were archived byte-for-byte. Pages 2–5 alone hashed to `1e13d620c5325ffca8df7b44c4404798fe52ab367657390f4c12a11a266fe23d`. All five decoded chunks matched their own hashes. The full tar is 460,800 B, SHA-256 `5ac4d6437a10f93775da7f4db305651fb2e0f335b269a5224a30959870791754`. Nested Phase 3 JSON is 1,803,803 B, SHA-256 `60487eb3db649eaf5868a951d8e130f8b8640428831ceb769aa60626ffa834ba`. [Pages 2–5 original](../../artifacts/evidence/native-run-r0013ay-review-pages2-5-20261204.txt) · [Verified tar](../../artifacts/evidence/0013az/0013ay-review.tar) · [4 Dec weekly report](../../reports/weekly/2026-12-04/Weekly_Report_20261204.md)

## B. Board

The workstation's connection to 192.168.108.25 failed and the SDB device list was empty. The operator reports B flashed. Running identity, archive receipts, partition sizes and all B results are open. Board work stopped at the required listing check. A's accepted measurements are preserved. Before any new flash, compare size and full SHA-256 of each physical G/A/B/C/D archive with the receipt for its exact QB. G is 37564293. Retain the established 12 h selected-B/D and G soak windows. [Connection receipt](../../artifacts/evidence/0013az/board-connection.txt) · [Board table](../../reports/director/2026-12-09/verified-results.md)

## C. Separate libgrpc attended job

Use the **grpc** launcher below. Tag v1.68.2 points to commit `859bc5216ba3955fb8925326bdec391fd93c8730`. Its immutable commit archive SHA-256 is `0ce0ed960bdfce4c48d688f87253f1b8f5bb69e3d3781922fd36cc58b8316090`. The spec's tag archive hashes to `afbc5d78d6ba6d509cc6e264de0d49dcd7304db435cbf2d630385bacf49e066c`. On the workstation the two normalized trees matched on all 14,865 entries, including 12,212 regular files and 12 symlinks. P4 previously verified 12,215 entries including 11 symlinks. Those counts already show reconciliation work remains. The job emits upstream-only, depot-only and changed names; any unexplained difference stops before GBS. It checks the pinned P4 manifest, LF-framed links, spec, patches, manifest and four vendor archive bytes. It only creates a composite Source0 after reconciliation. A later weak rebuild must match the Official sampled libupb path under the PAM rule plus stack-fail parity before the estimator admits it. Qualification label: **reproduced-binary qualification**. Original SRPM bytes and all other outputs remain unverified. The roster is held independently. [Upstream receipt](../../artifacts/evidence/0013az/grpc-upstream.json) · [Reconciliation](../../artifacts/scripts/r0013az/grpc.py.txt)

## D. Table revisions

04 rev3 adds the four-ELF webserver package measurement including unit tests. Its .text moved from 1,696,540 to 1,433,372 B (−15.51%), with −432,084 B across ELF files. Baseline Clang used -O0 on 129/134 commands. Bundled GCC SQLite was identical in both lanes. ABI and runtime review remain open. The kernel comparison adds G versus A–D and the K4/K5 lab lanes. K5 is closed negative on the static review. The director table carries the observed Phase 3 error as evidence and the measured SSP counts. Each revised table has a changelog. 05 keeps its existing revision, 06 and 07 stay at rev5. [04 rev3](../../reports/weekly/2026-11-20/04_HQ_Table_O_Level_rev3.md) · [MLGO kernel revision](../../reports/weekly/2026-11-20/02_MLGO_Kernel_Comparison_rev5.md) · [Wednesday director table](../../reports/director/2026-12-09/verified-results.md)

## E. U1–U3 TEST-ONLY definitions and board protocol

| Lane | Source diff | Actual local C and C++ targets | Helpers per fixture object |
|---|---|---|---:|
| A | Archived baseline | armv7 | 0 |
| U1 | [U1 build.conf](../../artifacts/patches/0013az/U1.patch) and [tv-viewer spec](../../artifacts/patches/0013az/tv-viewer.patch) | thumbv7 | 0 |
| U2 | [U2 build.conf](../../artifacts/patches/0013az/U2.patch) | armv7 | 4 |
| U3 | [U3 build.conf](../../artifacts/patches/0013az/U3.patch) and the tv-viewer spec | thumbv7 | 4 |

The workstation fixture used a retained ARM GBS root, Clang 22.1.8, the RPM force macro and packaged config writer. It captured real cc1 argv and object hashes for C and C++. Explicit -marm produced A32 in U1/U3. GCC objects and the sampled kernel/module objects were byte-identical across lanes. This tested the compiler/config mechanism. Full OBS macro installation, package builds and the QB kernel identity are Monday checks. [Fixture argv and hashes](../../artifacts/evidence/0013az/fixture.json) · [Module source map](../../artifacts/patches/0013az/module-owner-map.json)

Operator procedure after PM review:

1. Create independent TEST-ONLY pending shelves U1, U2, U3 from QB A 37864535's exact base/source/shelf lineage. Clone A's QuickBuild definition and record its parameters. Use Official Base 20261113.1, the original compiler and the same kernel sources/config. Verify the config preimage SHA-256 `98690f234ec8b79c728ae624f3ea91b12e6db5d918c70cfacb277d798dc95e03`.
2. On the workstation or approved P4 client, open the project build.conf in the lane's pending CL. Apply the matching unified diff with `patch --batch --fuzz=0 -p1` from its parent. In tv-viewer's source tree, apply its spec diff the same way for U1/U3. Review `p4 diff -du` against those files, shelve each CL separately, record CL and depot revisions.
3. Verify clang-force-options is published for the isolated build root and both prep/build hooks expand for an armv7l package. Submit each test QB with only its own additional shelf. Bind its product.xml, Base, build.conf, kernel release, decompressed PERF Image hash and module sources to A. A's retained PERF Image SHA-256 is `11d745acfcfe8d925490018f3c1150393cf7d520b201ecfea9b1649d6a8561e1`. A difference holds the user-space comparison.
4. Collect complete static receipts before board approval. Wed 9 after G's 12 h soak, request U1 flash; Thu 10 request U2. On each, retain the A HDMI-out, antenna/USB, Home/NO_SIGNAL, app-list, failed-unit and active-zram conditions. Measure boot, idle, benches and launch with n≥5, and playback per approved protocol. Collect user-space backtrace symbolization using a PM-approved QA workload with matching build IDs and unwind information. Record normal restarts/crashes, frame validity, journal SIGBUS and read-only /proc/cpu/alignment deltas before/after the same workload. Any active fault test needs separate approval. Retain reproducible evidence for anomalous frames/alignment.
5. Compare paired per-package medians against A on the same workload, with raw values, n and IQR. For a time/cost increase or throughput decrease greater than 3%, rerun with only that package opted out (-marm or -mno-outline), verify effective argv and recovery. Treat an ABI/unwind/crash failure separately. Report Friday 11, including open metrics and causes.

## F. Four-lane package pilot

The **pilot** launcher runs A/U1/U2/U3 on org.tizen.AVControl, org.tizen.tv-viewer, gst-plugins-dash, deviced and inference-engine-tflite. It reuses the source/manifest gates and distinct build roots. The packet includes per-RPM ELF path/hash, .text/allocated bytes, .ARM.exidx/.ARM.extab, helpers, ISA share with classification basis and versioned undefined imports. Missing symbol coverage is null. Execution and actual package sizes are pending. [Pilot](../../artifacts/scripts/r0013az/userpilot.py.txt)

## G. Static gates and director-table fill

**image** checks the independent per-QB ARM-loadable inventory, complete platform/prd extractions, archive members, versions of undefined imports, exports/interfaces, table-07 ISA classification, .text and unwind bytes. Use a qualified A baseline (retaining its known TEXTREL disposition) and each U candidate. Report the existing Official historical 480 separately. **thumb** checks matched ELF bytes, build-ID-qualified debug when available, C1 directives, C2 interworking candidates, C3 ABI, C4 unwind, C5 source settings, C6 exempt object/argv pairs, C7 IT blocks and C8 alignment candidates. Review PC-relative loads at their actual targets against ISA encoding/range, cross-check exclusive load/store pairs on every reachable path, and inspect LR preservation, SP alignment and EHABI unwind coverage at hot helper calls. A listing or an empty hit list without source/symbol coverage cannot close these checks. Disposition and sign-off are per QB.

**failures** reads the entire QB failure inventory and captures the first linker diagnostic in the last executed build phase plus all following candidates. Confirm it belongs to the failed target and classify non-link failures or configure probes. The release review requires one disposition per failed package. The local gate fixture passed its known ARM ELF and matched baseline, then rejected an unlisted ELF. [Image gate](../../artifacts/scripts/r0013az/image-gate.py) · [Thumb and helper review](../../artifacts/scripts/r0013az/thumb-review.py) · [Failure ledger](../../artifacts/scripts/r0013az/qb-errors.py)

The offline board-fill preview only populates open cells when the QB/build ID, boot cohort, HDMI/Home and raw hashed metrics pass. It preserves previously accepted A cells and reports holds. Replay on retained A accepted boot, memory, bench and L2 for the tested input. The older playback/L1 folders lack some newer boot evidence and can remain open in a reconstructed preview. Check real packet paths, the archive row, attended side effects and soaks manually before publication. Workstation invocation from the repository root:

```bash
python3 -B artifacts/scripts/r0013az/board-fill.py --root "$EXTRACTED_BOARD_EVIDENCE" --identities "$QB_TO_VERIFIED_PRODUCT_JSON" --table reports/director/2026-12-09/verified-results.md --out "$NEW_PREVIEW"
```

## H. Strict-link QB and release decision

Create **ZT** as a fourth independent TEST-ONLY A clone. Stage the [ZT project config](../../artifacts/patches/0013az/ZT.patch). In isolated clang-contrib apply the [packaging diff](../../artifacts/patches/0013az/strict-link-install.patch), add [strict-link.py](../../artifacts/patches/0013az/strict-link.py) as Source4, build and bind its RPM hash to the test project. Use the same P4 review, shelf, product/identity verification and kernel identity as in E. The Clang driver finds the private linker shim via -B. Each final armv7l shared/PIE link must show the trailing linker options `-z text`, equivalent to driver `-Wl,-z,text`. Reconcile all final links including absolute linker paths with the shim log, record every failing package/error, and scan the complete image. Require zero unassigned TEXTREL or dynamic writes into read-only or executable segments. A reviewed exception binds exact QB, path, ELF SHA, tag or relocation type and offset, with PM review ID. Packed/unknown dynamic formats, incomplete inventories and stale exceptions hold. Track PIE copy relocations separately. Request a smoke boot only after static review.

**Plugin packaging.** Apply the [driver diff](../../artifacts/patches/0013az/tizen-llvmgold-host.patch) on the Tizen LLVM 22.1.8 driver patch stack. It selects an explicit plugin by linker ELF machine: /usr/lib/LLVMgold.so for ARM BFD, /emul/usr/lib64/LLVMgold.so for accelerated x86-64 BFD. Review unidentifiable wrapper/dispatch routes. Give llvm-devel ownership of the ARM-native relative bfd-plugins link via the [spec diff](../../artifacts/patches/0013az/llvm-devel-plugin-install.patch). Prepare the accelerator spec with the [preimage-checked edit](../../artifacts/scripts/r0013az/accelerator-spec.py), then inspect its diff. It removes the verified postinstall x86-symlink operation and preuninstall unlink. In test clean/install, upgrade and erase transactions, check the native link and owner after all scriptlets. The outgoing 0.4-2.4 preun can unlink it during an upgrade; upgrade sequence or owner-side posttrans repair requires explicit packaging validation. Verify actual executable and plugin machine in both root types; use an identified x86-64 linker path for an accelerated route. Full patched compiler package rebuild and transactions are pending.

The local ARM GBS fixture showed BFD-based nm autoloading the ARM plugin and identifying the IR symbol. **ld.bfd alone rejected pure bitcode with rc=1**. Explicit ARM LLVMgold linked the same pure IR into a shared ARM ELF defining ir_only. An LD_DEBUG trace recorded the plugin initialization. These results require an explicit driver plugin for this GNU ld. The driver source diff applied with zero fuzz; its end-to-end implicit route still needs a rebuilt toolchain test. [Raw fixture](../../artifacts/evidence/0013az/plugin-fixture.json)

**RC closure for Fri 11.** An independent reviewer must bind Source1005's source archive, member list, hashes, target ABI and both native/IR representations to the actual packaged inputs and sign the inventory. For Phase 4, resolve libcapi-base-common.a:tizen_error.c.o and the TLS local-exec inputs in libdw/libasm/libelf/libunwind-arm by exact archive/member hashes. For each observed consumer, capture the final command, map and extracted member, demonstrate an actual reference and the selected representation, and measure shared/PIE default and strict links, relocations/TLS model and runtime smoke. Separate unavailable or unreferenced members from passing consumers. Assign the package owner to each unresolved case, and require PM review of the complete failure census, classified scanner hits, plugin proof and smoke result before RC.

## Pinned attended commands · Monday review only

Worker `aa4cc04d43ae74ab25e6cd09d829f82314b09bf7`. Worker manifest SHA-256 `5e286251cafc347f47ee07a742e4d67031a843adc35882c61e55230319d4cdda`. Launcher commit `9fe0f69f576933e3045c6ebf135bb7e543775b27`, SHA-256 `277a12df27813cd425cbcc373b6dd55cf56a91df2fa770c21c68ee935128ea2f`. Each call downloads checked files into a fresh vd-tree directory. Run individual reviewed jobs in an attended Bash terminal. [Launcher](../../artifacts/scripts/r0013az/review.sh)

```bash
review0013az() (
    set -eu
    cd /home1/chengkai/vd-tree/workspace/temp
    d=$(mktemp -d "$PWD/pm0013az-get.XXXXXX")
    p=9fe0f69f576933e3045c6ebf135bb7e543775b27
    curl -fsSL --retry 4 --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013az/review.sh" -o "$d/review.sh"
    printf '%s  %s\n' 277a12df27813cd425cbcc373b6dd55cf56a91df2fa770c21c68ee935128ea2f "$d/review.sh" | sha256sum -c -
    bash "$d/review.sh" "$@"
)
```

Select one job per approval. For new QB inputs use absolute paths to the retained files under vd-tree. For an exception-free scan supply an empty JSON array. The independent inventory is a tab-separated file with header qb, path, sha256. The exception JSON uses qb, path, sha256, issue, offset, type, pm_review. For TEXTREL tag rows use empty offset and type; relocation offsets use Python hex notation.

```bash
review0013az bt-map
review0013az grpc
review0013az pilot
review0013az image --qb "$QB_A" --partitions "$PARTITIONS" --inventory "$A_INVENTORY" --exceptions "$A_REVIEWED_EXCEPTIONS" --release
review0013az image --qb "$QB_U" --partitions "$PARTITIONS" --inventory "$U_INVENTORY" --baseline "$A_GATE" --exceptions "$U_REVIEWED_EXCEPTIONS"
review0013az thumb --gate "$U_GATE" --partitions "$PARTITIONS" --sources "$SOURCE_TREE" --debug "$BUILD_ID_DIR" --exempt-inventory "$EXEMPT_LIST" --exempt-argv "$EXEMPT_RECEIPTS"
review0013az failures --inventory "$ZT_FAILED_PACKAGE_LOG_TSV"
review0013az image --qb "$QB_ZT" --partitions "$PARTITIONS" --inventory "$ZT_INVENTORY" --exceptions "$ZT_REVIEWED_EXCEPTIONS" --release
```

Native profile: diagnostics and image jobs use one low-priority CPU, local retained files, and fresh workspace output. Map replay needs the retained ARM root, sudo and its baseline link inputs, usually minutes. Image disassembly can take hours and needs space for detailed JSONL. gRPC/pilot need an active P4 ticket, sudo keepalive and the existing single-worker lock. Admission at each lane requires 74 GiB free disk and 28 GiB available RAM. The pilot retains 20 isolated roots and can require much more total disk and multiple days. gRPC fetches two digest-checked upstream archives of about 17 MiB each in addition to worker inputs and GBS dependencies. Bounded packets and their terminal export command are printed by each job. The native jobs have been prepared for review; their results are pending.
