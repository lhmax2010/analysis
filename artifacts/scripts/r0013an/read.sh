#!/bin/bash
set -euo pipefail
pin=$1
[[ $pin =~ ^[0-9a-f]{40}$ ]]
t=/home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$t/pm0013an-read.XXXXXX")
cd "$d"
export TMPDIR=$d PYTHONDONTWRITEBYTECODE=1 LC_ALL=C
echo "WORKDIR $d"
while read -r sum src dest; do
    curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$pin/$src" -o "$dest"
    printf '%s  %s\n' "$sum" "$dest" | sha256sum -c --status
done <<'PINS'
17c8386d0be659678d8cc3a4a5c3e123caae8ed6d4dacf8e7bd08959ba26469c artifacts/scripts/r0013an/read.py read.py
0cbef21090d50711a4624d2ab9d55d8f6cff631ce7dc0dfd1f5aed5c1a04ddc3 artifacts/scripts/r0013an/rev4.py rev4.py
f31cb1762b08d8dd875b3efc59316f51cb1f88d69215dfde4291002c4a2bbe4f artifacts/scripts/r0013ak/owners.py.txt owners.py.txt
1f419accc77f0f5b6fdb7077030f8d2b51e4069ea995cc48fefd92c735043d75 artifacts/scripts/r0004/image_mode_scan.py.txt image_mode_scan.py.txt
806360db82edcf2123e37a61f01ffe5f7ee5730735c0fb72e90991a9285c2393 artifacts/scripts/r0009/perf-relocations.py.txt perf-relocations.py.txt
68ed32805384d593441c91604c7de8154462e3c2dc2253a398abceec83ab44c5 artifacts/scripts/r0013ad/tables.py.txt tables.py.txt
e8e39e36a1b988788eea690ef0eb53439649d4e6d04a96969920f45df16d9e52 artifacts/scripts/r0013ac/images-audit.py.txt images-audit.py.txt
8ec5a561d6e01c7498211f56fb57ed9668f2bf3c6aa0b621811e86966a830e1f artifacts/scripts/r0005/image-repo-lib.py.txt image-repo-lib.py.txt
aff111ff7cf98fbf1a96f04c0c075b7e75e78711d089bbf5c3bd71ca1f7c7b4a reports/weekly/2026-11-27/06_HQ_Table_GCC_Gpp_rev3.md rev3-06.md
b13fdbd3ab3be696143d2adc8b9fa1192852fe613399c6de9d7b48a1076e6dce reports/weekly/2026-11-20/06_HQ_Table_GCC_Gpp.md doc06.md
4f0a76b186e906be4042a1eb9860b33292e30eb6f75dd31ba383342f5cdcf43a artifacts/thumb-repro/a32-full-609.csv a32-full-609.csv
ec46dd6c0ec0ff589a76fbc0347d81e019069bec953a3485a979ec96865641f3 artifacts/evidence/board/g1-37564293/0012v/installed-rpms.tsv g1-roster.tsv
PINS
# Only the retained jEMVH7 reads run as abuild inside the GBS root.
rc=0
sudo -v || echo "Retained linker reads require sudo credentials; the other jobs can continue"
nice -n 19 ionice -c 3 python3 -B read.py >inspection.log 2>&1 || rc=$?
head -160 inspection.log
nice -n 19 ionice -c 3 python3 -B rev4.py >tables.log 2>&1 || rc=$?
if [[ $(wc -l <tables.log) -gt 100 ]]; then
    grep -v '^PART ' tables.log | head -35
    echo "Full tables packet: grep '^PART ' '$d/tables.log'"
else
    cat tables.log
fi
exit "$rc"
