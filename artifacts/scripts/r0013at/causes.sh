#!/bin/bash
set -euo pipefail
p=${1:?full script commit}; [[ $p =~ ^[0-9a-f]{40}$ ]]
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013at-stage.XXXXXX")
cd "$d"
export LC_ALL=C TMPDIR="$d" PYTHONDONTWRITEBYTECODE=1 DEBUGINFOD_URLS=
while read -r digest source dest; do
    curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$p/artifacts/scripts/$source" -o "$dest"
    printf '%s  %s\n' "$digest" "$dest" | sha256sum -c --status
done <<'PINS'
bf3816867284ec58af4741188308612d467d924706e12b5db4f07ebc825dad7c r0013at/summary.py summary.py
2f1b525d9efb8cc1d0b515a6b816e4c19cf6a81fcc1759341657e2a71bce03f0 r0013at/causes.py causes.py
41eb97d97a5be0130323e66797f37cbb8cf2ffb8f0324815fb7f23faa2b083e9 r0013as/n5.py n5.py
8ec5a561d6e01c7498211f56fb57ed9668f2bf3c6aa0b621811e86966a830e1f r0005/image-repo-lib.py.txt image-repo-lib.py.txt
1f419accc77f0f5b6fdb7077030f8d2b51e4069ea995cc48fefd92c735043d75 r0004/image_mode_scan.py.txt image_mode_scan.py.txt
PINS
exec nice -n 19 ionice -c3 python3 -Bu causes.py
