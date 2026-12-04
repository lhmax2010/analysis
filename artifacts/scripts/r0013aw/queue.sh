#!/usr/bin/env bash
set -euo pipefail
[[ -t 0 ]] || { echo 'PKG_STOP attended terminal required'; exit 2; }
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013aw-queue.XXXXXX")
cd "$d"
export LC_ALL=C TMPDIR=$d XDG_CACHE_HOME=$d/cache PYTHONDONTWRITEBYTECODE=1
export PRODUCT_URL='http://repos.vd.sec.samsung.net/priv/168.219.236.32:81/PRV/builds/b062/19529062/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261203.4/'
unset PM13_PHASE3_PACKAGE PM13_SSP_PACKAGE P4_UTF8_FALLBACK
trial=56a443cf24655273f3df56b660ae5579bb4404ac
index=05ddab311630facbb36c710c72cc09fbea50f8e4f35348a2b12d09b6676eba86
roster=0a0b30b0b67b5c7d5f583c6d7828e8cf8f0a2c70
get() {
    curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$trial/artifacts/scripts/$1" -o "$2"
    printf '%s  %s\n' "$3" "$2" | sha256sum -c -
}
get r0013a/run.sh.txt run.sh 5cd21856ecc762ca3837043e448dc10922480e64a09f30a7c85f5716ab3ff17f
get r0013at/summary.py summary.py bf3816867284ec58af4741188308612d467d924706e12b5db4f07ebc825dad7c
get r0013au/impact.py impact.py d60fa1ebdbfc1219c6e685752e5694121e15b1b4fb903c63f5837018442bbe86
run_job() {
    local label=$1 rc=0
    shift
    echo "START $label log=$PWD/$label.log"
    "$@" >"$label.log" || rc=$?
    awk '/^(NATIVE_RUN|PKG_STOP|PAM_CANDIDATE|PAM_SOURCE_MATCH|PHASE3_LANE|PHASE3_REVIEW|SSP_LINKED_PACKAGE|TABLES_TAR_SHA256|NEXT_PAGE|PKG_CANARY) /' "$label.log" | tail -18
    echo "JOB $label rc=$rc"
    return "$rc"
}
# The worker validates build.xml against the pinned Base and compiler configuration before staging.
run_job phase3 env PM13_PHASE3_PACKAGE=bluetooth-frwk-service bash run.sh "$trial" "$index" pkg
failed=0
for pkg in pam-modules-extra libgrpc; do
    run_job "$pkg" env PM13_SSP_PACKAGE="$pkg" bash run.sh "$trial" "$index" pkg || failed=1
done
nice -n 19 ionice -c3 python3 -Bu impact.py | tee impact.txt
[[ $failed == 0 ]] || { echo 'ROSTER queued; inspect stopped SSP job before proceeding'; exit 2; }
run_job roster bash run.sh "$roster" d0a2787b8aa78748e1cbca31446db2726bd3a5e59bf5223e8e6ee6f98d8cdac8 pkg
