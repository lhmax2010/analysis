# Executed once from the stage setup before its PATH changes. RPM escapes % below.
for n in ld ld.bfd ld.gold ld.lld armv7l-tizen-linux-gnueabi-ld armv7l-tizen-linux-gnueabi-ld.bfd armv7l-tizen-linux-gnueabi-ld.gold armv7l-tizen-linux-gnueabi-ld.lld; do
    real_ld=$(command -v "$n") || continue
    case "$real_ld" in /*) ;; *) exit 2 ;; esac
    {
        echo '#!/bin/bash'
        printf 'real=%q\n' "$real_ld"
        echo 'strict=@STRICT@'
        cat <<'PM_DIRECT_LD'
set -eu
final=yes
for a; do
    case "$a" in -r|-i|--relocatable|--version|--help|--print-*) final=no ;; esac
done
case "$#:${1:-}" in 1:-v|1:--verbose) final=no ;; esac
if test "$final" = yes && test "$strict" = yes; then set -- "$@" -z text; fi
{ printf '%q' "$real"; printf ' %q' "$@"; printf '\n'; } >"${0%/*}/receipts/driver.ld.$$"
exec "$real" "$@"
PM_DIRECT_LD
    } > "$pm_dir/$n"
    chmod 755 "$pm_dir/$n" || exit 2
done
