#!/usr/bin/env bash
set -euo pipefail
umask 077
cd /home1/chengkai/vd-tree/workspace/temp
work=$(mktemp -d "$PWD/pm-dec12-xz.XXXXXX")
mkdir "$work/tmp" "$work/cache"
export TMPDIR="$work/tmp" XDG_CACHE_HOME="$work/cache" LC_ALL=C
download() {
  local file=$1 digest=$2
  curl --proto '=https' -fsSL --retry 2 --connect-timeout 15 --max-time 120 \
    "https://raw.githubusercontent.com/lhmax2010/analysis/f3e315a3c5ad30893be747a87d90ce5c1f283c32/artifacts/scripts/r0013bh/$file" \
    -o "$work/$file"
  printf '%s  %s\n' "$digest" "$work/$file" | sha256sum --check
}
download native-arm-evidence.py 354fbdb9b5985289a51f55498af5ba755c88844dc03b9c69b3ad7ba3124cc86e
download native-xz-base-flags.py dc4247df9edd284bb492e956d9d16ccbd81ce91d83bdfb8f6db99ff1da1413b2
exec /usr/bin/python3 -Bu "$work/native-xz-base-flags.py" "$work"
