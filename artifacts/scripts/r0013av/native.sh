#!/usr/bin/env bash
set -euo pipefail
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013av-get.XXXXXX")
cd "$d"
export TMPDIR=$d XDG_CACHE_HOME=$d/cache PYTHONDONTWRITEBYTECODE=1 LC_ALL=C
export PRODUCT_URL='http://repos.vd.sec.samsung.net/priv/168.219.236.32:81/PRV/builds/b062/19529062/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261203.4/'
trial=651b1a50d234dba46b1e96bc916bb80eddd6461a
roster=0a0b30b0b67b5c7d5f583c6d7828e8cf8f0a2c70
get() {
    curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$1/artifacts/scripts/$2" -o "$3"
    printf '%s  %s\n' "$4" "$3" | sha256sum -c -
}
get "$trial" r0013z/product.py.txt product.py.txt d97b445ffcaabb93e69f2b9d0c7ff84419e84d4b2ba11b7cbec4559350ef1d2c
get "$trial" r0011/qb-retain.py.txt qb-retain.py.txt e3c1fe91704e218a05a76990f37d100cf29ed4c5747164730bff59485479e550
code=$(curl -sS --connect-timeout 15 --max-time 60 -o build.xml -w '%{http_code}' "${PRODUCT_URL}builddata/build.xml")
if [[ $code == 404 ]]; then echo 'NEED new LLVM Official QB product URL'; exit 2; fi
[[ $code == 200 ]]
python3 -B - <<'PY'
import os,runpy,hashlib
from pathlib import Path
from xml.etree import ElementTree as E
u=os.environ['PRODUCT_URL']
xml=Path('build.xml').read_bytes()
base=runpy.run_path('qb-retain.py.txt')['BASE']+'20261113.1/'
runpy.run_path('product.py.txt')['check_publication'](xml,u,base)
x=E.fromstring(xml)
print('PRODUCT_PASS','operator_QB=37936861',x.findtext('id'),x.findtext('base_repo'),x.findtext('buildconf_version'),hashlib.sha256(xml).hexdigest(),flush=True)
PY
if [[ ${1:-queue} == identity ]]; then exit 0; fi
[[ -t 0 ]]
idx=dee79eecfa5afc5a1ef271dfa799dc98a11282b229676bf4b72545e5aa5abf46
get "$trial" r0013a/run.sh.txt trial.sh 5cd21856ecc762ca3837043e448dc10922480e64a09f30a7c85f5716ab3ff17f
get "$roster" r0013a/run.sh.txt roster.sh 5cd21856ecc762ca3837043e448dc10922480e64a09f30a7c85f5716ab3ff17f
get "$trial" r0013at/summary.py summary.py bf3816867284ec58af4741188308612d467d924706e12b5db4f07ebc825dad7c
get "$trial" r0013au/impact.py impact.py 051a595bc23cba21d389c4a5e38fb4c2f5781fdbd39bcfa7de5fb1ad94c2f7cd
unset PM13_PHASE3_PACKAGE PM13_SSP_PACKAGE P4_UTF8_FALLBACK
run_job() {
    local label=$1
    shift
    local rc=0
    "$@" >"$label.log" || rc=$?
    awk '/^NATIVE_RUN |^PKG_STOP |^PRODUCT_SUBSTITUTED |^PKG_CANARY |^SSP_LINKED_PACKAGE |^PHASE3_|^TABLES_TAR_SHA256 /' "$label.log" | tail -12
    echo "JOB $label rc=$rc complete_log=$PWD/$label.log"
    return "$rc"
}
pairs() {
    local pkg
    for pkg in "$@"; do
        run_job "$pkg" env PM13_SSP_PACKAGE="$pkg" bash trial.sh "$trial" "$idx" pkg
    done
    nice -n 19 ionice -c3 python3 -Bu impact.py
}
case ${1:-queue} in
queue)
    run_job phase3 env PM13_PHASE3_PACKAGE=bluetooth-frwk-service bash trial.sh "$trial" "$idx" pkg
    pairs coreutils pam-modules-extra app-context-mgr-parser nnstreamer-misc libgrpc
    run_job roster bash roster.sh "$roster" d0a2787b8aa78748e1cbca31446db2726bd3a5e59bf5223e8e6ee6f98d8cdac8 pkg ;;
other) pairs amd-mod-watchdog e-mod-tizen-wintok-tv libncurses6 ep-event-manager-interface dali2-adaptor glibc-locale ;;
*) exit 2 ;;
esac
