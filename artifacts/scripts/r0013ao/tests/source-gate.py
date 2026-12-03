"""Exercise the worker's source gate using a real local source RPM (no target build)."""
import hashlib
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import tarfile
import tempfile

root = Path(__file__).resolve().parents[2]
gate = runpy.run_path(str(root/"r0013ao/source-gate.py.txt"))
ole = runpy.run_path(str(root/"r0010/olevel.py.txt"))
stage = runpy.run_path(str(root/"r0008a/thumb-qb-sample.py.txt"))
with tempfile.TemporaryDirectory() as tmp:
    w = Path(tmp)
    p4 = w/"source"
    (p4/"packaging").mkdir(parents=True)
    po = p4/"po"
    po.mkdir()
    for n in ("ks_IN%40devanagari", "x%2A", "p%2540", "p%40", "a%23b", "u%2F"):
        (po/n).write_text(n)
    stage["normalize_bulk"](p4)
    assert {p.name for p in po.iterdir()} == {"ks_IN@devanagari", "x*", "p%40", "p@", "a#b", "u%2F"}
    (po/"also%23there").touch(); (po/"also#there").touch()
    try: stage["normalize_bulk"](p4)
    except ValueError: pass
    else: raise AssertionError("missed collision")
    (po/"also%23there").unlink()
    (p4/"alias").symlink_to("po/p%40")
    spec = p4/"packaging/check.spec"
    spec.write_text("Name: check\nVersion: 1\nRelease: 1\nSummary: fixture\nLicense: MIT\nSource0: check-1.tar.xz\n%description\nfixture\n%prep\n%setup -q\n")
    (w/"SOURCES").mkdir()
    with tarfile.open(w/"SOURCES/check-1.tar.xz","w:xz") as tar:
        tar.add(p4, "check-1")
    subprocess.run(["rpmbuild", "--define", "_topdir "+tmp, "--define", "_tmppath "+tmp,
                    "-bs", str(spec)], check=True)
    rpm, = (w/"SRPMS").glob("*.src.rpm")
    ole["native_path"].__globals__["WORKSPACE"] = w
    out=w/"official";out.mkdir()
    _, reference=ole["stage_srpm"](rpm.name,{"path":str(rpm),"sha256":hashlib.sha256(rpm.read_bytes()).hexdigest()},out)
    gate["verify"](p4,reference.parent,rpm,rpm.name,w)
    gate["verify"](None,reference.parent,rpm,rpm.name,w)
    path=po/"ks_IN@devanagari"
    original=path.read_bytes()
    for change in ("changed","missing","extra"):
        if change=="changed":path.write_text("wrong file bytes")
        elif change=="missing":path.unlink()
        else:(po/"extra").touch()
        try:gate["verify"](p4,reference.parent,rpm,rpm.name,w)
        except ValueError as exc:assert "source file/hash mismatch" in str(exc)
        else:raise AssertionError(change)
        path.write_bytes(original)
    reference.write_text("spec modified")
    try:gate["verify"](p4,reference.parent,rpm,rpm.name,w)
    except ValueError as exc:assert "header digest mismatch" in str(exc)
    else:raise AssertionError("unverified SRPM member")
print("PASS real SRPM, XZ, symlink, escape-once, collision, changed/missing/extra, modified flat payload")
