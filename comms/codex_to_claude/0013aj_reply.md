# 0013aj · KantSU2E board log

**Current visit.** Official A 37864535, HDMI disconnected. Cold 5/5, median 113.372 s. Warm 5/5. Idle observations at 360/420/480 s: 5/5/5 of 5 each. Gzip/xz/file I/O/syscall/pipe trials: 5/5/5/5/5 of 5 each. B/C/D unmeasured. App launch preparation: Home focused (PID 468), TV Viewer resident (PID 358); normal application exit required. Board SDK uid 5001 restored.

## Wi-Fi exclusion and selection of a replacement

Keep Wi-Fi off for all four visits. Remove cfg80211 from both the lifecycle list and the S13 workload list. The returned top five leave CIFS, ext4, USB audio and usbcore. They retain their original ordinal ranks in the source ledger. A loaded module qualifies for lifecycle only where the approved normal peripheral or application action actually unloads and reloads it safely. Keep a blocked observation for any target that stays resident. Do not manipulate system drivers to increase measured coverage.

The native terminal returned only the first five helper ranks. For **PM review**, the following native read-only command exports all 115 B/D ranks from the original verified S12 JSON. The operator has no board-side command to run. It takes seconds, one CPU, no build lock or GBS, a single script download, and emits 116 lines. The board workstation will intersect the returned rows with A's normal-use module names and check holders and a feasible safe physical lifecycle. If no eligible replacement exists, scope the visit to four targets. Keep target names in the evidence so the old Wi-Fi ordinal cannot be mistaken for a tested module.

```bash
(
set -eu
t=/home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$t/pm0013aj-ranks.XXXXXX")
p=7c2223f041fe4caf645c171963329c5363577f53
curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 \
 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/r0013aj/roster.py" -o "$d/roster.py"
printf '%s  %s\n' e9d219edf89577b946be022b7157b63d5f0302d4d6515ca888c740fc8ce690b0 "$d/roster.py" | sha256sum -c -
python3 -B "$d/roster.py"
)
```

## A warm trial 1

The boot ID changed from `664d9784…` to `efab33aa…`. The operator confirmed a soft reboot. The cmdline, readable reset-reason locations and retained kernel ring supplied no independent hardware reset reason. The warm collector started at uptime 293.48 s.

A's dlog supplied no Home focus event. The systemd manager exposes the monotonic completion time directly even though journalctl found no journal. The frozen boot metric uses that timestamp divided by 1,000,000 on all four images. An absent or zero value leaves the trial unmeasured. The physical Home response can precede or follow this marker. Preserve systemd state alongside every sample.

```text
UserspaceTimestampMonotonic=4386890
FinishTimestampMonotonic=113970885
SystemState=degraded
```

The pinned collector emits memory records even when reading the focused process name fails. Keep affected memory observations outside accepted totals. A’s available-memory readings remain archived for review. The separate automatic boot-time record uses the systemd property and the verified boot ID.

## PM protocol revision and A cold 1

Compare a completed boot only when its complete failed-unit set matches the A reference. A cold trial 1 finished in 112.312441 s. At uptime 103.02 s the manager was still starting and listed three failed units. After completion it listed four. The reference comprises kzram.service, security-emdaemon.service, ses-usb-installer@sda1.service and vdca-update.service. Report any added or missing unit on B, C or D as a functional difference. A warm 1 preceded this rule. Its 113.970885 s receipt remains archived outside the comparison dataset.

The target lacks systemd-analyze. The request, failure and the available per-unit activation timestamps are archived. activation-top20.tsv orders observed InactiveExit-to-ActiveEnter intervals as a supplementary diagnostic. Cold 1's early kernel Memory and init lines had rolled out by capture.

| A warm 1 sampling point | Actual uptime (s) | MemAvailable (KiB) | Home comm | Comparable app roster | Operator no-input | Accepted |
|---|---:|---:|---|---|---|---|
| 360 | 361.09 | 1,092,536 | Unverified | Missing | Confirmed | No |
| 420 | 420.41 | 1,089,012 | Unverified | Missing | Confirmed | No |
| 480 | 480.79 | 1,094,944 | Unverified | Missing | Confirmed | No |

The supplemental samples saw focused PID 486 at each time. Reads of its comm were denied. No app process lists were captured in that warm boot at these three times. The new rule applies on every image. Save the complete readable comm roster at each warm deadline, verify TA_native-home and compare the app lists against the first sample of that same boot. Keep insufficient visibility and unconfirmed operator input outside accepted totals.

## KZRAM failure and active zram swap

