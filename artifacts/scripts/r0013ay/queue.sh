#!/usr/bin/env bash
set -euo pipefail
[[ -t 0 ]] || { echo 'PKG_STOP attended terminal required'; exit 2; }
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013ay-queue.XXXXXX")
cd "$d"
export LC_ALL=C TMPDIR=$d XDG_CACHE_HOME=$d/cache PYTHONDONTWRITEBYTECODE=1
export PRODUCT_URL='http://repos.vd.sec.samsung.net/priv/168.219.236.32:81/PRV/builds/b062/19529062/artifacts/TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261203.4/'
unset PM13_PHASE3_PACKAGE PM13_SSP_PACKAGE P4_UTF8_FALLBACK
trial=ff698dfba5b2cf719c5d6e96b2cd358468fc0162
index=f99c344481760fdc4727d3f90cf5a28720b55c1e88b8b25ec4bbce9be9db88be
get() {
    curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$trial/artifacts/$1" -o "$2"
    printf '%s  %s\n' "$3" "$2" | sha256sum -c -
}
get scripts/r0013a/run.sh.txt run.sh 5cd21856ecc762ca3837043e448dc10922480e64a09f30a7c85f5716ab3ff17f
get scripts/r0013at/summary.py summary.py bf3816867284ec58af4741188308612d467d924706e12b5db4f07ebc825dad7c
get scripts/r0013au/impact.py impact.py d60fa1ebdbfc1219c6e685752e5694121e15b1b4fb903c63f5837018442bbe86
get scripts/r0013ay/regression.py regression.py edec70ef655d24396a8514650f695d5bbd080c9918f35d3b4d9c6755d0a77d95
get scripts/r0013ay/return.py return.py 8d4779759b171646b666eac1ef8e0f8a7736babdb31fae3dbdaa5310ff0bbe9f
get scripts/r0012/development.py.txt development.py.txt 3775a643afda1b143c9e6758e2573e000066c609a225c7486945f3df1608c7b6
get scripts/r0013au/phase3.py.txt phase3.py.txt 69dae91110b9d1603a9afc353c59bb2b7498d5fedb89ff32a03cf478d998a214
get scripts/r0013ad/pkg-driver.sh.txt phase-driver.sh.txt 8a5c20399d25ecb198582ecd37dbb9e66f9423a7090692c0f659b48efeb64192
get scripts/r0013au/ld-stage.sh ld-stage.sh e4f3e3c0c34edf12454db9b99d4d28f62f702d3e295e78c9f2c8920cca59409e
get scripts/r0013ay/elf-scope.py.txt elf-scope.py.txt f97c378ac9717630042efc76a1a8b14720d0b867152ab0b1c47c96e01dd4a8cd
get scripts/r0013ax/spec-stage.py.txt spec-stage.py.txt 2ceed4f7cf475208b4a0cd698bb888e6cadac794b3c1a84662aeccaf75df7cc6
get evidence/0013ay/rpm.elf rpm.elf ecaae33aa4d96cb370e0fcaad3aa2eadd87ec9eb91e0686ce47ed7e691a47fd0
get evidence/0013ay/image.elf image.elf 434bf31e9cf608663a7add363387811055ed93a43b8160cff0921b1d550e4867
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
        awk '/^(PKG_SOURCE_EQUIV|PHASE3_CONTROL|PHASE3_CONTROL_FLAGS|PAM_EXACT_REGRESSION|PHASE3_INJECTION|PHASE3_COMPILES|PHASE3_LANE|PHASE3_REVIEW|PAM_PUBLISHED|PAM_CANDIDATE|PAM_SOURCE_MATCH|SSP_LINKED_PACKAGE|PKG_STOP|SRPM_PUBLISHED) /' "$native/pkg.log" | cut -c1-2200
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
rc=0
nice -n 19 ionice -c3 python3 -Bu impact.py >impact.txt 2>&1 || rc=$?
printf 'estimator\t%s\n' "$rc" >>jobs.tsv
cat impact.txt
if [[ $rc != 0 ]]; then failed=1; fi
python3 -B return.py pack
echo "QUEUE $PWD libgrpc and roster held for PM review"
exit "$failed"
