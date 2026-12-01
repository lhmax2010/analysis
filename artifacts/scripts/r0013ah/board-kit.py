"""S12 board review kit. Run on the SDB workstation; write receipts there only."""
import argparse
import base64
from collections import defaultdict
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import re
import shlex
import statistics
import subprocess
import sys
import time
import zlib

IDS = {
    "37864535": ("A", "226428f8c699da0c5d6c31efa58c3d51a7c4849e"),
    "37864724": ("B", "9625082e35700f01b5415fc83d6e2204704e0648"),
    "37864601": ("C", "440d99961d61a0db6bc32dd6a7f0cabe09e78dde"),
    "37864774": ("D", "b1db341cd441a50e383c01d2ce8bcf09cf40226f"),
}
PAIRS = [("37864535","37864724"), ("37864601","37864774")]
# Each row has one statistical unit per independent repetition.
METRICS = {
    "cold_home_s":"perf", "warm_home_s":"perf", "kernel_init_s":"perf",
    "kernel_code_kib":"size", "reserved_kib":"size", "memtotal_kib":"size",
    "slab_kib":"size", "modules_bytes":"size", "available_360_kib":"memory",
    "available_420_kib":"memory", "available_480_kib":"memory",
    "gzip_s":"perf", "xz_s":"perf", "file_io_s":"perf", "sched_s":"perf",
    "app_launch_s":"perf", "resume_s":"perf", "resume_ok":"functional",
    "play_cpu_pct":"perf", "play_drops":"drops", "play_ok":"functional",
    "trace_ok":"functional", "soak_ok":"functional",
    **{f"module_{i}_ok":"functional" for i in range(1,6)},
}
CLOCKS = {"cold_home_s":"cold", "kernel_init_s":"cold", "kernel_code_kib":"cold",
          "reserved_kib":"cold", "warm_home_s":"warm", "slab_kib":"warm",
          "memtotal_kib":"warm", "modules_bytes":"warm",
          **{f"available_{s}_kib":"warm" for s in (360,420,480)}}
ZERO_SHA = "080acf35a507ac9849cfcba47dc2ad83e01b75663a516279c8b9d243b719643e"
BOOT = re.compile(r"[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}")
IDENT = """printf 'BOOT '; cat /proc/sys/kernel/random/boot_id
printf 'NOTES '; od -An -v -tx1 /sys/kernel/notes | tr -d ' \n'; echo
cat /etc/prd_info.ini
cat /proc/version"""
FOCUS = """pid=$(aul_window get_focused_pid | awk '/result:/ {print $NF}')
case "$pid" in ''|*[!0-9]*) exit 4;; esac
test "$(cat /proc/$pid/comm)" = TA_native-home"""
BENCH = """
test -f "$zeros"
test "$(wc -c < "$zeros")" -eq 16777216
hash=$(sha256sum "$zeros"); test "${hash%% *}" = ZERO_DIGEST
for t in dd taskset gzip xz; do sha256sum "$(command -v "$t")"; done
case "$scheduler" in
 perf) sha256sum "$(command -v perf)";;
 hackbench) sha256sum "$(command -v hackbench)";;
esac
workload() {
 case "$1" in
 gzip) taskset -c 0 gzip -n -6 -c "$zeros" >/dev/null;;
 xz) taskset -c 0 xz -T1 -3 -c "$zeros" >/dev/null;;
 file_io) i=0; while test "$i" -lt 16; do dd if="$zeros" of=/dev/null bs=65536 2>/dev/null || return 1; i=$((i+1)); done;;
 sched) case "$scheduler" in
 perf) perf bench sched pipe -l 100000;;
 hackbench) hackbench -g 2 -l 1000;;
 esac;;
 esac
}
for item in gzip xz file_io sched; do
 read -r begin rest < /proc/uptime
 workload "$item"
 read -r end rest < /proc/uptime
 echo "TIME $item $begin $end"
done
""".replace("ZERO_DIGEST",ZERO_SHA)


def require(condition,message):
    if not condition: raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def rank(path):
    data=path.read_bytes()
    require(sha(data)=="fc27659244aff8ddc0e2b7f618349e468a2268d6052c31478478c5266904e54d","unexpected tLfDLX modules.json")
    for lane,rows in json.loads(data).items():
        items=[(row["candidate"]["helpers"],row["module"]) for row in rows
               if row["module"].startswith("tztv-kernel-perf!")]
        require(len(items)==115,"incomplete PERF roster")
        for i,(count,member) in enumerate(sorted(items,key=lambda item:(-item[0],item[1]))[:5],1):
            print(lane,i,count,member,sep="\t")


