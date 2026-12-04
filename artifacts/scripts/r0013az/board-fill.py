"""Produce a director table preview from extracted A-protocol board packets."""
import argparse
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import runpy
from statistics import median,quantiles

HERE=Path(__file__).resolve().parent
KIT=runpy.run_path(str(HERE.parent/'r0013ah/board-kit.py'))
HDMI=runpy.run_path(str(HERE.parent/'r0013aj/hdmi_protocol.py'))
APP=runpy.run_path(str(HERE.parent/'r0013an/metrics.py'))
IDS={**KIT['IDS'],'37564293':('G','137d01259d95739d5eb71e468bf289ee467a65b0')}
FAILED={'kzram.service','security-emdaemon.service','ses-usb-installer@sda1.service','vdca-update.service'}
KEYS=['cold_home_s','warm_home_s',*[f'available_{n}_kib' for n in (360,420,480)],
      'gzip_s','xz_s','file_io_s','syscall_s','pipe_s']
ROWS=['Cold boot','Warm boot','MemAvailable at 360','MemAvailable at 420','MemAvailable at 480',
      'gzip,','xz,','File I/O','One million','1-byte pipe','TV Viewer L2','TV Viewer L1','4K hardware','4K CPU']


def require(ok,message):
    if not ok:raise ValueError(message)


def qualify(folder,qb,build):
    identity=(folder/'identity.log').read_text()
    notes=re.search(r'^NOTES ([0-9a-f]+)$',identity,re.M)
    require(notes and '040000001400000003000000474e5500'+IDS[qb][1] in notes[1] and
        'BOOT '+folder.name in identity.splitlines() and 'Build='+build+';' in identity.splitlines()
        and 'BuildType=perf;' in identity.splitlines() and 'Linux version ' in identity,'identity')
    HDMI['boot_condition'](folder)
    cohorts=list(folder.glob('boot-cohort-*.json'))
    require(cohorts,'failed-unit receipt missing')
    for path in cohorts:
        r=json.loads(path.read_bytes());require(r['boot']==folder.name and r['qb']==qb and
            r['comparability']=='MATCH_A' and set(r['failed'])==FAILED and (folder/r['source']).is_file(),'failed-unit set')
    z=list(folder.glob('zram-*.json'))
    require(z and all(json.loads(p.read_bytes())['state']=='zram active' for p in z),'zram')


def measure(root,qb,key,build):
    records=root/'records'/qb/key
    values=[]; boots=[];sources=set()
    for run in range(1,6):
        r=json.loads((records/(str(run)+'.json')).read_bytes())
        require((r['qb'],r['metric'],r['run'])==(qb,key,run),'wrong record')
        folder=root/qb/r['boot'];qualify(folder,qb,build)
        src=(root/r['source']).resolve(strict=True)
        require(src.parent==folder.resolve() and src not in sources,'source identity');sources.add(src)
        raw=src.read_bytes();require(hashlib.sha256(raw).hexdigest()==r['sha256'],'raw source hash')
        words=raw.decode().splitlines()
        if key.endswith('home_s'):
            require(r['boot'] in words,'timing boot ID')
            stamp,=[l.split('=')[1] for l in words if l.startswith('FinishTimestampMonotonic=')]
            value=Decimal(stamp)/1_000_000
        elif key.startswith('available'):
            gates=json.loads((folder/'home-idle-gates.json').read_bytes())
            require([g['target'] for g in gates]==[360,420,480] and
                all(g['technical_pass'] and g['app_roster']==gates[0]['app_roster'] and
                    any(f[-1]=='TA_native-home' for f in g['focus']) for g in gates),'Home idle gates')
            g,=[g for g in gates if g['source']==src.name and g['target']==int(key.split('_')[1])]
            value=Decimal(g['memory_kib']['MemAvailable'])
        else:
            require('PM_BENCH_OK' in words,'bench incomplete')
            row,=[l.split() for l in words if l.startswith('TIME '+key[:-2]+' ')]
            value=Decimal(row[3])-Decimal(row[2])
        require(abs(value-Decimal(str(r['value'])))<Decimal('0.000001'),'measurement differs')
        values.append(value);boots.append(r['boot'])
    if key.startswith('available') or key.endswith('home_s'):require(len(set(boots))==5,'duplicate boot')
    q=quantiles(values,n=4,method='inclusive');digits=0 if key.startswith('available') else 3 if key.endswith('home_s') else 2
    return f'{median(values):,.{digits}f} ({q[2]-q[0]:,.{digits}f})'


def main():
    ap=argparse.ArgumentParser()
    for n in ('root','table','out','identities'):ap.add_argument('--'+n,type=Path,required=True)
    args=ap.parse_args(); builds=json.loads(args.identities.read_bytes())
    lines=args.table.read_text().splitlines(); issues=[]
    for qb,build in builds.items():
        require(qb in IDS and re.fullmatch(r'TIZEN-[A-Za-z0-9_.-]+',build),'archive product ID')
        col='GABCD'.index(IDS[qb][0])+2
        def put(prefix,value):
            idx,=[i for i,l in enumerate(lines) if l.startswith('| '+prefix)]
            parts=lines[idx].split('|')
            if parts[col].strip()=='—':
                parts[col]=' '+value+' '
                parts[-3]=parts[-3].rstrip()+' · '+qb+' '+prefix.strip(',')+' packet '
                parts[-2]=' Preview · evidence review required ';lines[idx]='|'.join(parts)
        for key,prefix in zip(KEYS,ROWS):
            try:put(prefix,measure(args.root,qb,key,build))
            except (OSError,KeyError,ValueError,IndexError) as e:issues.append([qb,key,str(e)])
        folder=args.root/qb
        for name,pattern in [('L2','*/0013am/app-[1-5].txt'),('L1','*/l1-launch.txt'),('play','*/an-play-home.txt')]:
            try:
                files=sorted(folder.glob(pattern));require(files,'missing')
                for p in files:qualify(p.parent.parent if name=='L2' else p.parent,qb,build)
                if name=='L2':
                    require(sorted(p.name for p in files)==[f'app-{i}.txt' for i in range(1,6)],'L2 scope')
                    vs=[APP['l2'](p)['seconds'] for p in files];q=quantiles(vs,method='inclusive')
                    put(ROWS[10],f'{median(vs):.3f} ({q[2]-q[0]:.3f})')
                elif name=='L1':
                    require(len(files)>=5 and all(APP['l1'](p.parent)['verdict'] in
                        ('EXCLUDED_EXISTING_PROCESS','EXCLUDED_PRELAUNCH') for p in files),'prelaunch differs')
                    put(ROWS[11],'N/A · platform prelaunch')
                else:
                    require(len(files)==(3 if IDS[qb][0] in 'BD' else 1),'playback coverage')
                    vals=[APP['playback'](p.parent) for p in files]
                    require(all(v['functional']=='PASS' and v['intervals']>=60 for v in vals),'playback gate')
                    put(ROWS[12],f"PASS · {median(v['elapsed_s'] for v in vals):.3f} s to EOS")
                    put(ROWS[13],f"{median(v['cpu_busy_pct'] for v in vals):.2f}%")
            except (OSError,KeyError,ValueError,IndexError) as e:issues.append([qb,name,str(e)])
    with args.out.open('x') as f:f.write('\n'.join(lines)+'\n')
    print(json.dumps(issues,ensure_ascii=False))
if __name__=='__main__':main()
