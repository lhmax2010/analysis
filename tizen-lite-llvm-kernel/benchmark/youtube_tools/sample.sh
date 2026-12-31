set -eu
test "$(id -u)" = 0
echo BOOT; cat /proc/sys/kernel/random/boot_id
echo CPU_TIME; cat /proc/uptime
echo CPU; sed -n '1,5p' /proc/stat
echo LOAD; cat /proc/loadavg
echo PROCESS
cat /proc/[0-9]*/stat 2>/dev/null || :
pids=$(ps -e -o pid,comm | awk 'tolower($2) ~ /^cobalt/ {print $1}')
for pid in $pids; do
    echo "COBALT $pid"
    cat "/proc/$pid/stat" || :
    echo "THREADS $pid"
    cat /proc/"$pid"/task/*/stat 2>/dev/null || :
done
echo DROP_BEFORE_CPU; sed -n '1,5p' /proc/stat
echo DROP_START; cat /proc/uptime
echo 3 > /proc/sys/vm/drop_caches
echo DROP_END; cat /proc/uptime
echo DROP_AFTER_CPU; sed -n '1,5p' /proc/stat
echo MEMINFO; cat /proc/meminfo
echo VD_MEMPS
vd_memps | awk '/^[[:space:]]*TOTAL:/ {print; if (getline>0) print}'
for pid in $pids; do
    echo "SMAPS $pid"
    cat "/proc/$pid/smaps_rollup" || :
done
echo END; cat /proc/uptime
