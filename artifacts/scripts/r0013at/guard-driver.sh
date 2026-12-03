#!/bin/bash
# Bash 3.2 in the GBS guest. Only replay the package's cat.c compile.
set -e
name=${0##*/}
real=/usr/bin/$name
src= out= compile=no next=
for arg in "$@"; do
    if test "$next" = out; then out=$arg; next=; continue; fi
    case "$arg" in
        -c) compile=yes ;;
        -o) next=out ;;
        cat.c|*/cat.c) src=$arg ;;
    esac
done
if test "$compile" != yes || test -z "$src" || test -z "$out"; then exec "$real" "$@"; fi
for tool in cp rpm readelf sha256sum mkdir; do
    command -v "$tool" >/dev/null || { echo "GUARD_MISSING_TOOL $tool"; exit 2; }
done
"$real" "$@"
case "$src" in */*) ;; *) test -f ../src/cat.c || test "${PWD##*/}" = src || exit 0 ;; esac
case "$name" in clang|armv7l-tizen-linux-gnueabi-clang) ;; *) exit 0 ;; esac
d=$PM13_GUARD_DIR/sample.$$
mkdir "$d"
pwd -P >"$d/cwd"
printf '%s\0' "$real" "$@" >"$d/argv"
sha256sum "$src" >"$d/source.sha256"
rpm -q clang >"$d/compiler"
cp "$out" "$d/as-built.o"
args=()
while test "$#" -gt 0; do
    case "$1" in
        -o|-MF|-MT|-MQ) shift 2 ;;
        -MMD|-MD|-MP) shift ;;
        @*|-Wp,-M*|-save-temps*|-MJ*|-fprofile*|-gsplit-dwarf*|-serialize-diagnostics*|-Xclang)
            echo "GUARD_UNSUPPORTED_SIDE_OUTPUT $1"; exit 2 ;;
        *) args[ ${#args[@]} ]=$1; shift ;;
    esac
done
for mode in repeat strong; do
    if test "$mode" = strong; then args[ ${#args[@]} ]=-fstack-protector-strong; fi
    "$real" "${args[@]}" -o "$d/$mode.o"
    "$real" -### "${args[@]}" -o "$d/$mode.o" >"$d/$mode.driver" 2>&1
done
