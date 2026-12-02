#!/bin/bash
set -eu -o pipefail
pin=${1:?full commit}
[[ $pin =~ ^[a-f0-9]{40}$ ]]
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013ak-owner.XXXXXX")
cd "$d"
export TMPDIR="$PWD" PYTHONDONTWRITEBYTECODE=1
while read -r hash name; do
    curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$pin/artifacts/scripts/r0013ak/$name" -o "$name"
    printf '%s  %s\n' "$hash" "$name" | sha256sum -c --status
done <<'FILES'
f31cb1762b08d8dd875b3efc59316f51cb1f88d69215dfde4291002c4a2bbe4f owners.py.txt
bd89e693f775023c82ebf1eb143c9d5ada997c4db362350651a3241599b44c17 compare.py.txt
bf8a85296847cdd7c954e90a6c875e14b75f3099ee65e1d3f2aca06e22512028 readback.py.txt
FILES
printf 'WORKDIR %s\n' "$d"
exec nice -n 19 ionice -c3 python3 -Bu readback.py.txt
