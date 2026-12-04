#!/usr/bin/env bash
set -euo pipefail
[[ -t 0 ]] || { echo 'PKG_STOP attended terminal required'; exit 2; }
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013ax-queue.XXXXXX")
cd "$d"
export LC_ALL=C TMPDIR=$d XDG_CACHE_HOME=$d/cache PYTHONDONTWRITEBYTECODE=1
export PRODUCT_URL='http://repos.vd.sec.samsung.net/priv/168.219.236.32:81/PRV/builds/b062/19529062/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261203.4/'
unset PM13_PHASE3_PACKAGE PM13_SSP_PACKAGE P4_UTF8_FALLBACK
trial=c6e53f1fe1f82b4386045c89dfc272411413a2d4
index=1132685861f66010a48165a3427ce03bd15f7c30f4c49cab1b521cf1b144f7fc
get() {
    curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$trial/artifacts/scripts/$1" -o "$2"
    printf '%s  %s\n' "$3" "$2" | sha256sum -c -
}
get r0013a/run.sh.txt run.sh 5cd21856ecc762ca3837043e448dc10922480e64a09f30a7c85f5716ab3ff17f
get r0013at/summary.py summary.py bf3816867284ec58af4741188308612d467d924706e12b5db4f07ebc825dad7c
get r0013au/impact.py impact.py d60fa1ebdbfc1219c6e685752e5694121e15b1b4fb903c63f5837018442bbe86
get r0013ax/regression.py regression.py a4632397004c87a4459d656fd5a283e5dcd5d2bfb9b5653a86bf797625099669
get r0013ax/symlinks.py symlinks.py 11485df6b827e09017ecd7a789943ec6ff3de25c704bf5818309b33b25e24cd9
get r0013ax/return.py return.py f55f16a776a7a8670df3c274c6c413a230d7d00daf1faeaaca017cdfc33cef21
get r0012/development.py.txt development.py.txt e43c390a70e19ed5e0341a6935d5ea567663777e9cd19c36e4a8c8ed13a2edda
get r0013au/phase3.py.txt phase3.py.txt f666aa2d59e0cd58a8969e669eee05b60fee2f0388e29646a96e000c7df0ed1a
get r0013ad/pkg-driver.sh.txt phase-driver.sh.txt 8a5c20399d25ecb198582ecd37dbb9e66f9423a7090692c0f659b48efeb64192
get r0013au/ld-stage.sh ld-stage.sh e4f3e3c0c34edf12454db9b99d4d28f62f702d3e295e78c9f2c8920cca59409e
get r0013ax/elf-scope.py.txt elf-scope.py.txt b58ca8e3c103e02bee6c0ee7d11586e9de6cc499d0a331d0f5c1929c989c09f1
get r0013ax/spec-stage.py.txt spec-stage.py.txt 2ceed4f7cf475208b4a0cd698bb888e6cadac794b3c1a84662aeccaf75df7cc6
python3 -B regression.py > regression.log
tail -1 regression.log
printf 'job\trc\n' > jobs.tsv
failed=0
run_job() {
    local label=$1 rc=0 native
    shift
    echo "START $label log=$PWD/$label.log"
    "$@" >"$label.log" 2>&1 || rc=$?
    printf '%s\t%s\n' "$label" "$rc" >>jobs.tsv
    native=$(awk '$1=="NATIVE_RUN" {print $2;exit}' "$label.log")
    if [[ -n $native && -f $native/pkg.log ]]; then
        awk '/^(PKG_SOURCE_EQUIV|PHASE3_INJECTION|PHASE3_COMPILES|PHASE3_LANE|PHASE3_REVIEW|PAM_PUBLISHED|PAM_CANDIDATE|PAM_SOURCE_MATCH|SSP_LINKED_PACKAGE|PKG_STOP|SRPM_PUBLISHED) /' "$native/pkg.log" | cut -c1-2200
    fi
    awk '/^(NATIVE_RUN|TABLES_TAR_SHA256|NEXT_PAGE) /' "$label.log"
    if [[ $rc != 0 ]]; then
        failed=1
        if [[ -z $native || ! -s $native/pkg.log ]]; then tail -5 "$label.log" | cut -c1-350; fi
    fi
    echo "JOB $label rc=$rc"
}
run_job phase3 env PM13_PHASE3_PACKAGE=bluetooth-frwk-service bash run.sh "$trial" "$index" pkg
run_job pam-modules-extra env PM13_SSP_PACKAGE=pam-modules-extra bash run.sh "$trial" "$index" pkg
# Source-only checks run first. An unresolved grpc publication or Source0 mismatch stops before GBS.
run_job libgrpc env PM13_SSP_PACKAGE=libgrpc bash run.sh "$trial" "$index" pkg
rc=0
nice -n 19 ionice -c3 python3 -Bu impact.py >impact.txt 2>&1 || rc=$?
printf 'estimator\t%s\n' "$rc" >>jobs.tsv
cat impact.txt
if [[ $rc != 0 ]]; then failed=1; fi
nice -n 19 ionice -c3 python3 -B symlinks.py || failed=1
python3 -B return.py pack
echo "QUEUE $PWD roster held for PM review"
exit "$failed"
