"""Operator workstation marker. Invoke only at the first frame of the selected content."""
import argparse
from pathlib import Path
from collect import ID, sh
from finish import VIDEO

p = argparse.ArgumentParser()
p.add_argument('directory', type=Path)
p.add_argument('video', choices=[VIDEO])
a = p.parse_args()
boot, up = sh(ID).splitlines()[:2]
if boot != (a.directory/'A-id.txt').read_text().splitlines()[0]:
    raise ValueError('boot mismatch')
with (a.directory/'video.start').open('x') as f:
    f.write(f'{a.video} {boot} {up.split()[0]}\n')
