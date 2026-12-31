"""Read-only v7.6 evidence and verdict inputs."""
from datetime import datetime, timezone
import json
import re
import subprocess

CATALOG='com.samsung.tv.default-actions-catalog'
MEDIA='/usr/bin/media-server'
NETFLIX='/opt/usr/apps/org.tizen.netflix-app/bin/netflix-app'
INSTALL_HISTORY='/opt/var/log/appfw/app-installers/installation-history.log'


def read(path):
    return path.read_text() if path.is_file() else ''


def export(path, data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')


def parse_history(raw, btime, epoch):
    events=[]
    for line in raw.splitlines():
        cells=line.split('|')
        if len(cells)!=6 or not re.fullmatch(r'\d{8}\.\d{6}\.\d{3,6}UTC',cells[0]):
            continue
        stamp=datetime.strptime(cells[0],'%Y%m%d.%H%M%S.%fUTC').replace(tzinfo=timezone.utc).timestamp()
        if btime<=stamp<=epoch+1:
            events.append(dict(uptime_s=round(stamp-btime,3),utc=cells[0],pid=cells[1],package=cells[2],
                               version=cells[3],op=cells[4],result=cells[5],raw=line))
    return events


def catalog_gate(events, installed):
    rows=[row for row in events if row['package']==CATALOG]
    start=[row for row in rows if row['result']=='START']
    fail=[row for row in rows if row['result']=='FAIL']
    okay=(len(start)==len(fail)==1 and len(rows)==2 and start[0]['op']==fail[0]['op']=='Update'
          and start[0]['pid']==fail[0]['pid'] and 0<=start[0]['uptime_s']<=fail[0]['uptime_s']<233
          and start[0]['version']==installed)
    return {'matched':okay,'installed_at_g':installed,'rows':rows,
            'start_s':[row['uptime_s'] for row in start],'fail_s':[row['uptime_s'] for row in fail]}


def package_data(raw):
    rows={}
    for line in raw.splitlines():
        fields=line.split('|')
        if len(fields)!=4 or fields[0] in rows:
            raise ValueError('App package receipt malformed or duplicate')
        rows[fields[0]]=fields[1:]
    return rows


def audit_catalog(run, sh):
    raw=sh("cat /proc/sys/kernel/random/boot_id /proc/uptime; date +%s; grep '^btime ' /proc/stat; "
           +f"wc -l < {INSTALL_HISTORY} && tail -n 1000 {INSTALL_HISTORY}",25)
    run.save('G-v76-installers-raw',raw)
    boot, up, epoch, btime, count, *history=raw.splitlines()
    btime,epoch=int(btime.split()[1]),int(epoch)
    if boot!=run.boot or abs(epoch-btime-float(up.split()[0]))>2:
        raise RuntimeError('v7.6 installer clock or boot identity unverified')
    cutoff=datetime.fromtimestamp(btime,timezone.utc).strftime('%Y%m%d.%H%M%S.000UTC')
    if int(count)>1000 and (not history or not re.match(r'\d{8}\.',history[0]) or history[0].split('|')[0]>=cutoff):
        raise RuntimeError('v7.6 installer tail could omit current-boot events')
    events=parse_history('\n'.join(history),btime,epoch)
    changes={}
    final_catalog=set()
    for group in ('system','user'):
        a=package_data(read(run.out/f'A-{group}.txt'))
        g=package_data(read(run.out/f'G-{group}.txt'))
        changes[group]=sorted(pkg for pkg in a.keys()|g.keys() if a.get(pkg)!=g.get(pkg))
        if CATALOG in g:
            final_catalog.add(g[CATALOG][0])
    catalog=catalog_gate(events,next(iter(final_catalog)) if len(final_catalog)==1 else None)
    allowed=[group+' changed during boot or measurement' for group in ('system','user')
             if catalog['matched'] and changes[group]==[CATALOG]]
    if read(run.out/'G-diff-rpm.txt').strip():
        changes['rpm']=['packages differ']
    iso=read(run.out/'timeline.log')
    drop=re.findall(r'(?m)^([\d.]+) /sbin/iptables -I OUTPUT 2 ',iso)
    connect=re.findall(r'(?m)^([\d.]+) reconnected at ([\d.]+) s ',iso)
    isolation=(float(drop[0])-float(connect[0][0])+float(connect[0][1])) if len(drop)==len(connect)==1 else None
    report=dict(boot_id=boot,catalog=catalog,allowed_issues=allowed,changes=changes,events=events,
                isolation_est_s=isolation)
    export(run.out/'G-v76-catalog.json',report)
    run.v76_allowed_issues=allowed


def p2_failures(path):
    stages,media={},[]
    for phase in ('B','E'):
        raw=read(path/f'{phase}-P2.txt')
        if not raw.startswith('FAIL\n'):
            continue
        bad=[]
        for match in re.finditer(r'(?m)^over 10%: (\d+) (.+?) ([\d.]+)%$',raw):
            pid,comm,pct=match.groups()
            path_t1=re.search(rf'(?m)^  {pid} t1 exe: (.+)$',raw)
            exe=path_t1[1] if path_t1 else None
            entry={'phase':phase,'pid':int(pid),'comm':comm,'exe':exe,'one_core_pct':float(pct)}
            bad.append(entry)
            if comm=='media-server' and exe==MEDIA:
                snapshots=read(path/f'{phase}-P2-t1.txt')
                stat=next((line[5:] for line in snapshots.splitlines() if line.startswith(f'STAT|{pid} ')),None)
                if stat:
                    entry['start_ticks']=int(stat.rsplit(') ',1)[1].split()[19])
                media.append(entry)
        stages[phase]={'over':bad,'timing_failure':'started outside' in raw}
    only_media=bool(media) and all(
        any(item['exe']==MEDIA for item in data['over']) and not data['timing_failure']
        and all(item['exe'] in (MEDIA,NETFLIX) for item in data['over'])
        for data in stages.values())
    return dict(failed_phases=stages,media=media,media_class_only=only_media)


THREADS = r"""
printf 'BOOT|'; cat /proc/sys/kernel/random/boot_id
printf 'UPTIME|'; cat /proc/uptime
printf 'HZ|'; getconf CLK_TCK
for pair in %s; do
  p=${pair%%:*}
  expect=${pair#*:}
  if ! IFS= read -r line < "/proc/$p/stat" 2>/dev/null; then
    printf 'UNAVAILABLE|%%s|process exited before G\n' "$p"; continue
  fi
  set -- ${line##*) }
  if test "$expect" != "${20}" || test "$(readlink "/proc/$p/exe")" != /usr/bin/media-server; then
    printf 'UNAVAILABLE|%%s|PID identity changed before G\n' "$p"; continue
  fi
  for thread in "/proc/$p/task/"[0-9]*; do
    test -d "$thread" || continue
    tid=${thread##*/}
    if IFS= read -r comm < "$thread/comm" 2>/dev/null &&
       IFS= read -r stat < "$thread/stat" 2>/dev/null; then
      printf 'T|%%s|%%s|%%s|%%s\n' "$p" "$tid" "$comm" "$stat"
    else
      printf 'UNAVAILABLE|%%s|thread %%s exited during G\n' "$p" "$tid"
    fi
  done
done
"""


def capture_media(run, sh, source_read, player_log):
    report=p2_failures(run.out)
    if report['media']:
        wanted=sorted({f"{item['pid']}:{item['start_ticks']}" for item in report['media'] if 'start_ticks' in item})
        try:
            raw=sh(THREADS % (' '.join(wanted)),20) if wanted else ''
            run.save('G-media-server-thread-raw',raw)
            if raw and f'BOOT|{run.boot}' not in raw.splitlines():
                raise ValueError('G media-server evidence changed boot')
            hz=re.search(r'(?m)^HZ\|(\d+)$',raw)
            threads=[]
            for line in raw.splitlines():
                if line.startswith('T|'):
                    _,pid,tid,comm,stat=line.split('|',4)
                    fields=stat.rsplit(') ',1)[1].split()
                    utime,stime=int(fields[11]),int(fields[12])
                    threads.append(dict(pid=int(pid),tid=int(tid),comm=comm,utime_ticks=utime,stime_ticks=stime,
                                        cpu_seconds=(utime+stime)/int(hz[1]) if hz else None))
            report.update(threads=threads,clock_hz=int(hz[1]) if hz else None,
                          unavailable=[row for row in raw.splitlines() if row.startswith('UNAVAILABLE|')])
        except (RuntimeError,OSError,ValueError,subprocess.TimeoutExpired) as exc:
            report['thread_receipt_error']=str(exc)
        endpoints={p.stem:read(p) for p in sorted(run.out.glob('*-TV-summary.txt'))
                   if p.name.startswith(('A-','B-P2','E-P2'))}
        report['sampled_TV_endpoints']=endpoints
        try:
            raw=sh("printf 'BOOT|'; cat /proc/sys/kernel/random/boot_id; printf 'UPTIME|'; cat /proc/uptime;\n"
                   +source_read+"\nps -eo pid,etimes,comm | grep -Ei 'tv.?plus|slive' || true",15)
            if f'BOOT|{run.boot}' not in raw.splitlines():
                raise ValueError('G media-server TV/source evidence changed boot')
            run.save('G-media-server-TV-source',raw)
            run.save('G-media-server-player-log',sh(player_log,15))
            report['G_source']=next((line for line in raw.splitlines() if line.startswith('CURRENT_SOURCE|')),None)
            states={line.split('=',1)[1] for data in endpoints.values() for line in data.splitlines()
                    if line.startswith('current_source=')}
            report['HDMI1_at_all_sampled_after_injection']=bool(states) and all('SOURCE_TYPE_HDMI1' in state for state in states) and 'SOURCE_TYPE_HDMI1' in (report['G_source'] or '')
            report['TV_Plus_change']='see sampled foreground and player receipts; intervals between observations unverified'
        except (RuntimeError,OSError,ValueError,subprocess.TimeoutExpired) as exc:
            report['TV_receipt_error']=str(exc)
    export(run.out/'G-v76-media.json',report)
