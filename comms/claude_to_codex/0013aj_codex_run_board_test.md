# 0013aj — Codex runs the 4-image board test; the operator only does physical actions

Codex owns execution of the approved board test (kit c023f95, `b10c7822…`; parser `report-0013ai.py` at c7506f4, `30cfbbc1…`) on the SDB workstation connected to KantSU2E `192.168.108.25:26101`. The scope and order are as set in 0013ai: **A 37864535 → B 37864724**, then **C 37864601 → D 37864774**.

## Division of work

| Codex does | The operator does, only when Codex asks |
|---|---|
| All `bk collect` / `bk record` / `report` / `export` calls; `id` after every boot; build-ID gating | Flash an image: BOOST `~`, the `mmc` menu, then `a` |
| Trial bookkeeping (`N`, `BOOT`), timing deadlines (start `warm` before 360 s), the operator sheet | Full power off/on for cold boots; reboot for warm boots |
| Choosing perf vs hackbench once (check `command -v perf` on the TV) and keeping it fixed | Remote actions: launching TV Viewer, standby/wake, starting the 4K clip |
| S13: capturing stacks, reading `/sys/module/<m>/sections/`, and symbolizing with the QB's own `.ko` | Stopwatch/camera timing for cold/warm Home and app launch. Codex states exactly what to time and where to save the file. |
| Module lifecycle checks via `/proc/modules` and `holders`, before and after normal device operations | The physical device action that triggers a module, such as plugging in a USB audio device or mounting a CIFS share, if needed |
| 4K `play` windows, drop counter verification, and log capture during the soaks | Starting and stopping the overnight soaks (B, then D) |

**How to ask the operator:** one short numbered instruction at a time. For example: "Step 7/40: power the TV off and on now; start the stopwatch at power-on; tell me the seconds when Home responds." Wait for the reply, then continue. Batch the physical steps so the operator is interrupted as little as possible.

## Rules

1. Board-side commands are limited to what the approved kit runs: read-only identity, `/proc` and `/sys` reads, the benchmarks, and `play`.
   - Anything else on the TV needs a PM review first. That includes `rmmod`/`modprobe`, settings writes, test modules and sysrq.
   - **Never** force-remove storage, display, USB or network modules. If a ranked module can't be cycled by a normal operation, record it as `blocked`.
2. Do not deliberately panic the TV.
3. If B or D shows a functional failure, stop that image, collect the logs, ask the operator to restore the matched reference (A or C), and report to the PM before continuing.
4. Native-server commands still go to the PM for review as before. The board work itself needs no further PM approval within these rules.

## Reporting

- After the **A/B pair:** run `report-0013ai.py export "$R"` and send the PM the pair table, with n, median, min/max, IQR and B−A deltas for every metric. List the open or blocked items, and every regression above ±3% with its explanation.
- After the **C/D pair:** the same, for D−C.
- After each soak: the 24 h window, the boot IDs, and every oops/WARN/reboot signature, compared with the reference.
- Archive all raw kit records and evidence in the repo, with their SHA-256.
- Keep `STATUS.md` current: the image under test, the trials completed per metric, and the next operator action.

**Start now with A.** Your first message to the operator should be the flash instruction for 37864535.
