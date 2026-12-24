
"""An attended F capture, after the operator confirms the two current streams."""
from argparse import Namespace
from pathlib import Path
import difflib
import sys
from collect import sh
import collect as c
from r1 import Run, signed_boot, DUMPS, SAFE_USB, PIPELINE, FAILED, RESTART

PLAYER=r"""
for buf in main system; do
    printf '\n--- dlog %s ---\n' "$buf"
    dlogutil -d -b "$buf" -v threadtime -t 15000 '*:V' 2>/dev/null |
    grep -Ei '3840.{0,24}2160|2160.{0,24}3840|(player|vdec|videodec|decoder|cobalt|gstreamer|gst-).*(resolution|video.?size|width|height|playing|playback|buffer)' |
    grep -Eiv 'sdbd|https?://|token|cookie|authorization|account|secure_log' | cut -c1-350 | tail -110
done
printf '\n--- kernel decoder ---\n'
dmesg | grep -Ei '(decoder|vdec|v4l2|video).*(3840|2160|resolution)' |
grep -Eiv 'https?://|token|cookie|authorization|account|secure_log' | cut -c1-350 | tail -55
true"""
APP="ps -e -o pid,comm | grep -Ei 'cobalt|youtube' || true"
target,build,boot,source,previous=sys.argv[1:]
prev=Path(previous)
c.SERIAL=target if ':' in target else '192.168.108.'+target+':26101'
board=c.SERIAL.split(':')[0].rsplit('.', 1)[1]
c.SDB=['sdb','-s',c.SERIAL]
b=Run(Namespace(board=board,build=build,out=source))
b.boot=boot
signed_boot(b)
t0=b.state()[1]
if t0>=3600:
    raise RuntimeError('F skipped: playback confirmed at or after uptime 60 min')
b.save('F-start',f'remote LXb3EKWsInQ reference_uptime={t0}\nboot_id={boot}\n')
b.capture('F-net','/sbin/ip -4 route; /sbin/ip -6 route show default; /sbin/iptables -S OUTPUT; /sbin/ip6tables -S OUTPUT; true')
b.capture('F-player-early',PLAYER,35)
b.capture('F-app-early',APP)
b.log(f'F remote playback acknowledged, anchor uptime={t0:.2f}s')
for rel in (60,120,180):
    label='F'+str(rel)
    b.drop(t0+rel,label)
    b.snapshot(label,'default')
    b.capture(label+'-decoder',PLAYER,35)
    b.capture(label+'-app',APP)
    if rel==60:
        # Give the first verbose scan its own cache drop.
        vb=max(75,int(b.state()[1]-t0)+6)
        b.drop(t0+vb,'F'+str(vb))
        b.snapshot('F'+str(vb),'verbose')
try:
    b.offline('F-G')
    b.versions('F-G')
    b.capture('F-G-tv',PIPELINE)
    b.capture('F-G-failed',FAILED)
    b.capture('F-G-restarts',RESTART,65)
    b.capture('F-G-usb',SAFE_USB)
    b.capture('F-G-dumps',DUMPS)
    for k in ('rpm','system','user','usb','dumps'):
        a=sorted(line.rstrip() for line in (prev/('G-'+k+'.txt')).read_text().splitlines())
        z=sorted(line.rstrip() for line in (b.out/('F-G-'+k+'.txt')).read_text().splitlines())
        if any(x.startswith('ERROR ') for x in a+z):
            b.issue('F post-playback '+k+' comparison unavailable')
        else:
            delta=list(difflib.unified_diff(a,z,'before-F-'+k,'after-F-'+k,n=0,lineterm=''))
            b.save('F-G-diff-'+k,'\n'.join(delta)+'\n')
            if delta:
                b.issue('F '+k+' changed')
finally:
    b.cleanup()
b.save('F-status','Attended playback samples collected. Confirm the playback decoder and continuity before scoring.\n')
b.log('F samples and post-playback G saved')
