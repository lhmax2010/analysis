# 0015 portable benchmark procedure

Use this procedure for KantSU2e and X24UL on the TV lab LAN. Update 7 applies from the next boot. The earlier R2 boots used the same timed A–G collection with the R2 counts 56,000 / 33,190,000 / 144,300 in their receipts and without P1/P2. Their workstation collector is preserved byte for byte at `c2046a5`.

The board owner completes OOBE and confirms the intended image. For R3, Update 8b uses UserGuide opened by the owner before the round. Record the image's own foreground state after reboot. Keep the TV untouched through A–E. The no-signal input rule still applies to the earlier Update 7 path. Use the remote for F after the collector cue. The procedures create receipts on the workstation. The only system actions during a run are the authorized warm reboot, SDB root restoration, temporary OUTPUT rules, cache drops and the owned benchmark files. Keep developer mode 1 and leave signing, the CPU stability monitor, Factory settings and package state as set by the owner.

## Workstation commands

Run from the analysis checkout. Use Python 3.10 or newer and the standard SDB client. The frozen four-file kit is in `.0015/bin`; the SHA-256 pins and workstation build procedure are in [build.txt](kit/build.txt) and [PROTOCOL.md](kit/PROTOCOL.md). Use the same frozen files and the same workstation SDB route for both platforms. This command pins the reported BUILD_ID before reboot and ties every capture to the new boot ID. The serial is the only target value to change on this lab network.

```sh
kit=tizen-lite-llvm-kernel/benchmark/kit
serial=192.168.108.25:26101
PYTHONPATH="$kit" python3.10 -B -u "$kit/round/collect_u7.py" \
  --serial "$serial" --ready-userguide --output-dir .r3
```

Use `192.168.108.26:26101` for the other KantSU2e or `192.168.108.13:26101` for X24UL. The R3 command writes under `.r3/<serial-with-underscore>/<BUILD_ID>`. Use `--ready-no-signal` and the default output path for the earlier Update 7 condition. Keep one root per cohort and retain all attempts there. The command runs one warm boot and records failed attempts. Repeat only under the same owner-approved TV condition, to a maximum of five attempts or three valid timed boots per image. Each boot needs its own playback confirmation if the remote is available. A pending F call is tied to its boot ID.

The board-side snippets below are sent through `sdb -s "$serial" shell` by the collector. The transport wraps their output in gzip with a return-status marker. The commands are listed for review and troubleshooting. Run the collector once per planned attempt.

## A and P1 at reconnect

1. Read `cat /proc/sys/kernel/random/boot_id /proc/uptime /etc/tizen-release`. Record the pre-boot dump listing, then issue `/usr/sbin/reboot`. Reconnect for up to 180 s with `sdb connect "$serial"`. Require a different boot ID and the same expected BUILD_ID.
2. Issue `sdb -s "$serial" root on` once on the new boot and verify `id -u` is 0 on that boot. Save the exact command, output and UID. If it fails, stop on that board. Confirm `buxton2ctl get system db/sdk/develop/mode` returns `Int32: 1`.
3. Read `cat /proc/version /proc/sys/kernel/tainted`, `grep '^MemTotal:' /proc/meminfo`, `getconf CLK_TCK` and `od -An -w8 -tu4 /proc/self/auxv | awk '$1==17'`. Capture `dmesg | grep -m1 'Memory:'`, `journalctl -k -b --no-pager` filtered to the early memory line, and `grep -Ei 'System RAM|Kernel code|Kernel data|Kernel rodata|reserved' /proc/iomem`. Record an unavailable early line and use the retained iomem data.
4. Before adding rules, record `/sbin/ip -4 route`, `/sbin/ip -6 route show default`, `netstat -nt` and the OUTPUT chains via `-S OUTPUT` and `-nvxL OUTPUT --line-numbers`. Verify the established SDB peer is the workstation at `192.168.107.10`. The existing collector uses these temporary rules on eth0.

   ```sh
   /sbin/iptables -I OUTPUT 1 -o eth0 -d 192.168.107.10/32 -p tcp --sport 26101 -j ACCEPT
   /sbin/iptables -I OUTPUT 2 ! -d 192.168.108.0/24 -o eth0 -j DROP
   /sbin/ip6tables -I OUTPUT 1 -o eth0 -j DROP
   ```

   Require a successful SDB reply and a nonzero exception counter before the DROP. Use the IPv6 rule only if ip6tables exists. Run `ping -c 2 -W 1 1.1.1.1` and check that the IPv4 DROP counted packets. Keep the original chain and default route intact. If isolation is rejected, roll back only these additions and flag the boot. Coordinate a common online condition across images with the PM before proceeding.