def adb(a, command, timeout=150):
    # A trailing marker detects remote nonzero status on SDB clients returning zero.
    shell="(set -eu\n"+command+"\n) && echo PM_BOARD_READ_OK"
    p=subprocess.run(["sdb","-s",a.serial,"shell",shell],stdout=subprocess.PIPE,
                     stderr=subprocess.STDOUT,timeout=timeout)
    raw=p.stdout.replace(b"\r\n",b"\n")
    require(p.returncode==0 and raw.rstrip().endswith(b"PM_BOARD_READ_OK"),
            "SDB read failed: "+raw[-350:].decode(errors="replace"))
    return raw


def identity(a):
    raw=adb(a,IDENT)
    boot=re.search(rb"^BOOT ([-a-f0-9]+)$",raw,re.M)
    note=re.search(rb"^NOTES ([a-f0-9]+)$",raw,re.M)
    expected=bytes.fromhex("040000001400000003000000474e5500"+IDS[a.qb][1])
    require(note and bytes.fromhex(note[1].decode()).count(expected)==1,"running kernel build ID mismatch")
    require(boot and BOOT.fullmatch(boot[1].decode()),"missing boot ID")
    require(re.search(rb"^BuildType=perf;?\s*$",raw,re.M),"missing PERF Product identity")
    return boot[1].decode(),raw


