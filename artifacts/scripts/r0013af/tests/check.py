"""Run with Python 3.10; TMPDIR must point inside the project workspace."""
import base64
import contextlib
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import runpy
import shutil
import socket
import subprocess
import tempfile
from unittest.mock import patch
import zlib

TEST=Path(__file__).resolve().parent
REPO=TEST.parents[3]
LAUNCH=TEST.parent/"run.sh.txt"


def rejected(f,*args):
    try:f(*args)
    except (ValueError,OSError,KeyError):return
    raise AssertionError("accepted invalid input")


with tempfile.TemporaryDirectory() as d:
    folder=Path(d)
    for row in LAUNCH.read_text().split("done <<'PINS'\n")[1].split("\nPINS")[0].splitlines():
        digest,path=row.split()
        blob=(REPO/path).read_bytes()
        assert hashlib.sha256(blob).hexdigest()==digest
        (folder/Path(path).name).write_bytes(blob)
    api=runpy.run_path(str(folder/"offline.py.txt"))
    parse=api["vermagic"]
    assert parse("14293732, 6.12.60 SMP preempt mod_unload ARMv7")==("14293732","6.12.60")
    assert parse("14293732,6.12.60-vd SMP")==("14293732","6.12.60-vd")
    for s in ("6.12.60 SMP","14293732, SMP","14293732, 6.12.60 6.12.61"):rejected(parse,s)
    api["controls"]["self_test"]()
    upstream=zlib.decompress(base64.b64decode((TEST/"upstream-v6.12.txt").read_bytes()))
    assert hashlib.sha256(upstream).hexdigest()=="b341d5287f1abd68328ef383f45efdef2660c3216762051545b7752be0515078"
    q=api["ks"]["decode"](b"\xff"*128+upstream+b"\xff"*50)
    assert (q["symbols"],q["helpers"],q["text"])==(522,58,8192)
    rejected(api["ks"]["decode"],upstream[:-32])
    print("PASS upstream-v6.12 generator bytes; extended lengths, multiple markers, signed offsets and absent/corrupt tables")

    ko=folder/"fixture.ko"
    for count in (0,1,3):
        asm='.section .modinfo,"a"\n.asciz "vermagic=14293732, 6.12.60 SMP"\n.asciz "name=pmtest"\n.text\n.type entry,%function\nentry: bx lr\n'
        for i in range(count):
            asm+=f".type OUTLINED_FUNCTION_{i},%function\nOUTLINED_FUNCTION_{i}: nop\n"
        subprocess.run(["llvm-mc","-triple=armv7-linux-gnueabi","-filetype=obj","-o",ko],input=asm,text=True,check=True)
        assert api["module_helpers"](ko.read_bytes())==count
        assert parse(api["legacy"]["module"](ko.read_bytes())["vermagic"])==("14293732","6.12.60")
    assert api["perf_config"](b"x",b"# CONFIG_KALLSYMS is not set")[0]=="perf-devel"

    def model(role,enabled):
        return dict(url=role,build_id="abcdef"+role,release="6.12.60",cl="14293732",symvers={"table": {"module!api":1}},
                    modules={"tztv-kernel-perf!/perf/mock.ko":dict(name="mock",vermagic="same",signed=True,relocations=[2],text=100)},
                    module_helpers=12 if role=="cand" else 0,image=110 if role=="cand" else 120,
                    zimage=62 if role=="cand" else 60,kallsyms=enabled,
                    metrics=({"helpers":20324 if role=="cand" else 0,"text":8214312 if role=="cand" else 8564600} if enabled else {}),
                    symbol_status="DECODED" if enabled else "DISABLED_BY_PERF_CONFIG")
    def compare(lane,r,c,cal=True):return api["compare"](lane,r,c,cal)[2]
    for enabled in (False,True):
        r,c=model("ref",enabled),model("cand",enabled)
        for lane in ("Official","Custom"):
            assert not compare(lane,r,c)
            for values in [dict(cl="999"),dict(module_helpers=0),dict(module_helpers=None),dict(build_id=r["build_id"]),dict(image=None),dict(symvers={}),dict(modules={})]:
                assert compare(lane,r,dict(c,**values))
            assert compare(lane,dict(r,module_helpers=1),c)
        if enabled:
            assert api["k1_status"](dict(c,build_id="QB-HOST"))=="IDENTICAL"
            for n in (20304,20344):assert not compare("Official",r,dict(c,metrics=dict(c["metrics"],helpers=n)))
            for n in (20303,20345,None):assert compare("Official",r,dict(c,metrics=dict(c["metrics"],helpers=n)))
            assert compare("Custom",r,dict(c,metrics=dict(c["metrics"],text=r["metrics"]["text"])))
            assert compare("Custom",r,dict(c,metrics=dict(c["metrics"],helpers=9999)))
            assert not compare("Custom",r,dict(c,metrics=dict(c["metrics"],helpers=10000)))
            assert compare("Official",r,c,False)
        else:
            assert api["k1_status"](c)=="UNAVAILABLE"
            for x in [dict(zimage=59),dict(image=120),dict(symbol_status="unknown")]:
                assert compare("Official",r,dict(c,**x))
    print("PASS ARM module symbols; source CL; primary and fallback lane decisions; INFO-only K1 build ID")

    # Exercise the production offline metadata reader, including absent optional
    # metadata. This fixture supplies no cached RPM network implementation.
    qid="39999999"; label="TIZEN-ASAN-PUBLIC-KantSU2e-RELEASE_20261201.1"
    url="http://repos.vd.sec.samsung.net/priv/168.219.236.43:81/PRV/builds/b567/19437567/artifacts/"+label+"/"
    repo=url+"repos/product/armv7l/packages/"
    parent=folder/"workspace/qb-evidence"/(qid+"-"+label); store=parent/"s12"; store.mkdir(parents=True)
    (store/"source.json").write_text(json.dumps({"qb":qid,"product":url}))
    def retained(name,raw):
        (store/name).write_bytes(raw)
        (store/(name+".sha256")).write_text(hashlib.sha256(raw).hexdigest()+"\n")
    base=api["legacy"]["lib"]["PREFIX"]+"20261113.1"
    retained("build.xml",f"<r><id>{label}</id><base_repo>{base}</base_repo><buildconf_version>/TIZEN_KantSU2E_Clang_build.conf@14452507</buildconf_version></r>".encode())
    rows={}; owners={}; primary=[]; filelists=[]; repomd=[]
    for name in ("tztv-kernel-perf","tztv-kernel-devel"):
        data=(name+" sample").encode(); sha=hashlib.sha256(data).hexdigest()
        path=sha[:16]+"-"+name+".rpm"; (store/path).write_bytes(data)
        primary.append(f'<package><name>{name}</name><arch>armv7l</arch><checksum type="sha256">{sha}</checksum><location href="{name}.rpm"/></package>')
        rows[name]=[sha,repo+name+".rpm"]
        if name.endswith("-perf"):
            owners[sha]=["/perf/a.ko"]
            filelists.append(f'<package name="{name}" pkgid="{sha}" arch="armv7l"><file>/perf/a.ko</file></package>')
    for typ,items in (("primary",primary),("filelists",filelists)):
        raw=("<r>"+"".join(items)+"</r>").encode(); retained("packages-"+typ,raw)
        repomd.append(f'<data type="{typ}"><location href="repodata/{typ}"/><checksum type="sha256">{hashlib.sha256(raw).hexdigest()}</checksum></data>')
    retained("packages-repomd.xml",("<r>"+"".join(repomd)+"</r>").encode())
    for optional in ("debug","debuginfo"):(store/(optional+".absent")).write_text("absent")
    (store/"inputs.json").write_text(json.dumps(dict(qb=qid,product=url,rpms=rows,module_paths=owners)))
    with patch.dict(api["inputs"].__globals__,WS=folder/"workspace"),patch.object(socket,"socket",side_effect=AssertionError("network")):
        before={p:p.stat().st_mtime_ns for p in store.iterdir()}
        assert len(api["inputs"](qid,"Official")[3])==2
        assert before=={p:p.stat().st_mtime_ns for p in store.iterdir()}
        rpm=next(store.glob("*.rpm"));rpm.write_bytes(b"tampered");rejected(api["inputs"],qid,"Official")
        rpm.unlink();rejected(api["inputs"],qid,"Official")
        rejected(api["inputs"],qid,"Custom")
    print("PASS new-QB offline capture; integrity, read-only operation and missing-input failure with sockets disabled")
