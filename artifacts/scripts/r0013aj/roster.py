"""Read the retained S12 table for selection against A's normal-use /proc/modules."""
from pathlib import Path
import hashlib
import json
import sys

SOURCE = Path("/home1/chengkai/vd-tree/workspace/temp/pm0013ag-s12.tLfDLX/modules.json")
DIGEST = "fc27659244aff8ddc0e2b7f618349e468a2268d6052c31478478c5266904e54d"


def roster(raw):
    if hashlib.sha256(raw).hexdigest()!=DIGEST:
        raise ValueError("unexpected tLfDLX evidence hash")
    rows = json.loads(raw)
    ranked = {}
    for lane in ("Official","Custom"):
        items = [(r["candidate"]["helpers"], r["module"], r["candidate"]["name"])
                 for r in rows[lane] if r["module"].startswith("tztv-kernel-perf!")]
        if len(items)!=115 or len({x[1] for x in items})!=115:
            raise ValueError("incomplete PERF members "+lane)
        ranked[lane] = {path:(i,n,name) for i,(n,path,name) in
                        enumerate(sorted(items,key=lambda x:(-x[0],x[1])),1)}
    b,d=ranked["Official"],ranked["Custom"]
    if b.keys()!=d.keys():raise ValueError("paired PERF module paths differ")
    print("B_rank\tB_helpers\tD_rank\tD_helpers\tmodule_name\tRPM_member")
    for path,(br,bh,name) in b.items():
        dr,dh,dname=d[path]
        if name!=dname:raise ValueError("paired module names differ")
        print(br,bh,dr,dh,name,path,sep="\t")


if __name__=="__main__":
    try:roster(SOURCE.read_bytes())
    except (OSError, ValueError, KeyError) as exc:sys.exit(str(exc))
