# 0013aj · KantSU2E board log

**Current visit:** A, QB 37864535. Step 1 issued to the operator. Await verified flash and Home readiness. The start image, running build ID, loaded modules and trial counts will be recorded from the workstation. Collector and host parser pins verified. Initial measured trials: zero. A/B report first, then C/D, with each soak separately.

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
