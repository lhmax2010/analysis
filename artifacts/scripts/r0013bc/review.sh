#!/usr/bin/env bash
set -euo pipefail
[[ -t 0 && $# == 1 ]] || { echo 'Use an attended terminal. Choose bt-map or base-macro.'; exit 2; }
case "$1" in bt-map|base-macro) ;; *) exit 2 ;; esac
cd /home1/chengkai/vd-tree/workspace/temp
w=$(mktemp -d "$PWD/pm0013bc-$1.XXXXXX")
cd "$w"
export TMPDIR="$w" LC_ALL=C PYTHONDONTWRITEBYTECODE=1 XDG_CACHE_HOME="$w/cache"
export PRODUCT_URL=http://repos.vd.sec.samsung.net/priv/168.219.236.63:81/PRV/builds/b630/19558630/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261207.1/
pin=306e07c1b6ff9954c2fe377fb9219835d48afe23
get() {
    curl -fsSL --retry 3 --retry-all-errors --connect-timeout 12 --max-time 180 \
        "https://raw.githubusercontent.com/lhmax2010/analysis/$pin/artifacts/scripts/$1" -o "${1##*/}"
    printf '%s  %s\n' "$2" "${1##*/}" | sha256sum -c -
}
echo "WORKDIR $w"
cpu=$(python3 -Bc 'import os;print(min(os.sched_getaffinity(0)))')
low=(nice -n 19 ionice -c3 taskset -c "$cpu")
if [[ $1 == base-macro ]]; then
    get r0013bc/base-macro.py d1d129b8c8cd640e905f11edde936271fc61a38e4b0178610d5554a90d22586b
    "${low[@]}" python3 -B base-macro.py | tee receipt.txt
    exit
fi
get r0013z/product.py.txt d97b445ffcaabb93e69f2b9d0c7ff84419e84d4b2ba11b7cbec4559350ef1d2c
get r0011/qb-retain.py.txt e3c1fe91704e218a05a76990f37d100cf29ed4c5747164730bff59485479e550
curl -fsS --retry 3 --max-time 90 "${PRODUCT_URL}builddata/build.xml" -o build.xml
python3 -B - <<'PY'
import hashlib, os, runpy
from pathlib import Path
url = os.environ['PRODUCT_URL']
pub = runpy.run_path('product.py.txt')
base = runpy.run_path('qb-retain.py.txt')['BASE']+'20261113.1/'
raw = Path('build.xml').read_bytes()
pub['check_publication'](raw,url,base)
print('PRODUCT',37992109,url,base,'build_xml_sha256',hashlib.sha256(raw).hexdigest())
PY
get r0013bc/bt-map.py bb8425da69449169bfa70d93a8da85959f356ed0defa0fc1ff145a54e56bfc3d
get r0013az/bt-links.json 51fccc156a4498c18007835e38fd84e36002fbbc228809a756c5da7de09104d8
get r0009/perf-relocations.py.txt b0737ee12987ba0ab87d0629e2455757872396790e53862c16cc2bb1c1daa25f
get r0013ay/elf-scope.py.txt f97c378ac9717630042efc76a1a8b14720d0b867152ab0b1c47c96e01dd4a8cd
get r0013az/packet.py 11375cefc7f075b985f76fb06e7b2badfa27f23d688991ad25652dbc24727901
sudo -v
rc=0
"${low[@]}" python3 -B bt-map.py > map-result.txt 2>&1 || rc=$?
cut -c1-320 map-result.txt | head -55 || true
python3 -B packet.py pack map-result.txt
python3 -B packet.py page map-result.txt.zlib 1
exit "$rc"
