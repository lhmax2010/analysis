#!/bin/bash
set -euo pipefail
pin=$1
[[ $pin =~ ^[0-9a-f]{40}$ ]]
cd /home1/chengkai/vd-tree/workspace/temp
d=$(mktemp -d "$PWD/pm0013ao-inspect.XXXXXX")
cd "$d"
export LC_ALL=C TMPDIR="$d" PYTHONDONTWRITEBYTECODE=1
echo "NATIVE_RUN $d"
while read -r sum path name; do
    curl -fsSL --retry 4 --retry-all-errors --connect-timeout 15 --max-time 180 "https://raw.githubusercontent.com/lhmax2010/analysis/$pin/$path" -o "$name"
    printf '%s  %s\n' "$sum" "$name" | sha256sum -c --status
done <<'PINS'
f1fa72b749d3557829a4df2b47ac94b325271bde83944911d0636744a92548bb artifacts/scripts/r0013an/read.py read.py
f0a47df432fe59bfbab222b85dce428c5a1cfe31cb26842df2da973371c1ef06 artifacts/scripts/r0013ao/growth.py growth.py
06ec5317d85a46f55ae36c7b07ca2367640654972a1966a8421af9ceaccd43c5 artifacts/scripts/r0013ac/fixture.sh.txt fixture.sh.txt
806360db82edcf2123e37a61f01ffe5f7ee5730735c0fb72e90991a9285c2393 artifacts/scripts/r0009/perf-relocations.py.txt perf-relocations.py.txt
1f419accc77f0f5b6fdb7077030f8d2b51e4069ea995cc48fefd92c735043d75 artifacts/scripts/r0004/image_mode_scan.py.txt image_mode_scan.py.txt
8ec5a561d6e01c7498211f56fb57ed9668f2bf3c6aa0b621811e86966a830e1f artifacts/scripts/r0005/image-repo-lib.py.txt image-repo-lib.py.txt
0387997139562d7a1f1ee02b13e56f862d4f7f9533c6a4a7fb5b5f2392375bde artifacts/evidence/0013an-rev4/owner-evidence.tsv owner-evidence.tsv
PINS
rc=0
sudo -v || echo 'ROOT_READ_UNAVAILABLE'
nice -n 19 ionice -c3 python3 -Bu read.py >linker.txt 2>&1 || rc=2
nice -n 19 ionice -c3 python3 -Bu growth.py >growth.txt 2>&1 || rc=2
head -95 linker.txt
head -100 growth.txt
python3 -B - <<'PY'
import base64,hashlib,tarfile
from pathlib import Path
p=Path('details.tar.gz')
with tarfile.open(p,'w:gz') as tar:
    for pat in ('*.json','*.argv','*.elf.txt','linker.txt','growth.txt'):
        for member in sorted(Path('.').glob(pat)):tar.add(member,arcname=member.name)
raw=p.read_bytes()
sha=lambda b:hashlib.sha256(b).hexdigest()
print('DETAILS',sha(raw),len(raw),'parts',(len(raw)+11999)//12000)
Path('page.py').write_text("import base64,hashlib,sys\nfrom pathlib import Path\nn=int(sys.argv[1]); assert n>0\nb=Path(__file__).with_name('details.tar.gz').read_bytes()[(n-1)*12000:n*12000]; assert b\nprint('PART',n,hashlib.sha256(b).hexdigest(),base64.b64encode(b).decode())\n")
print('PAGE_COMMAND','python3 -B',Path('page.py').resolve(),'1')
PY
exit "$rc"
