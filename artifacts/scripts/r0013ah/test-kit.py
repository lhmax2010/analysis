"""Focused fixture for the board kit. Keep TMPDIR under the project workspace."""
import contextlib
from hashlib import sha256
import io
import json
from pathlib import Path
import runpy
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

kit=runpy.run_path(str(Path(__file__).with_name("board-kit.py")))
ids=kit["IDS"]
def rejects(fn):
    try:fn()
    except (ValueError,FileExistsError):return
    raise AssertionError("invalid evidence accepted")

with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
    root=Path(tmp)
    qb=next(iter(ids));bid=ids[qb][1]; boot="12345678-1234-1234-1234-123456789abc"
    ident=f"BOOT {boot}\nNOTES 040000001400000003000000474e5500{bid}\nBuildType=perf;\n".encode()
    a=SimpleNamespace(qb=qb,serial="fixed-board",run=1,root=root,stage="id",boot=boot)
    with patch.dict(kit["identity"].__globals__,adb=lambda *args:ident):
        kit["collect"](a)
        a.qb=list(ids)[1];rejects(lambda:kit["identity"](a));a.qb=qb
    a.source=root/"raw";a.source.write_bytes(b"witness")
    a.metric="cold_home_s";a.value=12.;a.start=a.end=None
    kit["record"](a);rejects(lambda:kit["record"](a))
    assert "MISSING" in kit["report"](root)
    a.metric="warm_home_s";kit["record"](a);rejects(lambda:kit["report"](root))
    a.metric="soak_ok";a.value=1.;a.start=0;a.end=86399;rejects(lambda:kit["record"](a))

with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
    root=Path(tmp);raw=root/"sample";raw.write_bytes(b"test only")
    for q in ids:
        a=SimpleNamespace(qb=q,serial="board",root=root)
        for n in range(1,6):
            a.run=n
            for m,kind in kit["METRICS"].items():
                boot=f'{q}-{n}-{kit["CLOCKS"].get(m,"other")}'
                val=1. if kind=="functional" else 100.
                kit["save"](a,boot,m,val,raw,n*90000,n*90000+86400)
    full=kit["report"](root);assert "MISSING" not in full and "REVIEW" not in full
    path=next((root/"records"/list(ids)[1]/"gzip_s").glob("*.json"))
    for path in path.parent.glob("*.json"):
        row=json.loads(path.read_bytes());row["value"]=104.;path.write_text(json.dumps(row))
    assert "REVIEW" in kit["report"](root)
    raw.write_bytes(b"changed");rejects(lambda:kit["report"](root))
print("PASS identity, evidence integrity, distinct cold/warm trials, incomplete coverage, 24h duration, paired medians and regression")
