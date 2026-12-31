"""Measure media-server from the existing P2 endpoint receipts."""
from fixed_state import Executables, parse_p2

MEDIA='/usr/bin/media-server'


def window(first,last):
    a,early,_,_=parse_p2(first)
    z,late,_,_=parse_p2(last)
    t0,t1=(float(row['UPTIME'].split()[0]) for row in (a,z))
    hz=int(a['HZ'])
    if a['BOOT']!=z['BOOT'] or a['HZ']!=z['HZ'] or hz<1 or t1<=t0:
        raise ValueError('P2 clocks or boot invalid')
    before,after=Executables(first),Executables(last)
    if not before.captured or not after.captured:
        raise ValueError('P2 executable observations missing')
    candidates=[]
    for rows,exe in ((early,before),(late,after)):
        candidates.append({(p.pid,p.start):p for p in rows.values() if p.comm=='media-server'
                           or exe.paths.get((p.pid,p.start))==MEDIA})
    annotated=[]
    for key in sorted(candidates[0].keys()|candidates[1].keys()):
        old,new=(rows.get(key) for rows in candidates)
        note=None
        if new is None:
            note='lost before t1'
        elif after.paths.get(key)!=MEDIA:
            note='t1 executable unverified'
        elif old is not None and before.paths.get(key)!=MEDIA:
            note='t0 executable unverified'
        elif old is None and new.start<t0*hz:
            note='t0 process sample missing'
        rate=None
        if note is None:
            delta=new.ticks-(old.ticks if old is not None else 0)
            if delta<0:
                raise ValueError('media-server CPU counters went backwards')
            rate=delta*100/(t1-t0)/hz
        annotated.append(dict(pid=key[0],start_ticks=key[1],one_core_pct=rate,note=note))
    rates=[row['one_core_pct'] for row in annotated if row['one_core_pct'] is not None]
    complete=len(rates)==len(annotated)
    return dict(boot_id=a['BOOT'],t0_s=t0,t1_s=t1,hz=hz,processes=annotated,
                one_core_pct=sum(rates) if complete else None,
                confirmed_above_10=sum(rates)>10,coverage='complete' if complete else 'partial')
