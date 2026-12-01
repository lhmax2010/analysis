# r0013ag read-only: which relocation types differ between MLGO-only and -moutline PERF modules?
# Extracts only *.ko from each retained tztv-kernel-perf RPM into a private temp dir, counts relocation types, removes that dir.
(
set -eu
t=/home1/chengkai/vd-tree/workspace/temp
E=/home1/chengkai/vd-tree/workspace/qb-evidence
SUP='R_ARM_NONE R_ARM_V4BX R_ARM_ABS32 R_ARM_TARGET1 R_ARM_REL32 R_ARM_PC24 R_ARM_CALL R_ARM_JUMP24 R_ARM_PREL31 R_ARM_MOVW_ABS_NC R_ARM_MOVT_ABS R_ARM_MOVW_PREL_NC R_ARM_MOVT_PREL R_ARM_THM_CALL R_ARM_THM_JUMP24 R_ARM_THM_MOVW_ABS_NC R_ARM_THM_MOVT_ABS R_ARM_THM_MOVW_PREL_NC R_ARM_THM_MOVT_PREL'
for qb in 37864535 37864724 37864601 37864774; do
  r=$(find "$E"/$qb-* -name '*tztv-kernel-perf-1*.rpm' ! -name '*devel*' ! -name '*debug*' | head -1)
  [ -n "$r" ] || { echo "RELOC $qb NO_PERF_RPM"; continue; }
  x=$(mktemp -d "$t/pm0013ag-rel.XXXXXX")
  (cd "$x" && rpm2cpio "$r" | cpio -idm --quiet '*.ko' 2>/dev/null) || true
  n=$(find "$x" -name '*.ko' -path '*/perf/*' | wc -l)
  find "$x" -name '*.ko' -path '*/perf/*' -print0 | xargs -0 readelf -rW 2>/dev/null | awk '$3 ~ /^R_ARM_/{print $3}' | sort | uniq -c | sort -k2 > "$x/types"
  echo "RELOC $qb ko=$n rpm=${r##*/}"
  while read -r c ty; do case " $SUP " in *" $ty "*) s=supported;; *) s=NOT-IN-ARM-MODULE-LOADER;; esac; printf '  %-24s %9s %s\n' "$ty" "$c" "$s"; done < "$x/types"
  rm -rf -- "$x"
done
) 2>&1
