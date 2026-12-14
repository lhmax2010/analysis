#!/usr/bin/env bash
set -euo pipefail
umask 077
cd /home1/chengkai/vd-tree/workspace/temp
work=$(mktemp -d "$PWD/pm-dec12-xz-source.XXXXXX")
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
get 65f20d6f1ae8c1949372f6eecbdd4690e1ba32cf native-xz-165-source-flags.py 7086a3f46e9a30da460f20596d50d509d26c00e65b75e7a03e5460a00996ef9c
get 3b18f970c0b821fc709e0ba511a997a381dde713 native-xz-base-flags.py 92ddf67b88e7c793848c9681b22d470b41e6e10390e1ecfdd55f1a7e5028eada
exec /usr/bin/python3 -Bu "$work/native-xz-165-source-flags.py" "$work"