A cold 2, uptime 152.61 s: systemctl reports /usr/bin/kzram.sh exited 255/EXCEPTION. The journal contains no entries. The kernel lists /dev/zram0 as its only swap, size 1,041,012 KiB, used 152,996 KiB. Sysfs reports disksize 1,066,000,384 bytes and selected algorithm zstd. mm_stat reports original data 154,116,096 bytes, compressed data 36,104,649 bytes and allocated memory 46,915,584 bytes. free agrees with /proc/swaps at capture. The service and the active swap device are tracked separately.

| Retained run | Service status | Swap evidence |
|---|---|---|
| Earlier LLVM QB 37600441, Product 20261115.1, board .26 | Failed, exit 255 | The archived script addresses /dev/kzram0 and /sys/block/kzram0. Both were absent. /dev/zram0 was active. |
| Earlier Official LLVM 37736448, O1 | Service status unverified | /dev/zram0 active with the same disk capacity. |
| Earlier Custom LLVM 37736427, C1 | Service status unverified | meminfo shows swap; backing device unverified. |
| GCC 37564293, G1 | No matching unit result in retained G1 evidence or the 20 Nov backup | GCC specificity undetermined. |
| Official LLVM 37864535, A | Failed in both timed cold boots; exit 255 confirmed in cold 2 | /dev/zram0 active with zstd in cold 2. |

No compiler-specific attribution. The non-outlined A reference already reproduces the service failure. Record activity, device, configured size and algorithm per measured warm boot; retain usage counters as measurements. Label inactive cohorts and hold memory comparisons across differing or unknown profiles until all four images are checked. Keep the same USB stick in the same port. Treat the USB explanation on the current QB as a hypothesis. The superseded A warm timing and idle samples contribute zero trials; repeat warm 1 with all gates.

## A cold trial 3

The verified boot ef963bab-afce-46b5-82d6-b912d1c2f4b1 matched the four-unit reference set. systemd completed at 113.611591 s. The captured early kernel line reports 8,363 KiB kernel code and 29,920 KiB reserved. Normalizing display color escapes on the workstation recovered the original /sbin/iniz event at 0.349262 s on trial 2 and 0.349904 s on trial 3. The archived logs and the pinned collector retain their original bytes.

## A cold boot series

Official A cold n=5; median 113.611591 s, min 112.312441 s, max 116.644112 s, IQR 1.698733 s. All five qualified against the same four failed units. Warm 1 redo has no new boot ID: the SDK user received “Need to be root.” from /usr/sbin/reboot. Requested PM review of temporary SDB root for ordinary reboot and roster reads. Board remains on A.

## 2 Dec · Earlier HDMI condition (excluded)

Official A QB 37864535 has five qualified cold timings and five qualified warm timings. All warm boots matched the four-unit reference and active zram profile. All 15 memory snapshots passed the technical gates. Warm 1–4 have an explicit operator no-input and unchanged-cabling receipt. Warm 5 lacks a separate contemporaneous operator receipt. All five bench blocks completed. The next operator action is one normal Back/Exit press for the TV Viewer cold-process precondition.

| Metric | n | Median |
|---|---:|---:|
| warm_home_s | 5 | 113.12 |
| available_360_kib | 4 | 1.09461e+06 |
| available_420_kib | 4 | 1.0887e+06 |
| available_480_kib | 4 | 1.09284e+06 |
| gzip_s | 5 | 0.42 |
| xz_s | 5 | 0.93 |
| file_io_s | 5 | 0.34 |
| syscall_s | 5 | 0.97 |
| pipe_s | 5 | 1.81 |

A1–A4 operator observation is 未观察. No historical journal was retained for those boot IDs. The archived focus/roster supplies no input or signal event. For A5 the retained vendor log returned zero entries for uptime 350–485 s. The later AVOC getter returned (524290, 0), and scenario-mgr reported current_source[0]. Neither supplies a verified input label or a signal-lock observation. Registration of a no-signal action is insufficient. Input and signal at the idle deadlines remain UNKNOWN. A5's first PNG was supplemental at 3237.71 s; its RGBA plane is entirely transparent. It cannot establish the TV video content. On subsequent boots the compositor screenshot and source read are scheduled at the 360 s sample. Idle measurements here use default TV Viewer focus.

