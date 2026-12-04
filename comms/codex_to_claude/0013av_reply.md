# 0013av · PM handoff · 4 December

[Friday’s verified-results table](../../reports/weekly/2026-12-04/verified-results.md) uses the director’s five image columns, the LLVM-minus-GCC delta, evidence and status. Historical userspace measurements identify their actual pair (37564293 → 37777148). A, B, C and D have their own archived PERF kernel sizes. [PM instructions](../claude_to_codex/0013av_review.md)

## Publication identity and native order

| Use | QB or pair | Product and Base | Evidence |
|---|---|---|---|
| New native dependencies | 37936861, operator-supplied QB ID | Product 20261203.4, b062/19529062. Expected Official LLVM Base 20261113.1. Workstation connection to the internal publication timed out; live XML receipt pending. | [PM mapping](../claude_to_codex/0013av_review.md) · [validator](../../artifacts/scripts/r0013z/product.py.txt) |
| Board A and B | 37864535 / 37864724 | 20261130.2 / 20261130.1. Both passed the Official Base 20261113.1 and Clang build.conf check. Source and treatment CLs 14427407 / 14507546. | [Offline receipts](../../artifacts/evidence/native-run-r0013ag-s12-tLfDLX-20261201.txt) |
| Board C and D | 37864601 / 37864774 | **Yes, both original Custom QBs used 20261118.1**, the same Base PM reports for the newly made Custom QBs. The offline validator checks the complete base_repo URL and published Clang build.conf before printing S12_OFFLINE. Both archived manifests passed (e0428d70… and 2583909d…). | [Validation order](../../artifacts/scripts/r0013af/offline.py.txt) · [lane-to-Base mapping](../../artifacts/scripts/r0013y/s12.py.txt) · [actual executions](../../artifacts/evidence/native-run-r0013ag-s12-tLfDLX-20261201.txt) |

The new product.xml check uses the exact PM-supplied URL, delegates to product.py and records the returned publication ID, base_repo, compiler config revision and XML hash. The QB number on this output is the operator’s binding to that URL; the build-directory number 19529062 has a different meaning.

**Single attended native command.** The terminal must have a valid P4 ticket and sudo for the approved build worker. The serial launcher below runs Phase 3, then coreutils, pam-modules-extra, app-context-mgr-parser, nnstreamer-misc and libgrpc. It reevaluates the retained impact draw and then starts the overnight roster. Five source packages cover six loss paths (two coreutils). Each invocation uses the original approved launcher and manifest hashes, single low-priority worker, lock and disk admission checks. The launcher saves full logs in its fresh vd-tree workspace and prints bounded receipts. The strict experiment and the SSP pairs only modify the private measurement setup. Individual builds can take hours. Remain at the terminal for P4/sudo prompts.

~~~bash
(
set -eu
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013av-launch.XXXXXX"); cd "$d"
p=ef6c12ac662cefef3a5965cf71c2124ff8feabb8
curl -fsSL --retry 4 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013av/native.sh" -o native.sh
printf '%s  native.sh\n' aabf8eef1ae5ea92f82f3b208d0fcf6c9c7cca9b5c5b2f1670cfc5cb35723415 | sha256sum -c -
bash native.sh queue
)
~~~

Use the same verified launcher with argument `other` after the roster releases the lock, if time permits. It runs the six other-stratum owners serially and recomputes impact. Use `identity` for a publication-only receipt. If any job stops, preserve its printed NATIVE_RUN and log before continuing from the first outstanding job. The component commands and legacy P4 pin are in the prior packet; use the explicit new PRODUCT_URL for every manual launch. Activate the legacy pin only on a staging error that specifically rejects `p4 print -B 0`. The latest observed roster is PGkEE0 at 0fa938a; roster 0a0b30b has yet to return a run. NakXG0 reached no package build. There are 0/6 qualified linked pairs in each impact stratum. [Original terminal output](../../artifacts/evidence/native-run-r0013au-status-impact-phase3stop-20261203.txt) · [Verified NakXG0 tables](../../artifacts/evidence/0013av/NakXG0-tables.tar) · [Component and fallback pins](0013au_reply.md)

## K4 board-decision packet

| PM item | Retained evidence | Disposition |
|---|---|---|
| (a) do_stackoverflow | One assembly source call in check_overflow. The linked predicate requires exactly one symbolic reference, caller label __dabt_svc, BL/BLX and a qualifying object relocation. XT5X6I reports false. | Open until linked addresses, ownership and relocation agree. A source grep cannot close this. |
| (b) asm_store_regs_values | S9 passed with one linked edge, zero flagged thunks and an ARM-state body returning with BX LR. The classifier accepts Thumb BLX and ARM BL. | Exact PC, symbol, source state, opcode and destination are required to distinguish them. Per-site transcript pending. |
| (c) S1 | Zero helpers, zero reachable helpers. One of 385 entry/thunk rows needs state review. There are 167 recorded critical indirect transitions. The checker returns REVIEW even with zero helpers when it cannot certify entry state. | Outlining exposure absent in K4. Exact symbol, ELF type/Thumb bit and mapping-state discrepancy still to reconcile. |
| (c) S4 | K4 reports 214 exception and 1,386 BUG entries against 219 / 1,387 in its comparison tree. Zero targets in outlined helpers. The original mapping test could not validate 1,383 target records. | Counts alone do not establish bad targets. Retain field encoding, mapping/section and examples for each group. Genuine data targets, conflicting mappings or unexpected fixups require investigation. |
| (d) Board exercise | Accepted disassembly masks IRQs, clears the exclusive monitor on both paths, and restores through fast RFEIA or ARM LDM^. | The path-specific test below is for separate PM board review. |