5. Record DTS model/chip, `/proc/device-tree/{model,compatible}`, LVDS status and mode, eMMC name and SHA-256 of its CID and any readable serial. Check the expected hardware for the authorized target. Require the KantSU2e model and expected MemTotal for the running kernel. Images (1)/(2) require 807,608 kB. Images (3)/(4) require 807,924 kB. Stop on a mismatch. In A of the first boot of a new image, require the exact `System RAM` ranges in `/proc/iomem` to match the same board’s R3 receipt. Use the early kernel `Memory:` line from dmesg, or the current boot’s kernel journal if dmesg has rolled over. Record MemTotal as a result. Compare the kernel segment totals if both lines are available and mark the explanation unverified if either line is missing. Capture `lsmod`, `ls -ln /dev/dvb/adapter0/frontend0`, `systemctl --failed --no-pager --no-legend`, and `systemctl show '*.service' -p Id -p NRestarts --no-pager`. Read module hashes and vermagic from `/lib/modules/linux/kernel/tztv_tuner*.ko` and the tuner/kernel `rpm -q --qf '%{NAME} %{VERSION}-%{RELEASE} %{VCS}\n'` data. For KantSU2e require both fixed modules, frontend0, tuner VCS 14425620 and zero PipelineTV aborts. Verify the expected module section policy for the image as part of image preflight.
6. Record package versions and install times as in G. For P1 record `cat /proc/uptime; ps -o pid,etimes,comm -p $(pidof bt-service); dmesg | grep -c 'kpi_fault_info.*bt-service'`. If pidof/etimes cannot supply elapsed time, scan the exact `bt-service` comm via `/proc/<pid>/stat`. Compute elapsed as uptime minus starttime divided by CLK_TCK. The shell and evaluator in [fixed_state.py](kit/round/fixed_state.py) record the method, PID, age and fault count. For the current Update 12 rule, PASS requires an elapsed time within 120 seconds of uptime. Dmesg fault and RT throttling counts show only what remains in the ring and are supplementary. In A also read `journalctl -b -k --no-pager -o short-monotonic`. Count `kpi_fault_info` in its timestamped kernel lines and label the source, or record that the journal supplied no kernel lines. An unavailable journal does not change P1.

## Update 8b TV receipts

In A and at both ends of each 60 s P2 window, collect `aul_window get_focused_pid`, its focused PID's `/proc/<pid>/comm`, `app_launcher -S` for the app ID and the first focused/visible entries from `aul_window foreach_window_stack`. Check video-decoder device opens with read-only `fuser /dev/videoN` and look for recent VDEC, video-plane and player events in dmesg and dlog. An open device alone cannot establish active decode. In A, use two `bms-service` CPU readings five seconds apart. Use the 60-second P2 readings for the streaming gate. On the first boot with the P2 windows recorded, a rate above 10% of one core in either window stops the board before its next boot. On later boots that rate invalidates the individual capture. Keep the receipts and skip E on a failed P1, failed P2 or a stopped streaming gate. The first-boot gate records a hold if bms-service CPU cannot be established.

## Update 11 measured-boot HDMI1 rule

HDMI1 did not survive the Update 10 persistence reboot. For Update 11, use the pinned `collect_u7.py` at SHA-256 `227991854f3be1b284f603153359c0bff9f69e4e3a1164710bc40bb34d35e452` through [collect_u11.py](kit/round/collect_u11.py). The wrapper performs one authorized HDMI1 selection at the end of A on every measured boot. It then uses the same frozen kit and C, B, D, E and G collection. Read-only TV and source observations continue at both endpoints of each P2 window. The pre-reboot source may be TV.

From the same lab checkout, set the serial and verify the expected BUILD_ID for the selected image. The syntax is the same for each board. A run uses one new warm boot and writes the `.r3/u11/<serial>/<BUILD_ID>/attempt-NN` receipts. Keep all attempts in that cohort. Stop at three valid or five attempted boots.

```sh
PYTHONPATH="$kit" python3.10 -B -u "$kit/round/collect_u11.py" \
  --serial "$serial" --expected-build "$build_id"
```

For R3b pass `--expected-memtotal 807924` on every attempt. On the first boot pass `--r3-iomem "$r3_receipt"` with the same board’s published R3 `A-iomem.txt.gz`. On the first .25 boot also pass `--check-sim`. After SDB UID 0 is verified, the collector lists the loaded `sim` module and its exposed sections, reads the installed SIM payloads through SDB pull and checks their section tables on the workstation. Save the payload hashes and section tables with A. A missing or failing required image check stops the attempt.

