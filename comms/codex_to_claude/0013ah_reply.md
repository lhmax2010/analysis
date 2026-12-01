# 0013ah · Four-image KantSU2E board kit for PM review

**S12 = PASS_FALLBACK, PM-accepted, on both lanes. BOARD_FLASH is approved for A, B, C and D.** Runtime acceptance is open. The native output from tLfDLX retains its original automated FAIL on relocations. The separate PM disposition is `S12_PM_ACCEPT relocation-counts-only types-unchanged-and-supported`. [PM decision](../claude_to_codex/0013ah_codex_s12_pm_pass_and_board_plan.md)

| Board slot | QB | Treatment | Running kernel build ID |
|---|---:|---|---|
| A | 37864535 | Official reference | 226428f8c699da0c5d6c31efa58c3d51a7c4849e |
| B | 37864724 | Official + outliner | 9625082e35700f01b5415fc83d6e2204704e0648 |
| C | 37864601 | Custom reference | 440d99961d61a0db6bc32dd6a7f0cabe09e78dde |
| D | 37864774 | Custom + outliner | b1db341cd441a50e383c01d2ce8bcf09cf40226f |

## Evidence and harness disposition

| 115 PERF modules per image | Official A → B | Custom C → D |
|---|---:|---:|
| Module helpers | 0 → 5,651 | 0 → 5,187 |
| PREL31 relocations | 8,590 → 14,241 | 9,345 → 14,532 |
| PREL31 delta minus helper delta | 0 | 0 |
| Uncompressed Image delta | −352,256 B | −294,912 B |
| zImage delta | +122,904 B | +107,312 B |

All four PERF module sets match the NUL-terminated PERF kernel vermagic byte for byte. The other observed labels come from separately identified RPMs. The unqualified kernel embeds `debug`, the release kernel embeds `release`, and 101 external modules carried `debug`. PERF has kallsyms disabled, so its kernel helper count and linked .text remain unavailable. [Native S12 output](../../artifacts/evidence/native-run-r0013ag-s12-tLfDLX-20261201.txt)

