"""Read versioned loader references from the exact returned DSOs. Native, offline."""
import hashlib
import json
from pathlib import Path
import re
import subprocess

TEMP = Path('/home1/chengkai/vd-tree/workspace/temp')
IMAGES = (
    ('37564293', 'pm0013ac-read.lFqRpQ', '41270b5d03d70a5eeacc220724100b5642586bced263b78625b1118763cb5bde'),
    ('37777148', 'pm0013f-review.HgSjf0', 'fbcffd027c80dc8fe54fd4e5c78c6953a27c342bbbf02fa2991aea8be96b2bb1'),
)


def inspect(file):
    version = subprocess.check_output(['readelf','-WV',file], text=True)
    dynsym = subprocess.check_output(['readelf','-W','--dyn-syms',file], text=True)
    owner, indices = None, set()
    for line in version.splitlines():
        m = re.search(r'\bFile: (\S+)',line)
        if m:
            owner = m[1]
        m = re.search(r'\bName: (\S+).*?\bVersion: (\d+)', line)
        if m and owner == 'ld-linux.so.3':
            indices.add(int(m[2]))
    hits = []
    for line in dynsym.splitlines():
        m = re.search(r'\bUND\s+(\S+)\s+\((\d+)\)\s*$',line)
        if m and int(m[2]) in indices:
            hits.append(m[1])
    return sorted(indices), sorted(set(hits))


if __name__ == '__main__':
    for qb, job, digest in IMAGES:
        part=json.loads((TEMP/job/'partitions.json').read_bytes())[qb+'/prd']
        root=Path(part['root']).resolve(strict=True)
        f=(root/'usr/lib/libir.so.1').resolve(strict=True)
        if part['fsck']!='passed' or not root.is_relative_to(TEMP/job) or not f.is_relative_to(root) or hashlib.sha256(f.read_bytes()).hexdigest()!=digest:
            raise SystemExit('PRD identity mismatch '+qb)
        indices, hits=inspect(f)
        print('LIBIR',qb,'version_needs_from_ld_linux',indices,'undefined_symbols_with_those_indices',hits)