After the A reads and early P1, derive the discrete key and the input device on the current boot with these read-only commands.

```sh
enlightenment_info -keymap 2>&1 | grep -E 'XF86DiscretHDMI1|XF86DiscretSourceTV'
for d in /sys/class/input/event*; do echo "$d" "$(cat "$d/device/name")" KEY=$(cat "$d/device/capabilities/key"); done
```

The evdev code is X keycode minus 8. Read the key bitmap as 32-bit words from the right. Select a device that supports bit `code % 32` in word `code // 32`, preferring the identified IR receiver. Verify UID 0, the 32-bit ABI, the boot ID and the device name and character node. Read `/proc/uptime` on the board immediately before writing. When that uptime is below 200 s, write one 16-byte input_event with type 1, the derived code and value 1, followed by a zeroed 16-byte EV_SYN. Wait 0.2 s and write the same pair with key value 0. The script uses the exact `printf` octal form from Update 10 GO, with the low/high bytes of the current boot's code. It saves the command, board uptime, bitmap and completion receipt. A failed or uncertain write is not replayed on the same boot.

Wait 15 seconds. Record `buxton2ctl get memory memory/eden/source/current_source` and `buxton2ctl get memory memory/system/source_type`, the app with focus, recent decoder/player evidence and decoder device opens. Measure `bms-service` CPU from two `/proc/<pid>/stat` reads about 10 seconds apart on the same boot. Confirm `SOURCE_TYPE_HDMI1` again before C, at board uptime below 233 s. Stop the attempt if the code/device is ambiguous, the injection is late, or the source cannot be verified. The 10%-of-one-core P2 threshold and both P1 checks still apply to every boot. Preserve failed attempts separately. Use no other key, app launch/stop or source change.

## C, P2 and B

Before every memory reading the collector records uptime, runs `echo 3 > /proc/sys/vm/drop_caches && sleep 5`, and records uptime again. The second uptime is the sample clock. Store actual times and flag delays. A flagged clock remains reviewable when the actual sample is inside the required C or B uptime window and the cache wait is at least 4.95 seconds.

- C uses uptime 233, 263, 293, 323, 353, 383, 413, 443, 473, 503, 533, 563 and 593 s. The AWK `ROLLUP` in [collect.py](kit/collect.py) reads each `/proc/<pid>/comm` and `smaps_rollup` for Pss, Pss_File, Pss_Anon and Swap. At 360 s make a separate cache drop and run `vd_memps -v` and `ps -e -o pid,comm`. At 600 s also collect full `smaps` from the running processes.
- P2 takes the first `/proc/stat` line, `/proc/uptime`, `getconf CLK_TCK`, and all `/proc/<pid>/stat` records at ~540 s and 60 s later. Read `/proc/pressure/cpu` when available. The second P2, immediately before E, uses the same 60-second window. Match PID and starttime, sum utime and stime deltas, and divide by elapsed time and CLK_TCK to report percent of one core. In both windows report the top 15 and presence and CPU for netflix-app, UnifiedPlayer.dll/photo-player-type-a, bms-service and primevideo. The read-only snapshot format and CPU checks are in [fixed_state.py](kit/round/fixed_state.py). The 540 s read runs alongside the C timeline. The B600 cache drop retains its original schedule and the B600 measurement waits for the P2 receipt before running `vd_memps`. The collector records the two clocks and processes that vanished between them. Load average is unused.
- B takes five `vd_memps` samples at 600, 660, 720, 780 and 840 s. Each also reads `cat /proc/meminfo /proc/swaps`, optional `/sys/block/zram0/mm_stat` and the first lines of `/proc/vmallocinfo`. At 600 s record `lsmod`, full `/proc/vmallocinfo` and `/proc/slabinfo`. The first verbose `vd_memps -v` uses its own cache drop at 620 s or the next eligible slot. The report shows the actual time.
- Create the exclusive `mkdir -m 700 /root/lite0015` directory. For full smaps run `(for p in /proc/[0-9]*; do echo "$p"; cat "$p/smaps"; done) 2>/dev/null | gzip -1 > /root/lite0015/smaps.gz`. Pull with SDB, compare the remote SHA-256, store the full file on the workstation, then remove the temporary board file.

## D and E

D uses the same manager timestamp and per-unit property calls for all images. The exact `MANAGER` and `UNITS` commands are in [update2.py](kit/update2.py).

