# 0013aj · KantSU2E board log

**Current visit.** Official A verified at Home on Product 20261130.2, PERF, running build ID 226428f8c699da0c5d6c31efa58c3d51a7c4849e. Post-flash boot 664d9784-7de9-42d7-b53f-1401fc5a5057 excluded from trials. Home inventory has 81 loaded modules. The loaded mt7668 driver holds cfg80211. Wi-Fi is excluded from the tests. Neither perf nor hackbench resolved on the default SDB PATH. The operator identified the next boot as soft. A warm timing 1/5 is 113.970885 s. Cold timing 0/5.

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
