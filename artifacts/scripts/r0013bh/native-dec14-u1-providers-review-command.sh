#!/usr/bin/env bash
set -euo pipefail
umask 077
cd /home1/chengkai/vd-tree/workspace/temp
work=$(mktemp -d "$PWD/pm-dec12-u1-providers.XXXXXX")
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
get 65f20d6f1ae8c1949372f6eecbdd4690e1ba32cf native-u1-image-providers.py dec4aff9b87d9cf9a569e590f26e36f67e979b006af0bdd72f070407abfd2598
get 65f20d6f1ae8c1949372f6eecbdd4690e1ba32cf native-u1-installed-flips.py 0c9942ddaeec7d2b013cdaaf761db6051f3568b16f8dd890ab96e279089a12d2
get f3e315a3c5ad30893be747a87d90ce5c1f283c32 native-u1-product-census.py 56c75d47d29391bdbe24ca75f9e016076b59bc2dff9181f325a2e33a4d261c50
exec nice -n 19 ionice -c 3 /usr/bin/python3 -Bu "$work/native-u1-image-providers.py" "$work"
