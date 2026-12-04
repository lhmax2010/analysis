#!/usr/bin/env bash
set -euo pipefail
[[ -t 0 ]] || { echo 'Attended terminal required'; exit 2; }
mode=${1:?choose grpc, pilot, bt-map, image, thumb or failures}
shift
case "$mode" in grpc|pilot|bt-map|image|thumb|failures) ;; *) exit 2;; esac
pin=aa4cc04d43ae74ab25e6cd09d829f82314b09bf7
index=5e286251cafc347f47ee07a742e4d67031a843adc35882c61e55230319d4cdda
cd /home1/chengkai/vd-tree/workspace/temp
dir=$(mktemp -d "$PWD/pm0013az-$mode.XXXXXX")
cd "$dir"
export LC_ALL=C TMPDIR=$dir XDG_CACHE_HOME=$dir/cache PYTHONDONTWRITEBYTECODE=1
unset PM13_PHASE3_PACKAGE PM13_SSP_PACKAGE PM13_USERSPACE_PILOT GRPC_VERIFIED_TAG GRPC_COMMIT_ARCHIVE P4_UTF8_FALLBACK
export PRODUCT_URL='http://repos.vd.sec.samsung.net/priv/168.219.236.32:81/PRV/builds/b062/19529062/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261203.4/'
cpu=$(python3 -Bc 'import os;print(min(os.sched_getaffinity(0)))')
low=(nice -n 19 ionice -c3 taskset -c "$cpu")
download() {
    curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 480 "$1" -o "$2"
    printf '%s  %s\n' "$3" "$2" | sha256sum -c -
}
get() {
    download "https://raw.githubusercontent.com/lhmax2010/analysis/$pin/artifacts/scripts/$1" "$2" "$3"
}
get r0013az/tools.tsv tools.tsv d693c5c6eba4113c9a95d7e6fdc40a6a892fefd02529985d73adea2f79707041
get r0013az/packet.py packet.py 11375cefc7f075b985f76fb06e7b2badfa27f23d688991ad25652dbc24727901
while IFS=$'\t' read -r job path hash; do
    if [[ $job == "$mode" ]]; then get "$path" "${path##*/}" "$hash"; fi
done <tools.tsv
echo "WORKDIR $dir"
case "$mode" in
grpc|pilot)
    [[ $# == 0 ]]
    get r0013a/run.sh.txt run.sh 5cd21856ecc762ca3837043e448dc10922480e64a09f30a7c85f5716ab3ff17f
    if [[ $mode == grpc ]]; then
        export GRPC_VERIFIED_TAG=$dir/v1.68.2.tar.gz GRPC_COMMIT_ARCHIVE=$dir/tag-commit.tar.gz PM13_SSP_PACKAGE=libgrpc
        download https://codeload.github.com/grpc/grpc/tar.gz/859bc5216ba3955fb8925326bdec391fd93c8730 "$GRPC_COMMIT_ARCHIVE" 0ce0ed960bdfce4c48d688f87253f1b8f5bb69e3d3781922fd36cc58b8316090
        download https://codeload.github.com/grpc/grpc/tar.gz/refs/tags/v1.68.2 "$GRPC_VERIFIED_TAG" afbc5d78d6ba6d509cc6e264de0d49dcd7304db435cbf2d630385bacf49e066c
    else
        export PM13_USERSPACE_PILOT=four
    fi
    rc=0
    "${low[@]}" bash run.sh "$pin" "$index" pkg > worker.log 2>&1 || rc=$?
    # Send only the bounded summary and a packet export instruction.
    awk '/^(NATIVE_RUN|P4_TICKET|USERSPACE_LANE|SSP_LINKED_PACKAGE|PKG_SOURCE_EQUIV|PKG_STOP|TABLES_TAR_SHA256|NEXT_PAGE) /' worker.log | cut -c1-800 | tail -45
    native=$(awk '$1=="NATIVE_RUN"{print $2;exit}' worker.log)
    if [[ -n $native && -f $native/tables.zlib ]]; then echo "EXPORT python3 -B $native/dispatch.py.txt page 1"; fi
    if [[ $mode == grpc ]]; then "${low[@]}" python3 -B impact.py; fi
    if ((rc)); then tail -4 worker.log | cut -c1-220; fi
    exit "$rc" ;;
bt-map)
    [[ $# == 0 ]]
    sudo -v
    "${low[@]}" python3 -B bt-map.py >map-result.txt 2>&1 || { tail -12 map-result.txt | cut -c1-320; exit 2; }
    head -60 map-result.txt | cut -c1-1200
    python3 -B packet.py pack map-result.txt ;;
image|thumb|failures)
    # Read only operator-selected intranet inputs. Results go to this fresh stage.
    for arg in "$@"; do
        case "$arg" in --out|--out=*) echo 'Output is managed by launcher'; exit 2;; esac
    done
    case "$mode" in
        image) script=image-gate.py; out=output; artifact=output/gate.json ;;
        thumb) script=thumb-review.py; out=output; artifact=output/review.jsonl ;;
        failures) script=qb-errors.py; out=failures.json; artifact=failures.json ;;
    esac
    rc=0
    "${low[@]}" python3 -B "$script" "$@" --out "$out" || rc=$?
    if [[ -s $artifact ]]; then python3 -B packet.py pack "$artifact"; fi
    exit "$rc" ;;
esac
