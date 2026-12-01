#!/bin/bash
set -euo pipefail
t=/home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$t/pm0013ai-proof.XXXXXX")
cd "$d"
export TMPDIR="$d" PYTHONDONTWRITEBYTECODE=1 LC_ALL=C DEBUGINFOD_URLS=
echo "WORKDIR $d"
# These previously approved scripts are already retained by tLfDLX, offline.
while read -r sum name; do
    cp -- "$t/pm0013ag-s12.tLfDLX/$name" "$name"
    printf '%s  %s\n' "$sum" "$name" | sha256sum -c --status
done <<'PINS'
8ee2251a5bebf1a1e7e53be50d1136a6b455fca643bb3c666f7c3bcc950a9785 s12.py.txt
e00cd458899ac8aec648d684c1d64ca9049ffe48e9e948bd9e4f4055917e6930 metadata.py.txt
8ec5a561d6e01c7498211f56fb57ed9668f2bf3c6aa0b621811e86966a830e1f image-repo-lib.py.txt
1f419accc77f0f5b6fdb7077030f8d2b51e4069ea995cc48fefd92c735043d75 image_mode_scan.py.txt
1b0b6b883d0aa78dd2bd9698b2d6c417ee8620d3b1addcf9ef88d4b103d4a925 kernel-size.py.txt
e3c1fe91704e218a05a76990f37d100cf29ed4c5747164730bff59485479e550 qb-retain.py.txt
bef5280eec32481cd3d5b8cda34e6c64caa3f79123abc7371df8abac685df4da kallsyms.py.txt
66c0b5ad60e1690ed3533fe5a585fb46006292a12cb47edf67e923d57538e38e controls.py.txt
PINS
exec nice -n 19 ionice -c3 python3 -Bu "$1"