```sh
systemctl show -p FirmwareTimestampMonotonic,LoaderTimestampMonotonic,KernelTimestamp,InitRDTimestampMonotonic,UserspaceTimestampMonotonic,FinishTimestampMonotonic
systemctl show --all --no-pager -p Id,ActivatingEnterTimestampMonotonic,InactiveExitTimestampMonotonic,ActiveEnterTimestampMonotonic,ActiveState '*'
systemctl list-units --all --plain --no-pager --no-legend | awk '{print $1}'
```

Repeat P1 and a full 60 s P2 before E. A–E must end before uptime 45 min. A failed P1 or a non-kernel, non-collector process exceeding 10% of one core in either P2 window disqualifies the boot. Keep the diagnostics. The collector excludes kernel threads by task flags and its SDB sampler/transport by process ancestry. It records unseen deltas for processes that exited as a sampling limitation.

E pushes `coremark`, `dhry`, `whet`, and `micro` from the frozen kit only into the owned directory and verifies the SHA-256 on both sides. From `/root/lite0015`, use the fixed R2 counts confirmed by Update 8.

```sh
./coremark 0x0 0x0 0x66 56000 7 1 2000
printf '33190000\n' | ./dhry
./whet 144300
./micro
```

Three runs each for CoreMark, Dhrystone and Whetstone and five for micro, in that order. Keep at least 30 idle seconds between runs. Record board uptime at start and end. Target 12–15 s for CoreMark and 5–10 s for each of the other two. CoreMark needs at least 10 s and validated CRCs. If a signature denial, verification failure, monitor kill or other benchmark failure occurs, stop E and record it. The commands and receipt validation are in [r1e.py](kit/round/r1e.py). Report each median with the range. Correct Dhrystone’s printed 100 Hz assumption using validated AT_CLKTCK and preserve the uptime-based rate separately.

## G, rollback and F

G repeats failed units, restart counters, module list, PipelineTV/tuner status and the read-only USB/board dump listings. Save before/after inventories for `/opt/dbspace/.pkgmgr_parser.db` and `/opt/dbspace/user/5001/.pkgmgr_parser.db` via SQLite `-readonly`.

```sql
select package,package_version,package_update,installed_time from package_info order by package
```

Use `/usr/bin/rpm -qa --qf '%{NAME}|%{EPOCH}|%{VERSION}|%{RELEASE}|%{ARCH}|%{INSTALLTIME}\n'`. Record differences and preserve abnormal captures separately. Any newer install, crash, missing required sample or incompatible boot ID must be reviewed before promotion. G captures the original service state and all changes for review. It does not act on services.

On cleanup remove only the four staged benchmark binaries, `cache.test` and `smaps.gz` in the exclusively created directory, then `rmdir /root/lite0015`. Undo the temporary rules in reverse. Skip a rule the collector never inserted. Confirm OUTPUT chains match the originals.

```sh
/sbin/ip6tables -D OUTPUT -o eth0 -j DROP
/sbin/iptables -D OUTPUT ! -d 192.168.108.0/24 -o eth0 -j DROP
/sbin/iptables -D OUTPUT -o eth0 -d 192.168.107.10/32 -p tcp --sport 26101 -j ACCEPT
```

After the timed capture, tell the owner F is ready. The owner selects `LXb3EKWsInQ` in YouTube, explicitly sets 2160p, verifies Current 3840×2160 if available, closes the overlay and says “playing.” Do not launch or kill the app by command. F must start before uptime 60 min on the same boot. Use the same serial.

```sh
PYTHONPATH="$kit" python3.10 -B -u "$kit/round/collect_u7.py" \
  --serial "$serial" --playing --output-dir .r3
```

[attended-f.py](kit/round/attended-f.py) anchors at confirmation uptime. It takes cache-dropped `vd_memps` and meminfo at +60/+120/+180 s, with a separate cache drop for the first verbose sample. Use `dlogutil -d -b main -v threadtime -t 15000 '*:V'` and its system-buffer counterpart, plus filtered video input and frame dimensions from dmesg. Review recent decoder evidence at all samples and flag any memory clock slip, downshift or continuity gap. A 3840×2160 output geometry by itself cannot prove the source. If the owner is unavailable or 2160p cannot be verified, keep F pending or record it as unverified. After F reapply isolation for the package/dump comparison, then restore the original rules again.

Use [render.py](kit/render.py) for the workstation CSV export. For an incomplete or unusual capture keep the original receipts and explain missing metrics. Preserve per-boot build and boot binding, raw digests, actual clocks, operation receipts and the G findings. The full smaps archive stays on the workstation. Commit and push each completed capture from the workstation.
