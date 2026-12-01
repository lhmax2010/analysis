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

# Feed captured-format responses through the operational collection path.
with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
    root=Path(tmp);a.root=root;a.qb=qb;a.serial="fixture";a.run=1
    def remote(args,cmd,**kwargs):
        if cmd==kit["IDENT"]:return ident
        if cmd=="dmesg":
            return b"[    0.047076] Memory: 1279812K/1631488K available (8120K kernel code, 665K rwdata, 1636K rodata, 396K init, 4025K bss, 29664K reserved, 311296K cma-reserved, 726272K highmem)\n[  1.234] Run /init as init process\n"
        if "MODULES" in cmd:
            from re import search
            t=search(r'wait_s=\$\(\((\d+)-',cmd)[1]
            return (f"{t}.05 200.00\nMemTotal: 1000 kB\nMemAvailable: 800 kB\nSlab: 20 kB\nMODULES\nsnd 2048 0 - Live 0x0\nPM_BOARD_READ_OK\n").encode()
        if 'workload "$item"' in cmd:return b"TIME gzip 1.20 2.3\nTIME xz 2.30 3.4\nTIME file_io 3.4 4.5\nTIME sched 5.6 7.8\n"
        if "sleep 601" in cmd:return b"PLAY 100 1000 400 12\nPLAY 701 3000 800 15\n"
        raise AssertionError(cmd)
    import unittest.mock
    with patch.dict(kit["collect"].__globals__,adb=remote):
        for a.stage in ("boot","warm","bench","play"):
            a.zeros="/media/zeros16m";a.sched="perf";a.drops="/sys/fixture"
            with unittest.mock.patch("time.time",side_effect=[1000.,1601.]):kit["collect"](a)
    def result(metric):return json.loads((root/"records"/qb/metric/"1.json").read_text())["value"]
    assert result("modules_bytes")==2048 and result("play_drops")==3 and result("play_cpu_pct")==80
    assert result("reserved_kib")==29664 and result("available_480_kib")==800
print("PASS cold boot markers, timed warm snapshots, four workloads and 4K counter arithmetic (mock SDB)")
with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
    root=Path(tmp);raw=root/"ok";raw.write_text("fixture")
    for q in ids:
        a=SimpleNamespace(qb=q,serial="board",root=root)
        for metric,kind in kit["METRICS"].items():
            for n in range(1,1+kit["minimum"](q,metric,set())):
                a.run=n
                kit["save"](a,f"{q}-{kit['CLOCKS'].get(metric,'other')}-{n}",metric,
                            1. if kind=="functional" else 100.,raw,n*90000,n*90000+86400)
    summary=kit["report"](root)
    assert "MISSING" not in summary and "NOT_SCHEDULED" in summary
    assert "37864724\tsoak_ok\t1\t1\t\t\t\t\tOBSERVED_OK" in summary
    bad=root/"records"/"37864724"/"soak_ok"/"1.json"
    row=json.loads(bad.read_text());row["value"]=0;bad.write_text(json.dumps(row))
    summary=kit["report"](root)
    assert "37864535\tsoak_ok\t0\t1\t\t\t\t\tMISSING" in summary and "FAIL" in summary
print("PASS scoped sample minima, unmatched observational soak and matched-control follow-up")
