# 0013am — Overnight plan: the operator is out of the office until tomorrow

The operator is away until tomorrow and cannot do physical steps (power cycles, flashing, remote presses). Keep working autonomously within the rules below, and queue every physical step for the morning.

**Evidence (archive):** `native-run-r0013al-manifest-and-phase2-part-20261202.txt`, sha256 `4e059dfc7ba95f32976f07bc03aba0eff55818e6e129cff08ea8da716afa677f`. It holds the manifest stat/sha and the Phase 2 result part (archive `442c9ef8…`).

## 1. Board, overnight (no operator)

Continue on image A, without physical steps:

1. **A TV Viewer cold launch ×5.** Approved new TV action: launch TV Viewer yourself as root with the platform launcher (`app_launcher -s <TV Viewer appid>`, or the equivalent), after making sure it isn't running (cold process). Close it with the platform's normal terminate call (`app_launcher -t <appid>`) between trials; no kill -9.
   - Time it from the launch call to the app's own "launched / first frame / resumed" log marker, using the same marker on all four images. Record which marker was used.
   - This replaces the camera timing. Record it as a protocol change, and use the same method on B, C and D.
2. **A 4K playback ×1, only if** you can start the existing `/root` test clip in the standard player with a launcher command (app control with the file URI) as root, and verify hardware decode plus the drop counter from logs. Otherwise queue it for the operator.
3. **A side-effect pass:**
   - **S13 module trace:** capture a live stack from a task inside one of the ranked modules that is loaded and active without extra hardware (for example ext4 if `/opt/usr` or `/opt/media` is ext4). Symbolize it with that QB's `.ko` and `/sys/module/<m>/sections/`.
   - **CIFS:** needs a share mount, which is a write; not approved overnight. Queue it.
   - **Module lifecycle and suspend/resume:** need devices or the remote. Queue them.
4. Allowed actions: warm reboots via `reboot`, root reads, the approved bench and dd commands, and the launcher calls above. Nothing else.
5. At the end of the night, run `sdb root off` and leave the TV on A at Home.

**Morning queue for the operator,** as one numbered list:
- the remaining physical A steps;
- then flash B (37864724);
- then B's cold power cycles ×5.

Send the **A summary table** (cold, warm, memory, bench, syscall/pipe, app launch, with n, median, IQR) as soon as A's measurable items are complete.

## 2. Native results to process (no operator needed)

### (a) Package-worker shelves manifest

The operator confirms he added the x86 issue shelve CL as the **final line** of `manifest/tizen10.0_shelves_1116_ffmpeg_seek_ltoexp2.txt` (mtime 2026-11-27 18:08 +0800, sha `db1fc26d…`). It is also used for VD Cosmos building, and the final line may be ignored for our runs.

**PM decision:**
- The worker must verify that **the current file minus its final line** reproduces the pinned bytes exactly (sha match), and that the final line names no shelf touching any canary or roster package.
- If both checks pass, stage that pinned-equivalent copy into the run directory and continue.
- If either fails, stop and report.

Prepare a new pin and command. The operator will launch it tomorrow.

### (b) The rev3 HQ 06/07 tables

From the 42 lFqRpQ parts (in the 0013al evidence): deliver the markdown tables plus the changelog.

### (c) Phase 2 results (decoded by the PM; confirm from the archive)

| Route | Non-PIC absolute input (`abs`), default policy | Same, strict (`-z text`) | PIC control |
|---|---|---|---|
| **gnu-native** (GNU ld) | **links shared and PIE, TEXTREL = yes** | rejected | links, no TEXTREL |
| **gcc-driver** (GNU ld) | **links shared and PIE, TEXTREL = yes** | rejected | links, no TEXTREL |
| **lld-native** | rejected (lld defaults to `-z text`) | rejected | shared links; **PIE control rc=1 (harness issue)** |
| **llvm-plugin** | rc=1 for every case, **including the PIC control** | rc=1 | **failed: harness / route not working** |

**PM finding:** the GNU ld routes (native and GCC driver) silently accept non-PIC code in shared libraries and PIEs under today's default policy; only `-z text` stops it. This confirms the HQ PIC design's native-path risk. It supports adding `-Wl,-z,text` to the armv7l LLVM build.conf, which is Phase 3.

**To fix:**
- Make the llvm-plugin route work: check the plugin path, LTO plugin options and the fixture driver, then re-run it, with the PIC control passing first.
- Fix the lld PIE PIC control failure.
- Explain the `rel`/`mov`/`tls` rc=1 rows (expected rejections, or harness failures).

Give a new fixture pin; the operator runs it tomorrow.

### (d) bt-service

No map was retained; record the attribution as open. Explain the 477 read errors.

### (e) Thumb-2 control (`2d7039b`)

No output has been received yet. If the operator starts it before leaving, process `A32_RECEIPT` in the morning and prepare the K4/K5 step.

## 3. Morning deliverables, in one message

1. The A summary table and the morning operator queue.
2. Three new pins/commands for PM review: the pkg worker with the manifest rule, the fixed Phase 2 fixture, and K4/K5 if the control passed.
3. The rev3 06/07 tables.
4. The Phase 2 matrix confirmation.

No GitHub submission from the Native Server.