def immutable(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f: f.write(data)


def evidence(a,boot,label,data):
    p=a.root/a.qb/boot/f"{label}-{time.time_ns()}.log"
    immutable(p,data)
    return p


def save(a,boot,metric,value,path,start=None,end=None):
    require(math.isfinite(value) and value>=0, "invalid numeric observation")
    if METRICS[metric]=="functional": require(value in (0,1),"use 1 for success or 0 for failure")
    if metric=="play_cpu_pct": require(value<=100,"whole-board CPU percent out of range")
    if metric=="play_drops": require(value.is_integer(),"drop delta must be an integer")
    if METRICS[metric]=="perf" and metric!="play_cpu_pct": require(value>0,"zero duration")
    if metric=="soak_ok" or metric.startswith("play_"):
        require(start is not None and end is not None and math.isfinite(start) and math.isfinite(end)
                and end>start, "UTC epoch window required")
        if value!=0 or metric!="soak_ok":
            require(end-start>=(86400 if metric=="soak_ok" else 600),"short observation window")
    row=dict(qb=a.qb,board=a.serial,boot=boot,run=a.run,metric=metric,value=value,
             source=str(path.relative_to(a.root)),sha256=sha(path.read_bytes()),start=start,end=end)
    immutable(a.root/"records"/a.qb/metric/f"{a.run}.json",json.dumps(row).encode())
    print("OBS",a.qb,a.run,metric,value,boot)


def collect(a):
    boot,raw=identity(a)
    raw+=b"\nSDB_SERIAL "+a.serial.encode()+b"\n"
    ip=a.root/a.qb/boot/"identity.log"
    if not ip.exists(): immutable(ip,raw)
    if a.stage=="id":
        print("IDENTITY",a.qb,IDS[a.qb],boot,ip);return
    if a.stage=="boot":
        raw=adb(a,"dmesg")
        p=evidence(a,boot,"dmesg",raw)
        memory=re.search(rb"^.*?Memory: [^\n]*?\((\d+)K kernel code, [^\n]*?, (\d+)K reserved,",raw,re.M)
        init=re.search(rb"\[\s*([0-9.]+)\]\s+Run /\S+ as init process",raw)
        require(identity(a)[0]==boot,"boot changed")
        if memory:
            for metric,val in zip(("kernel_code_kib","reserved_kib"),memory.groups()):
                save(a,boot,metric,float(val),p)
        if init: save(a,boot,"kernel_init_s",float(init[1]),p)
        print("BOOT_LOG",p,"memory",bool(memory),"init",bool(init));return
    if a.stage=="warm":
        for target in (360,420,480):
            cmd=f'''read -r up rest < /proc/uptime
wait_s=$(({target}-${{up%.*}}))
test "$wait_s" -le 0 || sleep "$wait_s"
{FOCUS}
cat /proc/uptime
cat /proc/meminfo
echo MODULES
cat /proc/modules'''
            raw=adb(a,cmd,timeout=target+45)
            p=evidence(a,boot,f"warm-{target}",raw)
            up=re.search(rb"^(\d+(?:\.\d+)?) [0-9.]+$",raw,re.M)
            require(up and abs(float(up[1])-target)<=5,"warm sample outside ±5 s")
            require(identity(a)[0]==boot,"boot changed")
            for field,metric in [("MemAvailable",f"available_{target}_kib"),("MemTotal","memtotal_kib"),("Slab","slab_kib")]:
                if target!=360 and field!="MemAvailable": continue
                v=re.search(rf"^{field}:\s+(\d+) kB$".encode(),raw,re.M)
                require(v,"missing "+field);save(a,boot,metric,float(v[1]),p)
            if target==360:
                lines=raw.split(b"MODULES\n")[1].split(b"PM_BOARD_READ_OK")[0].splitlines()
                require(lines and all(len(s.split())>=5 for s in lines),"incomplete /proc/modules")
                save(a,boot,"modules_bytes",float(sum(int(s.split()[1]) for s in lines)),p)
        return
    if a.stage=="play":
        require(a.drops and a.drops.startswith(("/proc/","/sys/","/run/")),
                "supply a verified numeric monotonic drop counter with --drops")
        read_counters='''read -r up rest < /proc/uptime
printf 'PLAY %s ' "$up"
awk '/^cpu / {for (i=2;i<=9;i++) total+=$i; printf "%.0f %.0f ",total,$5+$6; exit}' /proc/stat
cat "$counter"; echo'''
        cmd="counter="+shlex.quote(a.drops)+"\n"+read_counters+"\nsleep 601\n"+read_counters
        begin=time.time();raw=adb(a,cmd,timeout=650);end=time.time()
        p=evidence(a,boot,"play",cmd.encode()+b"\n"+raw)
        require(identity(a)[0]==boot,"boot changed during playback")
        samples=re.findall(rb"^PLAY ([0-9.]+) (\d+) (\d+) (\d+)\s*$",raw,re.M)
        require(len(samples)==2,"invalid playback counters")
        t,x,i,d=samples[0];u,y,j,e=samples[1]
        ticks=int(y)-int(x);idle=int(j)-int(i);drops=int(e)-int(d)
        require(600<=float(u)-float(t)<=610 and ticks>0 and 0<=idle<=ticks and drops>=0,"counter reset or short playback")
        save(a,boot,"play_cpu_pct",100*(ticks-idle)/ticks,p,begin,end)
        save(a,boot,"play_drops",float(drops),p,begin,end)
        print("PLAY_WINDOW",begin,end,"record play_ok separately against the same window")
        return
    if a.stage=="bench":
        require(a.zeros and a.zeros.startswith("/") and a.sched,"supply --zeros and --sched")
        cmd=FOCUS+'\nzeros='+shlex.quote(a.zeros)+'\nscheduler='+a.sched+'\n'+BENCH+'\n'+FOCUS
        raw=adb(a,cmd,timeout=600)
        p=evidence(a,boot,"bench-"+a.sched,cmd.encode()+b"\n"+raw)
        require(identity(a)[0]==boot,"boot changed")
        times=re.findall(rb"^TIME (\w+) ([\d.]+) ([\d.]+)$",raw,re.M)
        require(len(times)==4,"incomplete benchmark trial")
        for name,start,end in times:save(a,boot,name.decode()+"_s",float(end)-float(start),p)
        return


def record(a):
    # Manual observations may be recorded after a reboot, using its archived identity.
    require(BOOT.fullmatch(a.boot) and a.source.is_file() and a.source.stat().st_size>0,"invalid boot/evidence file")
    identity_path=a.root/a.qb/a.boot/"identity.log"
    require(identity_path.is_file() and ("SDB_SERIAL "+a.serial).encode() in identity_path.read_bytes().splitlines(),
            "capture id for this board and boot first")
    p=evidence(a,a.boot,a.metric,a.source.read_bytes())
    save(a,a.boot,a.metric,a.value,p,a.start,a.end)


def minimum(qb,metric,control_soaks):
    candidate=IDS[qb][0] in ("B","D")
    if metric=="soak_ok":
        return int(candidate or qb in control_soaks)
    if metric in ("trace_ok","resume_ok","resume_s") or metric.startswith(("module_","play_")):
        return 3 if candidate else 1
    return 5


def report(root):
    groups=defaultdict(list); boards=set(); clocks={}; boot_runs={}; seen=set()
    for p in sorted((root/"records").glob("*/*/*.json")):
        row=json.loads(p.read_bytes());q,m,n=row["qb"],row["metric"],row["run"]
        require(q in IDS and m in METRICS and type(n)==int and n>0 and (q,m,n) not in seen,"invalid/duplicate observation")
        seen.add((q,m,n));boards.add(row["board"])
        f=(root/row["source"]).resolve()
        require(f.is_relative_to(root) and sha(f.read_bytes())==row["sha256"],"evidence digest mismatch")
        if m in CLOCKS:
            key=(q,CLOCKS[m],n);boot=row["boot"]
            require(clocks.setdefault(key,boot)==boot,"same trial has multiple boot IDs")
            require(boot_runs.setdefault((q,boot),key)==key,"one boot counted for multiple trials or protocols")
        groups[q,m].append(row)
    require(len(boards)<=1,"mixed board serials")
    for q in IDS:
        playback={}
        for metric in ("play_ok","play_cpu_pct","play_drops"):
            for row in groups[q,metric]:
                window=(row["boot"],row["start"],row["end"])
                require(playback.setdefault(row["run"],window)==window,"playback trial window/boot differs")
    # A recorded candidate functional failure opens a matched-control soak for triage.
    control_soaks={a for a,b in PAIRS if any(r["value"]==0 for m,kind in METRICS.items()
                  if kind=="functional" for r in groups[b,m])}
    out=io.StringIO();tsv=csv.writer(out,delimiter="\t",lineterminator="\n")
    tsv.writerow(["qb","metric","n","required","median","min","max","IQR","status"])
    stats={}
    for q in IDS:
        for m,kind in METRICS.items():
            rows=groups[q,m];v=[r["value"] for r in rows]
            if m=="soak_ok" or m.startswith("play_"):
                windows=sorted((r["start"],r["end"]) for r in rows)
                require(all(b<=c for (_,b),(c,_) in zip(windows,windows[1:])),"overlapping repeats "+q+" "+m)
            if v:
                med=statistics.median(v)
                quart=statistics.quantiles(v,method="inclusive") if len(v)>1 else [med]*3
                stats[q,m]=(med,quart[2]-quart[0])
            target=minimum(q,m,control_soaks)
            flag="MISSING" if len(v)<target else "COMPLETE" if v else "NOT_SCHEDULED"
            values=[""]*4 if not v else [med,min(v),max(v),quart[2]-quart[0]]
            if m=="soak_ok":
                values=[""]*4
                if v:flag="OBSERVED_OK"
            if kind=="functional" and 0 in v:flag="FAIL"
            tsv.writerow([q,m,len(v),target,*values,flag])
    tsv.writerow(["ref","candidate","metric","absolute_delta","percent_delta","pair_status"])
    verdicts=[]
    for a,b in PAIRS:
        for m,kind in METRICS.items():
            ra,rb=groups[a,m],groups[b,m];delta=pct=""
            if len(ra)<minimum(a,m,control_soaks) or len(rb)<minimum(b,m,control_soaks):
                flag="MISSING"
                verdicts.append(flag)
            else:flag="OK"
            if kind=="functional" and any(r["value"]==0 for r in ra+rb):flag="FAIL"
            elif flag=="MISSING":pass
            elif m=="soak_ok":flag="OBSERVED_OK"
            else:
                ma,spread=stats[a,m];mb,_=stats[b,m];delta=mb-ma
                pct=100*delta/ma if ma else ""
                flag="OK"
                if kind=="perf" and (abs(pct)>3 if ma else mb!=0): flag="REVIEW"
                if kind=="memory" and delta < -spread:flag="REVIEW"
                if kind=="drops" and delta>0:flag="REVIEW"
            tsv.writerow([a,b,m,delta,pct,flag]);verdicts.append(flag)
    text=out.getvalue();(root/"summary.tsv").write_text(text)
    print(text,end="")
    print("COVERAGE","INCOMPLETE" if "MISSING" in verdicts else "COMPLETE","PAIR_REVIEW",
          "FAIL" if "FAIL" in verdicts else "REVIEW" if "REVIEW" in verdicts or "MISSING" in verdicts else "READY_FOR_PM")
    return text


def main():
    parser=argparse.ArgumentParser()
    sub=parser.add_subparsers(dest="action",required=True)
    sub.add_parser("rank").add_argument("path",type=Path)
    for name in ("collect","record","report","export"):
        p=sub.add_parser(name);p.add_argument("root",type=Path)
        if name in ("report","export"):continue
        p.add_argument("serial");p.add_argument("qb",choices=IDS);p.add_argument("run",type=int)
        if name=="collect":
            p.add_argument("stage",choices=("id","boot","warm","bench","play"));p.add_argument("--drops");p.add_argument("--zeros");p.add_argument("--sched",choices=("perf","hackbench"))
        else:
            p.add_argument("boot");p.add_argument("metric",choices=METRICS);p.add_argument("value",type=float)
            p.add_argument("source",type=Path);p.add_argument("--start",type=float);p.add_argument("--end",type=float)
    a=parser.parse_args()
    if a.action=="rank":rank(a.path);return
    a.root=a.root.resolve()
    if a.action in ("report","export"):
        text=report(a.root)
        if a.action=="export":
            data=text.encode();print("SUMMARY_PACKET",sha(data),base64.b64encode(zlib.compress(data,9)).decode())
        return
    require(a.run>=1 and a.serial.strip(),"invalid trial/serial")
    if a.action=="collect":collect(a)
    else:record(a)


if __name__=="__main__":
    try:main()
    except (KeyError,ValueError,OSError,subprocess.SubprocessError) as exc:
        sys.exit("BOARD_KIT_ERROR "+str(exc))
