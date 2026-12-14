#!/usr/bin/env bash
set -euo pipefail
umask 077
cd /home1/chengkai/vd-tree/workspace/temp
work=$(mktemp -d "$PWD/pm-dec14b-u1-pairs.XXXXXX")
mkdir "$work/tmp" "$work/cache"
export TMPDIR="$work/tmp" XDG_CACHE_HOME="$work/cache" LC_ALL=C
get() {
  local revision=$1 file=$2 digest=$3
  curl --proto '=https' -fsSL --retry 2 --connect-timeout 15 --max-time 120 \
    "https://raw.githubusercontent.com/lhmax2010/analysis/$revision/artifacts/scripts/r0013bh/$file" \
    -o "$work/$file"
  printf '%s  %s\n' "$digest" "$work/$file" | sha256sum --check
}
get 3b18f970c0b821fc709e0ba511a997a381dde713 native-arm-evidence.py 7c8f4084dd3b84e5fde330a8b1fc772659437b639d33d1796b64a27b0c1f290f
get f3e315a3c5ad30893be747a87d90ce5c1f283c32 native-u1-product-census.py 56c75d47d29391bdbe24ca75f9e016076b59bc2dff9181f325a2e33a4d261c50
get 1a3113ed6a847adf3124c453497d872cd880ce21 native-u1-thumb-pairs.py d3aac6c91f68487a8b67d1f49e4d2aa8b3d9207c4ff63284e36dfcdd513d325f
exec nice -n 15 /usr/bin/python3 -Bu "$work/native-u1-thumb-pairs.py" "$work" "$@"
