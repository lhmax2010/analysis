#!/usr/bin/env bash
set -euo pipefail
[[ -t 0 && $# -eq 1 ]] || { echo 'Use an attended terminal with identity or logs.'; exit 2; }
case "$1" in identity|logs) ;; *) exit 2 ;; esac
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013bc-$1.XXXXXX")
cd "$d"
export LC_ALL=C TMPDIR="$d" XDG_CACHE_HOME="$d/cache" PYTHONDONTWRITEBYTECODE=1
export PRODUCT_URL=http://repos.vd.sec.samsung.net/priv/168.219.236.63:81/PRV/builds/b630/19558630/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261207.1/
echo "WORKDIR $d"
pin=25539fd2bdf11d98cb57ee2e2663d4a89bcff065
get() {
    curl -fsSL --retry 3 --connect-timeout 12 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$pin/artifacts/scripts/$1" -o "${1##*/}"
    printf '%s  %s\n' "$2" "${1##*/}" | sha256sum -c -
}
get r0004/preflight-base-qb.py.txt d42d138f170c3e5ae7784951d14719b15e1dc2df18fe075191aea7a310ae78c5
get r0011/qb-retain.py.txt e3c1fe91704e218a05a76990f37d100cf29ed4c5747164730bff59485479e550
get r0013z/product.py.txt d97b445ffcaabb93e69f2b9d0c7ff84419e84d4b2ba11b7cbec4559350ef1d2c
get r0012p/kernel-size.py.txt 1b0b6b883d0aa78dd2bd9698b2d6c417ee8620d3b1addcf9ef88d4b103d4a925
get r0013az/packet.py 11375cefc7f075b985f76fb06e7b2badfa27f23d688991ad25652dbc24727901
get r0013bc/publication-id.py 2ed57197d6340f4badc74e6070c64cb86c3fd98a077e77da067656151f668c79
get r0013bc/production-logs.py f3c2bf3776292a7e4cfbdfda0cbd09f901a71addb5a6d953f2c1ad08c30abccf
cat >operator-products.tsv <<'PRODUCTS'
qb	lane	cl	base	product_url
37992109	Official	14427407	20261113.1	http://repos.vd.sec.samsung.net/priv/168.219.236.63:81/PRV/builds/b630/19558630/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261207.1/
37992127	Custom	14427407	20261118.1	http://repos.vd.sec.samsung.net/priv/168.219.242.197:81/PRV/builds/b035/19564035/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261207.4/
37992162	Official+moutline	14507546	20261113.1	http://repos.vd.sec.samsung.net/priv/168.219.236.57:81/PRV/builds/b688/19558688/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261207.2/
37992177	Custom+moutline	14507546	20261118.1	http://repos.vd.sec.samsung.net/priv/168.219.236.43:81/PRV/builds/b710/19558710/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261207.3/
PRODUCTS
cpu=$(python3 -Bc 'import os;print(min(os.sched_getaffinity(0)))')
low=(nice -n 19 ionice -c3 taskset -c "$cpu")
if [[ $1 == identity ]]; then
    rc=0
    "${low[@]}" python3 -Bu publication-id.py > identity-return.txt 2>&1 || rc=$?
    cut -c1-1000 identity-return.txt | head -60 || true
    target=identity-return.txt
else
    "${low[@]}" python3 -Bu production-logs.py
    target=production-evidence.json
    rc=0
fi
python3 -B packet.py pack "$target"
python3 -B packet.py page "$target.zlib" 1
exit "$rc"
