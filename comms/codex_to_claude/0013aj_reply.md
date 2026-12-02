# 0013aj · KantSU2E board log

**Current visit.** Official A verified at Home on Product 20261130.2, PERF, running build ID 226428f8c699da0c5d6c31efa58c3d51a7c4849e. Post-flash boot 664d9784-7de9-42d7-b53f-1401fc5a5057 excluded from trials. Home inventory has 81 loaded modules. The loaded mt7668 driver holds cfg80211. Wi-Fi is excluded from the tests. Neither perf nor hackbench resolved on the default SDB PATH. A cold 1/5 qualified at 112.312441 s. Four failed units after systemd completion form the A reference set. A warm 1 recorded 113.970885 s, missing failed-unit set; zero qualified warm comparisons. Warm 1 idle re-audit: 0/3 qualified. Operator no-input confirmed, contemporaneous comm and application rosters missing. Official A cold 2/5 qualified, 115.156645 s; cold 1 was 112.312441 s. Four identical failed units. A cold 2 has active zstd zram0 swap while kzram.service exited 255. Earlier LLVM 37600441 also recorded this failure; GCC comparison unknown. A warm 1 excluded and queued for a fresh repeat. A cold 3/5 qualified: 112.312441, 115.156645 and 113.611591 s. Trial 3 matched all four A failed units and the active zstd zram0 profile. Warm 1 redo outstanding. Await physical cold cycle 4; keep the test stick in the same port.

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
