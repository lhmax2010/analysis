"""Offline review of default Home focus, Tizen app rosters, and zram at PM's three deadlines."""
import argparse
import json
from pathlib import Path
import re

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('root',type=Path)
p.add_argument('qb')
p.add_argument('boot')
args=p.parse_args()
from hdmi_protocol import write_condition

folder=args.root/args.qb/args.boot
write_condition(folder)
profile=json.loads((args.root/'operator/A-zram-profile.json').read_text())
results=[]
baseline=None
for target in (360,420,480):
    files=list(folder.glob(f'memory-roster-{target}-*.log'))
    if len(files)!=1:raise SystemExit('Missing or ambiguous sample')
    lines=files[0].read_text().splitlines()
    if lines[0]!=args.boot or lines[-1]!=args.boot:raise SystemExit('Boot continuity failed')
    def block(start,end):
        return lines[lines.index(start)+1:lines.index(end)]
    comm={}
    denied=[]
    for row in block('COMM_BEGIN','COMM_END'):
        if row.startswith('UNREADABLE '):
            denied.append(row)
            continue
        path,name=row.split('\t',1)
        comm[path.split('/')[2]]=name
    apps={pid for pid,name in comm.items() if name.startswith('TA_')}
    seen_app_group=False
    for row in block('CGROUP_BEGIN','CGROUP_END'):
        if '\t' not in row:continue
        pid,props=row.split('\t',1)
        parts=props.split(':',2)
        if len(parts)!=3:continue
        _,controller,path=parts
        if controller=='name=resourced_cgroup' and (path=='/Apps' or path.startswith('/Apps/')):
            seen_app_group=True
            apps.add(pid)
        if '/lxc.payload/appzone' in path:apps.add(pid)
    roster=sorted((pid,comm.get(pid)) for pid in apps)
    if baseline is None:baseline=roster
    focus=[row.split(maxsplit=2) for row in lines if row.startswith('FOCUS ')]
    focused=(len(focus)==1 and len(focus[0])==3
             and focus[0][2]=='TA_native-home' and comm.get(focus[0][1])=='TA_native-home' and focus[0][1] in apps)
    swaprows=block('SWAPS_BEGIN','SWAPS_END')
    swap_paths=sorted(row.split()[0] for row in swaprows[1:] if row.strip())
    devices={}
    for i,line in enumerate(lines):
        if line.startswith('ZRAM '):
            _,device,size=line.split()
            algorithm=re.search(r'\[([^]]+)\]',lines[i+1])
            devices[device]=dict(disksize_bytes=int(size),algorithm=algorithm[1] if algorithm else None)
    memory_profile=(devices==profile['devices'] and swap_paths==profile['swap_paths'])
    window=all(abs(float(row.split()[0])-target)<=5 for row in (lines[1],lines[-2]))
    reasons=[]
    for good,label in [(window,'OUTSIDE_WINDOW'),(focused,'HOME_NOT_FOCUSED'),
                       (seen_app_group and not denied and all(name for _,name in roster),'APP_VISIBILITY_INCOMPLETE'),
                       (roster==baseline,'APP_ROSTER_CHANGED'),(memory_profile,'SWAP_PROFILE_DIFFERS')]:
        if not good:reasons.append(label)
    mem={line.split(':')[0]:int(line.split()[1]) for line in lines if line.startswith(('MemAvailable:','MemTotal:','Slab:'))}
    modules=block('MODULES_BEGIN','MODULES_END')
    results.append(dict(target=target,source=files[0].name,uptime=float(lines[1].split()[0]),focus=focus,
                        app_roster=roster,unreadable=denied,technical_pass=not reasons,reasons=reasons,
                        operator_confirmation='final PM cabling/no-input condition; see cabling-and-signal.json',
                        memory_kib=mem,modules_bytes=sum(int(line.split()[1]) for line in modules)))
(folder/'home-idle-gates.json').write_text(json.dumps(results,indent=2)+'\n')
for row in results:print(args.boot,row['target'],row['focus'],row['reasons'])
