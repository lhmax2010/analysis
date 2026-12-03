#!/bin/bash
set -eu -o pipefail
pin=${1:?full commit}
[[ $# == 1 && $pin =~ ^[0-9a-f]{40}$ ]]
base=/home1/chengkai/vd-tree/workspace/temp
work=$(mktemp -d "$base/pm0013ap-kernel.XXXXXX")
cd "$work"
export TMPDIR="$PWD" PYTHONDONTWRITEBYTECODE=1 LC_ALL=C DEBUGINFOD_URLS=
printf 'WORKDIR %s\n' "$work"
while read -r sum path outname; do
    file=${outname:-${path##*/}}
    curl -fsSL --retry 4 --retry-all-errors --max-time 180 --connect-timeout 15 "https://raw.githubusercontent.com/lhmax2010/analysis/$pin/$path" -o "$file"
    printf '%s  %s\n' "$sum" "$file" | sha256sum -c --status
done <<'PINS'
e0bda8cbf50dab9319a87d26b69bf73ff3d47d4b938821d461675a3ef6435bb2 artifacts/scripts/r0013as/return_state.py
8d86bff204365e875364db4aed20ab8849383dbdd9a9811768e51bb32057a6ad artifacts/scripts/r0013ar/kbuild_argv.py
3c8186cf71b1ff0e090638d29cc73be6e6851b68a8df5e4612a9576598990b20 artifacts/scripts/r0013ap/prebuild.py.txt
aee5e9e509a9af54969fb70fa915fcc6ebf5136a597e05ebbdecbcefa20c7ea3 artifacts/scripts/r0013ap/port.py.txt
200c0fd62cd213565c9fde8f26a1049a1cf4152d08746080151cb3a750cb2096 artifacts/scripts/r0013an/identity.py.txt
ec451591b50479e6092f244dfa337e8153dc2a09ad781935e6da93f6516933ad artifacts/scripts/r0013ak/callers.py.txt
8a459b568b22274da25e82417f0df203eeaf56fe34c6f9e95de7a413e4b71ed2 artifacts/scripts/r0013ae/context.py.txt
9370739f3e8636a5fdc19be514828e431fef92baad861c01318b9fd2f1eb279b artifacts/scripts/r0013ap/build.py.txt
3e57f290800c0b62a5d782bbf377f1a5fe689e960ff04abf8293a45ba9a66b13 artifacts/scripts/r0013ae/port.py.txt old-port.py.txt
a7a95d35260fd05f9faa1eceb1990f441ecf2960a3c4df8434a08d4f7fc95400 artifacts/scripts/r0013ae/static.py.txt
22d46ca18f9ea2be2a5e7723f2de1dfebf51b5a74a9e329527965abee19ff028 artifacts/scripts/r0013x/enumerate.py.txt
e00cd458899ac8aec648d684c1d64ca9049ffe48e9e948bd9e4f4055917e6930 artifacts/scripts/r0013x/metadata.py.txt
d97b445ffcaabb93e69f2b9d0c7ff84419e84d4b2ba11b7cbec4559350ef1d2c artifacts/scripts/r0013z/product.py.txt
e3c1fe91704e218a05a76990f37d100cf29ed4c5747164730bff59485479e550 artifacts/scripts/r0011/qb-retain.py.txt
8ec5a561d6e01c7498211f56fb57ed9668f2bf3c6aa0b621811e86966a830e1f artifacts/scripts/r0005/image-repo-lib.py.txt
71aa9ec6ea9388e1ff0bafdaed617ba8fde9cbd5d84e1b50412d9544c95d87e6 artifacts/scripts/r0011e/matched-qb.py.txt
1f419accc77f0f5b6fdb7077030f8d2b51e4069ea995cc48fefd92c735043d75 artifacts/scripts/r0004/image_mode_scan.py.txt
a95854047e23eb4910306bb5ec2a7987714306c7c912f392b1a362d2ba83a086 artifacts/scripts/r0012f/kernel-matrix.py.txt
d945885592c82702703a70136807894e69a1380d452c5de706d588631db4b544 artifacts/scripts/r0012e/thumb-map.py.txt
966ba4f5da0880c51e7231b8ee1fffa106d40c7ab9dacf0de977ff7f8f290644 artifacts/scripts/r0013q/effects.py.txt
PINS
exec python3 -Bu build.py.txt