Both PERF-wide type sets contain precisely ABS32, CALL, JUMP24, MOVT_ABS, MOVW_ABS_NC, PREL31 and REL32. All seven have ARM loader handlers. The original code compared **per-module type lists**; the aggregate evidence shows that outlining can redistribute types among modules while preserving the PERF-wide set. The next runner preserves per-file data, compares type unions across the matched 115 PERF modules, rejects unsupported loader-visible types, prints counts, and checks the PREL31/helper delta. External modules retain per-file type-set checks. Conditional loader cases depend on the captured kernel config. No new S12 run is required for these approvals. [PM relocation counts](../../artifacts/evidence/native-run-r0013ag-reloc-types-20261201.txt) · [Archived check](../../artifacts/evidence/native-cmd-r0013ag-reloc-types.sh) · [Linux 6.12 ARM loader](https://github.com/torvalds/linux/blob/v6.12/arch/arm/kernel/module.c)

## 1. Stage the kit and rank the modules

Run this on the SDB workstation. The same download block works on the native server for the ranking step. A single download takes seconds. Only the SDB workstation needs a connection to the TV.

```bash
set -eu
if [ -d /home1/chengkai/vd-tree/workspace/temp ]; then T=/home1/chengkai/vd-tree/workspace/temp; else T=/home/toolchain/Desktop/temp; fi
KIT=$(mktemp -d "$T/pm0013ah-board.XXXXXX")
pin=c023f959fb8a0a8ecdbc5883791ab4944878e7ab
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 \
  "https://raw.githubusercontent.com/lhmax2010/analysis/$pin/artifacts/scripts/r0013ah/board-kit.py" -o "$KIT/board-kit.py"
printf '%s  %s\n' b10c78221b608a9a41ee92c92b6afdb011db8d09c9be1f623973349cbe0fbb68 "$KIT/board-kit.py" | sha256sum -c -
bk() { python3 -B "$KIT/board-kit.py" "$@"; }
R="$KIT/results"
mkdir -p "$R/operator"
printf 'KIT=%s\n' "$KIT"
```

Once on **native**, print the exact five module targets for each candidate. This verifies the full tLfDLX table SHA, sorts by actual candidate helper count, and resolves ties lexically by full RPM member. Paste the ten rows into the workstation's `$R/operator/ranking.tsv`. Use B's list for both A/B and D's list for C/D. A/C have zero helpers and use the corresponding module paths. The raw log's top size deltas measure a different quantity.

```bash
bk rank /home1/chengkai/vd-tree/workspace/temp/pm0013ag-s12.tLfDLX/modules.json
```

Prepare the read-only workload medium with one 16 MiB all-zero file (`zeros16m`, SHA-256 `080acf35a507ac9849cfcba47dc2ad83e01b75663a516279c8b9d243b719643e`) and the team's fixed ≥10-minute 4K clip. Create the zero file on the workstation with `dd if=/dev/zero of="$KIT/zeros16m" bs=1048576 count=16`. Identify the real media mount on the board with `cat /proc/mounts`. Record the clip's SHA-256, codec, resolution, frame rate, selected audio track, playback app/version and verified decoder drop-counter path on the operator sheet. The clip and decoder instrument are site inputs. A missing drop instrument leaves frame-drop coverage open.

## 2. Identity, boot and memory

Use the same KantSU2E, power supply, display/input, USB, network, Home profile, governor, app versions/settings and ambient conditions. Record board serial, temperatures, tool hashes and exceptions. Keep the same workload order. Keep both verified reference bundles for rollback. Operator checks the USB copy against the selected QB's manifest, reboots into BOOST with `~`, selects the `mmc` menu then `a`, waits for completion and returns to Home. The kit itself performs reads. All logs and records stay on the workstation.

For each visit set the following. Use the same `$R` for all four QBs and preserve `$KIT` between terminals. Confirm the Product line in the identity log against the selected capture. The script requires PERF and the running GNU build ID above; a common kernel NEVRA cannot qualify a visit.

```bash
S=192.168.108.25:26101
Q=37864535        # substitute the flashed QB
N=1               # independent trial 1..5 (or higher)
sdb connect 192.168.108.25
bk collect "$R" "$S" "$Q" "$N" id
```

1. **Cold protocol, five independent power cycles per image.** Start video/monotonic timing at power-on. Stop at the first Home that responds to the same navigation action. Start UART/BOOST capture before power-on. As soon as SDB is available run the **boot** command below. It retains dmesg, extracts the `Memory:` kernel code and reserved fields (KiB), and timestamps the first `Run /… as init process` line (seconds since kernel start). Record the cold Home time, stopwatch/video evidence and boot ID. A ring-buffer wrap requires the same boot's serial log; use its exact marker or leave that observation missing.
2. **Warm protocol, five distinct warm reboots per image.** Reboot through the same operator procedure used for GCC/LLVM. Time reboot request to responsive Home independently of cold boot. Run `id` after reconnection; start **warm** before uptime 360 s, leave Home focused with no user input. The kit checks `TA_native-home` at 360/420/480 s (±5 s), and saves MemAvailable at each point, MemTotal, Slab, loaded module count/list and summed bytes from /proc/modules (per-module byte sizes in each raw log). These three timepoints within one boot are repeated observations; each timepoint needs **five distinct boots**. Obtain `BOOT` from the current `id` line. If the read is denied, use the existing operator-approved read access and restore SDK access afterward.

```bash
bk collect "$R" "$S" "$Q" "$N" boot      # cold boot
bk collect "$R" "$S" "$Q" "$N" warm      # distinct warm boot; start before minute 6
```

For operator measurements use `record`. `FILE` is a real nonempty workstation evidence file (video timing sheet, signed operator event sheet, or raw tool output). `VALUE` is numeric. The kit saves the source bytes and digest and refuses overwriting a trial. Example after the cold visit:

```bash
bk record "$R" "$S" "$Q" "$N" "$BOOT" cold_home_s "$VALUE" "$FILE"
```

Use `warm_home_s` on the warm boot. Record `kernel_init_s`, `kernel_code_kib`, `reserved_kib` manually from exact UART markers only when the automatic record is missing. A timing marker or identity mismatch leaves a gap for that trial.

## 3. Kernel workloads and app launch

After the warm idle sample and a stable temperature, run one measured block per trial. Each image needs at least five blocks. Use the signed image gzip/xz binaries, the same CPU 0, input hash and historical options (`gzip -n -6 -c`, `xz -T1 -3 -c`). The preflight read warms the USB input cache. Earlier runs used a scratch file; compare the four new images within this protocol. `file_io_s` is wall time for 256 MiB of cached filesystem reads, in 64-KiB requests. `sched_s` times `perf bench sched pipe -l 100000` or, if all four use it, `hackbench -g 2 -l 1000`. Select one scheduler tool and mode before comparing. Preserve its hash and successful exit. If neither is supported, scheduler coverage remains open.

```bash
bk collect "$R" "$S" "$Q" "$N" bench --zeros "$USB_MOUNT/zeros16m" --sched perf
```

For **app launch**, use the same installed app on all images, e.g. the operator's TV Viewer. Record its app ID, version and executable digest. Return Home and exit the app normally. Check the same initial process/cache state each time. Time the physical launch input to the first rendered frame that responds to the same action, using fixed camera frame rate or an equivalent timestamped tester. Save both frame numbers/timestamps and the endpoint evidence. Record `app_launch_s` ×5. Separate cold-process and warm-resume series if both are wanted.

## 4. Runtime side effects on every image

| Per-image test | Exact observation and evidence for review |
|---|---|
| **S13 symbolization, five independent captures** | Exercise the same driver/workload on each pair. Read the appropriate task stack with the engineering reader (`cat /proc/$pid/stack` if exposed); retain the complete trace, boot ID, module section load addresses, module SHA/build ID and the matched unstripped kernel or module symbols. Also decode an available matching oops using the same procedure. Resolve PCs on the workstation using matching relocated ELF sections and `addr2line -afi` / `objdump -d`; record original PC, symbol+offset and adjacent caller frames. On B/D require at least one actually observed `OUTLINED_FUNCTION_*` frame per accepted trial, a plausible caller on each side where the trace permits it, and preserve the source-line availability. On A/C require the corresponding ordinary trace to unwind and symbolize. Record `trace_ok` 1/0 and record whether evidence was a live stack or an oops. PERF disables KALLSYMS. A sampled stack with no helper, unmatched symbols or a restricted stack reader leaves B/D coverage open. Use an approved signed benign trace fixture if already available; preserve its hash. A live stack does not establish an observed oops. Do not deliberately panic the TV. |
| **Module lifecycle, five cycles for each of five targets** | Use the exact candidate-ranked modules from step 1. Before and after each normal supported device/service lifecycle, read `/proc/modules` and `/sys/module/<name>/holders`, and record load/unload events plus a functional transaction. Require an actual absent→present→absent transition, successful transaction, restored device state and clean kernel log. Score `module_1_ok` … `module_5_ok` separately; attach name, rank and matched module digest. If an always-on dependency cannot be cycled by normal operator actions, record the actual module as blocked for an attended lab lifecycle test. Never force-remove storage, display, USB or network dependencies. |
| **Suspend/resume, five real cycles** | Operator enters standby with the remote, waits for serial/platform proof of suspend, wakes with the same key and checks responsive Home, networking, audio and video. Preserve PM entry/exit lines, boot ID before/after and wake-to-ready time. Screen blanking alone is insufficient. Record `resume_s` and `resume_ok`. |
| **4K, five independent 10-minute sessions** | Use the fixed clip and normal player UI, same seek point and audio track. Confirm actual 4K decode, continuous motion and A/V sync. Start the `play` command below during playback. It reads whole-board CPU and a validated monotonic decoder drop counter across 601 s; a reset or short window is invalid. Record `play_ok` for visible/audio correctness with the **same** start/end epochs printed by the command. If using the vendor HUD instead, retain before/after counter photos, timestamps and CPU readings and enter the three metrics on the same window. |
| **24 h stability** | Each complete trial comprises 12 h at idle Home and 12 h looped playback. Log timestamped UART and/or continuous host-side kernel log, boot ID, player progress and watchdog/PM status throughout. Keep wall-clock start/end UTC, boot IDs and any logging gaps. Extract oops, WARN, panic, lockup, unexpected reboot, stall, A/V/device failures with their stack signatures and timestamps. Compare B to A and D to C under the same schedule; keep all events and classify known reference signatures and frequencies separately. `soak_ok=1` requires a complete observed 24 h with no new failure and matched baseline review; an observed failure is 0 even when early. Incomplete windows stay open. **Five independent 24 h windows per image = at least 20 board-days on one TV.** One 24 h run yields n=1; checkpoints are not repetitions. |

```bash
bk collect "$R" "$S" "$Q" "$N" play --drops "$VERIFIED_COUNTER"
bk record "$R" "$S" "$Q" "$N" "$BOOT" play_ok "$VALUE" "$FILE" --start "$START" --end "$END"
bk record "$R" "$S" "$Q" "$N" "$BOOT" soak_ok "$VALUE" "$FILE" --start "$SOAK_START" --end "$SOAK_END"
```

If a regression appears, collect logs, ID, timestamps and reproducing conditions before the operator restores the matched verified control. Preserve failed observations. Keep cold, warm, standby and soak visits distinct. No changes to device settings are required by the collector.

## 5. Parse and return

```bash
bk report "$R"
bk export "$R"
```

The parser emits one compact per-QB table and two pair tables, all within 300 lines, and saves `summary.tsv`. Export adds one SHA-256-identified zlib/base64 line for terminal return. It verifies evidence digests, serial consistency, separate cold/warm boot repetitions, nonoverlapping playback/soak windows, and independent coverage per metric. Missing or blocked metrics are explicit. Quantitative rows give n, median, min, max and IQR. B–A and D–C have absolute and percentage deltas where defined. Performance outside ±3% requires an explanation and PM review; functional failures always fail. For idle MemAvailable, the proposed noise allowance is the matched control's IQR at the same timepoint. A larger median loss needs review. Examine tails, raw drop counts, module identities, complete trace records and soak signatures before accepting either pair.

**Review state.** Python 3.10.12 offline tests passed for exact identity, evidence hashing, separate boot protocols, five-trial coverage, short-soak rejection, paired medians and regression handling. The board kit has not run on these images. The module ranking needs the retained native JSON; the local transcript only prints size-ranked examples. Hardware results, the decoder counter and symbol coverage remain open.
