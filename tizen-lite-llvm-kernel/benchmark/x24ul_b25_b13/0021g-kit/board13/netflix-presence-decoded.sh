(

printf 'BOOT|'; cat /proc/sys/kernel/random/boot_id || exit 1
printf 'UPTIME|'; cat /proc/uptime || exit 1
printf 'HZ|'; getconf CLK_TCK || exit 1
netflix_exe='/opt/usr/apps/org.tizen.netflix-app/bin/netflix-app'

scan_executables() {
    mode=$1
    for proc in /proc/[0-9]*; do
        { IFS= read -r stat < "$proc/stat"; } 2>/dev/null || continue
        set -- ${stat##*) }
        [ "$#" -ge 20 ] || continue
        [ "$1" != Z ] && [ "$(($7 & 2097152))" -eq 0 ] || continue
        pid=${proc##*/}
        start=${20}
        if ! exe=$(readlink "$proc/exe" 2>&1); then
            printf 'EXE_ERROR|%s|%s|%s\n' "$pid" "$start" "${exe:-readlink failed or process exited}"
            continue
        fi
        if ! { IFS= read -r current < "$proc/stat"; } 2>/dev/null; then
            printf 'EXE_ERROR|%s|%s|process exited while reading exe\n' "$pid" "$start"
            continue
        fi
        set -- ${current##*) }
        if [ "${20}" != "$start" ]; then
            printf 'EXE_ERROR|%s|%s|process starttime changed while reading exe\n' "$pid" "$start"
            continue
        fi
        if [ "$mode" = p2 ] || [ "$exe" = "$netflix_exe" ]; then
            printf 'EXE|%s|%s|%s\n' "$pid" "$start" "$exe"
        fi
        [ "$exe" = "$netflix_exe" ] || continue
        if [ "$mode" != p2 ]; then printf 'STAT|%s\n' "$current"; fi
        if [ "$mode" = presence ]; then continue; fi
        read -r thread_uptime rest < /proc/uptime
        printf 'NETFLIX_CLOCK|%s|%s\n' "$pid" "$thread_uptime"
        for task in "$proc"/task/[0-9]*/stat; do
            { IFS= read -r entry < "$task"; } 2>/dev/null || continue
            printf 'THREAD|%s|%s\n' "$pid" "$entry"
        done
    done
    printf 'EXE_SCAN|yes\n'
}

scan_executables presence

) 2>&1; r=$?; echo; echo STATUS=$r