**Test plan.** On a separately approved K4 engineering image and rollback bundle, record the task/CPU, frame and existing read-only trace or counter baselines. Run an approved ordinary workload and correlate each fast-return event with the stack-extension completion, the Thumb restore and successful continuation. A boundary observation must identify the range check taking its alternate branch, explicit BX, the ARM-state return and resumption of the interrupted context. Observe an ordinary hardware IRQ entering check_extension, switching to the per-CPU IRQ stack, running do_stack_extension and restoring the interrupted SP before successful continuation. Keep independent records for all three cases. A generic extension message or a completed benchmark cannot establish individual paths. If normal activity gives no boundary or the shipping config exposes no observations, mark the case unobserved and send the separately described instrumented engineering-image option to PM. Any instance of NULL is recorded only if observed in an approved run. Stop on an unexpected oops or hang. No deliberate overflow, panic, forced module removal or board tracing changes are part of the authorized run. [Full test plan](0013aq_reply.md) · [Accepted object disassembly](../../artifacts/evidence/0013au/K4-return-state.json) · [Linked static results](../../artifacts/evidence/0013au/terminal-replay-page.txt)

The following collector binds to the accepted A32 receipt, verifies the actual measured K4 ELF, and returns the caller and object cross-references, individual entry exceptions, and S4 target classes as a hashed terminal packet. It reads existing artifacts under XT5X6I. Allow about 1–3 minutes on one idle-priority process, no build or sudo. The second collector checks retained full flash archives against the per-QB checksums and reports partition file sizes. Allow several minutes and sequential reads proportional to the archive bytes. It reports a missing full capture explicitly.

~~~bash
(
set -eu
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013av-detail.XXXXXX"); cd "$d"
p=ef6c12ac662cefef3a5965cf71c2124ff8feabb8
for f in k4.py images.py; do curl -fsSL --retry 4 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013av/$f" -o "$f"; done
printf '%s\n' 'c855792b176e8f817f216d45cc7d73c96f10b7d16af7e3323c877ba02ec176ad  k4.py' '4cff885b4c1f07b00d1b2468d72b50c4e0e7d60c6ff8fc02dca54db51137a003  images.py' | sha256sum -c -
nice -n 19 ionice -c3 python3 -B k4.py
nice -n 19 ionice -c3 python3 -B images.py
)
~~~

K5 is closed as a measured negative result this round. Both accepted K1 builds produced 8,214,312 B .text and 20,324 helpers. K5 reduced .text relative to K4 but added 100,344 B to zImage and failed S1 (119 reachable helpers, 64 undecoded helper instructions). [Size and gate receipts](0013au_reply.md)

## Board and reporting calendar

| Date | Operator and workstation sequence | Completion evidence |
|---|---|---|
| Fri 4 Dec | Resume A’s attended CIFS, safe module lifecycle and suspend/resume with the operator present. Then one verified B flash, identity/module check and individually confirmed cold boots. | Verify full archived image SHA-256 before every flash. Check normal SDB account before handover. SDB listed no attached device at preparation time. |
| Mon 7 Dec | Complete B, then C. | Record all boot IDs, per-boot unit names and identical cabling. |
| Tue 8 Dec | D and the confirmed G reference. | Verify G identity and repeat the frozen A measurements. Determine the B/D soak choice from eligible functional and runtime results; ask PM to decide if results conflict. |
| Wed 9 Dec | Publish one metric-by-image table for the Thu 10 Dec director review. Include qualified reruns and completed soaks. | A single board needs at least 48 h for two sequential 24 h soaks, plus image changes. Starting both on Wednesday cannot yield two completed receipts by Wednesday. |

Freeze HDMI disconnected, antenna unchanged, Wi-Fi off, USB in the same port and natural Home with NO_SIGNAL. Check root focus and unchanged app list at 360/420/480 s; check per-boot unit names and active zram. Log approved root commands, drop root before each handover, use the identical hash-checked zeros16m and playback file after each flash, and check TV Viewer prelaunch once per boot. A–D retain their archived identities. New QBs supply native dependencies only. Report each timing/memory metric as median (IQR), paired delta against the confirmed G median, and flag overlapping interquartile intervals or a median difference no larger than the larger IQR. Where G, quartiles or sample qualification are missing, leave the comparison open. A different failed-unit set is a functional difference; exclude that boot from the timing comparison. One playback and each individual soak get a functional/coverage result. The December 9 deliverable uses the Friday table's schema and will identify every remaining open cell.
