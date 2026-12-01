# r0013ab S12 diagnostic (read-only): why "kernel banner differs from module release" on all 4 QBs?
# Reuses the pinned 9af796c S12 code from the Lw5lFM workdir and reads ONLY the retained qb-evidence RPMs.
# It prints the actual banner strings, module releases, helpers and .text (from System.map). No RPM downloads (retained copies only), no lock, no sudo.
(
set -eu
t=/home1/chengkai/vd-tree/workspace/temp
src=$t/pm0013y-s12.Lw5lFM
for f in s12.py.txt metadata.py.txt image-repo-lib.py.txt image_mode_scan.py.txt kernel-size.py.txt qb-retain.py.txt product.py.txt capture.py.txt source.py.txt; do test -f "$src/$f"; done
d=$(mktemp -d "$t/pm0013y-s12.XXXXXX"); cp "$src"/*.py.txt "$d"/; cd "$d"
echo "DIAG_WORKDIR $d"
nice -n 19 python3 -I - <<'PY'
import runpy, re, os
from pathlib import Path
g = runpy.run_path("s12.py.txt")
G = g["read_snapshot"].__globals__
fails = []
def need(c, why):
    if not c: fails.append(why)
G["need"] = need
seen = {}
rk = G["raw_kernel"]
def raw_kernel(*a):
    p, b = rk(*a); seen["payload"] = p; return p, b
G["raw_kernel"] = raw_kernel
QB = {"37836579": ("Official","ref"), "37836693": ("Official","cand"), "37836654": ("Custom","ref"), "37836727": ("Custom","cand")}
for qb,(lane,role) in QB.items():
    fails.clear(); seen.clear()
    work = Path.cwd()/f"{lane}-{role}"; work.mkdir()
    try:
        q, url = G["operand"](qb)
    except Exception as e:
        print("DIAG", qb, "operand failed:", str(e)[:200]); continue
    try:
        inputs = G["retained_inputs"](qb, url, lane, work)
        snap = G["read_snapshot"](f"{lane}-{role}", url, lane, work, qb, inputs)
    except Exception as e:
        print("DIAG", qb, "snapshot exception:", str(e)[:200]); snap = None
    pl = seen.get("payload", b"")
    banners = sorted({m.decode("latin1") for m in re.findall(rb"Linux version [^\0\n]{0,140}", pl)})
    rel = snap["release"] if snap else None
    print(f"DIAG {qb} {lane}-{role} release={rel!r} helpers={snap and snap['helpers']} text={snap and snap['text']} build_id={snap and snap['build_id']} modules={snap and len(snap['modules'])}")
    for b in banners: print(f"  BANNER {b!r}")
    for f in fails: print(f"  NEED_FAIL {f}")
    for m in sorted(work.rglob("System.map")):
        s = {}
        for line in m.read_text(errors="replace").splitlines():
            p = line.split()
            if len(p) == 3 and p[2] in ("_stext","_etext","_text"): s[p[2]] = int(p[0],16)
        if "_stext" in s and "_etext" in s:
            print(f"  SYSMAP {m.relative_to(work)} _etext-_stext={s['_etext']-s['_stext']}")
PY
)