The initial fixture was a 10 s moving testsrc2 sequence repeated 63 times with a continuous 1 kHz AAC tone. H.264 High level 5.1, 3840×2160, 30 fps, 18,900 frames, 630 s, 20 Mb/s CBR encoder target, 21.635 Mb/s measured container average. Size 1,703,737,779 B. Workstation and A /root/pm0013aj-4k.mp4 SHA-256 b705517ff33569b6282ac158d5bef78c2bfc8c98cedbd5800b3bd1645fa8acc0. /root had 2,965,408 KiB available before the push and 1.3 GiB available afterwards. Playback, hardware decoder selection and drop-counter qualification require an actual playback window. Root was disabled and UID 5001 verified. The reference module snapshot found usbcore resident with holders. No ranked-module stack was symbolized in this capture.

## 2 Dec · HDMI correction

The operator corrected the earlier fixed-cabling assumption. In the same A5 boot, at uptime 3675.23 s, focus was TA_native-home. HDMI switch logs repeatedly reported Current_Src[0x80002], JackId_Status[Disconnect]. Before the unplug report all fifteen timed memory samples had tv-viewer focus. The post-unplug snapshot alone cannot establish the default focus after reboot, the input displayed during earlier samples or which cable event caused the focus change.

The separate 0013aj-hdmi-out dataset starts with an automatic A warm qualification. Keep HDMI disconnected and USB, antenna and Wi-Fi constant for all four images. Repeat warm timing, idle memory and benches under that condition. A cold 5/5 retains its PM acceptance under the original setup. All five original cold dmesg records show eSrc = 0x80002, 5v(1) and then clock(1). Acquire five cold timings under the disconnected setup for the A–D comparison. Image identity, kernel sizes and asset digests carry forward. Hold TV Viewer cold launch until its process is confirmed absent and a physical launch can be timed under the approved protocol.

The four-thread fixture initially verified after transfer but failed independent regeneration. Fixed the encoder to one thread with fixed CPU options. Two independent full encodes now match SHA-256 51622e2a8c8189aae93f995d8baf5e061cad1b86b9252e68b51f21c71237fcf3, 1,661,473,914 bytes, 21.098 Mb/s including audio. This file is the single A–D input. Store the large local asset in .work-tmp/0013aj/clip-final; manifests and recipe are in the repository. TV verification is recorded in final-clip-verified.log. Hardware decoding requires a player log during actual playback.

First HDMI-disconnected A warm boot completed in 115.670038 s (n=1). All three samples focused TA_native-home, PID 467, with the same app roster and active zram. MemAvailable at 360/420/480 s was 1109848/1100056/1105060 KiB. The 361.71 s screenshot shows Smart Hub Home and No Signal; the Home service logged SOURCE_STATE_NO_SIGNAL. Hold these memory samples pending PM selection of the four-image Home protocol. The SDK account was restored to UID 5001.

## Final A–D comparison protocol

Final A–D baseline: HDMI disconnected, antenna unchanged, same USB port, no remote input during boot/idle, spontaneous TA_native-home and Home NO_SIGNAL. A warm 1/5 accepted at 115.670038 s; MemAvailable at 360, 420 and 480 s: 1,109,848 / 1,100,056 / 1,105,060 KiB. A cold 0/5 pending the first operator power cycle. B/C/D unmeasured. Original HDMI-connected cold 5/5 (median 113.61 s), previous TV Viewer warm and benchmark evidence are excluded from the baseline.

The reporting entry point verifies the final PM protocol, HDMI driver and same-boot Home signal evidence. Memory receipts must trace to the accepted Home-focused sample. The positive fixture is A warm 1. The earlier cohort failed the final-protocol check as expected. TV Viewer cold-process launch remains a separate timed workload on the same cabling.

### A reference service failure · cold trial 4 attempt 1

On A cold trial 4 attempt 1, systemd reported five failed units. The additional unit smart-deadlock.service ran smart-deadlock-mgr.sh --init and exited 1. The kernel logged a successful smart_deadlock module initcall and /proc/modules listed it Live. The unit journal had no entries establishing why the script returned 1. The original clock, failed-unit set, module logs and screenshot are retained under boot c04d053c-75c4-44b0-bc15-1ee25bdb97ce. The three early kernel receipts for this attempt are retained under that boot's excluded-receipts directory.

### HDMI-out board progress

Official A 37864535, HDMI disconnected. Cold 5/5, median 113.372 s. Warm 5/5. Idle observations at 360/420/480 s: 5/5/5 of 5 each. Gzip/xz/file I/O/syscall/pipe trials: 5/5/5/5/5 of 5 each. B/C/D unmeasured. App launch preparation: Home focused (PID 468), TV Viewer resident (PID 358); normal application exit required. Board SDK uid 5001 restored.
