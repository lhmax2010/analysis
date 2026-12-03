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
1cea146bd1d2665be83656a319c86ef6ed7bb4b893f72c9b806f19c587406c46 r0013at/guard-sample.py guard-sample.py
cca0984ec94829d88efed140100d03547fb9e5c4b3aba86338af3eb51b8eb09e r0013at/guard-driver.sh guard-driver.sh
d6bd46b44a6fe672a4a074aa3ceed249887c901d506eea9023822beed94c2851 r0013a/pkg.py.txt pkg.py.txt
4ada3c3a74557d697045e28f8fd0b92aaf0e4bb05eb8d4f627bf43d4bcd134f7 r0013a/tracks.py.txt tracks.py.txt
8ec5a561d6e01c7498211f56fb57ed9668f2bf3c6aa0b621811e86966a830e1f r0005/image-repo-lib.py.txt image-repo-lib.py.txt
e777db9820b3dea0fb37778ea882be545404af981278fbeaeb2dc067894d0d05 r0010/olevel.py.txt olevel.py.txt
71aa9ec6ea9388e1ff0bafdaed617ba8fde9cbd5d84e1b50412d9544c95d87e6 r0011e/matched-qb.py.txt matched-qb.py.txt
d97b445ffcaabb93e69f2b9d0c7ff84419e84d4b2ba11b7cbec4559350ef1d2c r0013z/product.py.txt product.py.txt
e3c1fe91704e218a05a76990f37d100cf29ed4c5747164730bff59485479e550 r0011/qb-retain.py.txt qb-retain.py.txt
PINS
test -t 0 || { echo GUARD_ATTENDED_TERMINAL_REQUIRED; exit 2; }
sudo -v
(while sleep 45; do sudo -n -v || exit 1; done) &
keeper=$!
trap 'kill "$keeper" 2>/dev/null || :; wait "$keeper" 2>/dev/null || :' EXIT
nice -n 19 ionice -c3 python3 -Bu guard-sample.py
