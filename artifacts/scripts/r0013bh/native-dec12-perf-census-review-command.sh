#!/usr/bin/env bash
set -euo pipefail
umask 077
cd /home1/chengkai/vd-tree/workspace/temp
work=$(mktemp -d "$PWD/pm-dec12-perf-census.XXXXXX")
cd "$work"
export TMPDIR="$work" PYTHONDONTWRITEBYTECODE=1 LC_ALL=C
echo "NATIVE_WORKDIR $work"
while read -r revision expected path; do
  name=${path##*/}
  curl --proto '=https' -fsSL --retry 3 --connect-timeout 15 --max-time 120 \
    "https://raw.githubusercontent.com/lhmax2010/analysis/$revision/$path" -o "$name"
  printf '%s  %s\n' "$expected" "$name" | sha256sum --check
done <<'PINS'
563045cff6b60a04eadc622621b9033588217675 3d811558cfb292a5d746a3582907d65bafb676d4394d112b5e54fd2c40745f9c artifacts/scripts/r0013bh/native-perf-image-census.py
30eb2a3fc30450a6eb1eefe4973bc1c46182e484 d9620fad6f97d27014a2bde2f0e9c1d13500ff2239f253b69464ef2d0ac1e601 artifacts/scripts/r0013a/images.py.txt
30eb2a3fc30450a6eb1eefe4973bc1c46182e484 8ec5a561d6e01c7498211f56fb57ed9668f2bf3c6aa0b621811e86966a830e1f artifacts/scripts/r0005/image-repo-lib.py.txt
30eb2a3fc30450a6eb1eefe4973bc1c46182e484 1f419accc77f0f5b6fdb7077030f8d2b51e4069ea995cc48fefd92c735043d75 artifacts/scripts/r0004/image_mode_scan.py.txt
30eb2a3fc30450a6eb1eefe4973bc1c46182e484 f4d6fab86cd6446853337427289a3287e3bcf4628dbc62fdb1a64136f113b726 artifacts/scripts/r0012c/image-tree.py.txt
30eb2a3fc30450a6eb1eefe4973bc1c46182e484 cb67e6f58fbb7f6ed59370516fd652ae595adc9e2efb44ba72de26601ec59c42 artifacts/scripts/r0012z/verify-reader.py.txt
30eb2a3fc30450a6eb1eefe4973bc1c46182e484 625816cda8c5c78fea179d8e530dffd359f9105c4128672ffb35716d8d1914e4 artifacts/scripts/r0013f/review.py.txt
30eb2a3fc30450a6eb1eefe4973bc1c46182e484 8737d9644cc54bb633f01d1ca2eff45af283e609b82be460f53df6df55e2e3e2 artifacts/scripts/r0013f/pilot.py.txt
PINS
exec nice -n 19 ionice -c 3 /usr/bin/python3 -Bu native-perf-image-census.py
