# Baseline configure-style link. Isolate this subshell from the package build.
(
    set -eu
    for tool in sed mkdir mv objcopy sha256sum cmp; do
        command -v "$tool" >/dev/null || { echo "PM_BUILD_MISSING_TOOL $tool"; exit 2; }
    done
    pm_cc=armv7l-tizen-linux-gnueabi-clang
    pm_wrapper="$pm_dir/$pm_cc"
    test -x "$pm_wrapper"
    # hook_source records the exact direct executable in the wrapper's second line.
    pm_direct=$(sed -n '2s/^real=//p' "$pm_wrapper")
    case "$pm_direct" in /bin/*|/usr/bin/*) ;; *) exit 2 ;; esac
    test -x "$pm_direct"
    mkdir "$pm_dir/conftest-baseline"
    cd "$pm_dir/conftest-baseline"
    echo 'int main(void) { return 0; }' > conftest.c
    for route in direct wrapper; do
        if test "$route" = direct; then cc="$pm_direct"; else cc="$pm_wrapper"; fi
        rc=0
        "$cc" ${CFLAGS:-} conftest.c ${LDFLAGS:-} -o conftest || rc=$?
        echo "PM_WRAPPER_PROBE $route link=$rc"
        test "$rc" = 0
        rc=0
        ./conftest || rc=$?
        echo "PM_WRAPPER_PROBE $route run=$rc"
        test "$rc" = 0
        objcopy -O binary -j .text conftest "conftest.$route.text"
        test -s "conftest.$route.text"
        sha256sum "conftest.$route.text"
        mv conftest "conftest.$route"
    done
    cmp conftest.direct.text conftest.wrapper.text
    echo PM_WRAPPER_TRANSPARENCY_PASS
)
pm_probe_rc=$?
test "$pm_probe_rc" = 0 || exit "$pm_probe_rc"
