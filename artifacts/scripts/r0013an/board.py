"""Workstation-only L1 or 4K CPU capture on the audited A serial."""
import os
import re
import subprocess
import sys
import time
from pathlib import Path
root=Path(os.environ['BOARD_AUDIT_ROOT'])
qb=os.environ['BOARD_AUDIT_QB']
serial=os.environ['BOARD_AUDIT_SERIAL']
aj=Path(__file__).resolve().parents[1]/'r0013aj'
kit=Path(sys.argv[2]).resolve()
sdb=['sdb','-s',serial]
if qb!='37864535' or serial!='192.168.108.25:26101':raise ValueError('A only')
def shell(cmd,timeout=40):
    return subprocess.check_output(sdb+['shell',cmd],timeout=timeout).decode(errors='replace').strip()
def account(mode,uid):
    subprocess.run(sdb+['root',mode],timeout=20,check=True)
    for _ in range(15):
        if shell('id -u')==uid:return
        time.sleep(1)
    raise ValueError('privilege transition')
def bind():
    boot=shell('cat /proc/sys/kernel/random/boot_id')
    if not re.fullmatch('[a-f0-9-]{36}',boot):raise ValueError('boot ID')
    os.environ['BOARD_AUDIT_BOOT']=boot
    subprocess.run([sys.executable,'-B',kit,'collect',root,serial,qb,'1','id'],check=True)
    return boot, root/qb/boot
def capture(folder,name,cmd,timeout=40):
    result=shell(cmd,timeout)
    (folder/name).write_text(result+'\n')
    return result
def reboot(prior):
    account('on','0')
    subprocess.run(sdb+['shell','/usr/sbin/reboot'],timeout=25)
    end=time.monotonic()+240
    while time.monotonic()<end:
        try:
            b=shell('cat /proc/sys/kernel/random/boot_id',5)
            if b!=prior and re.fullmatch('[a-f0-9-]{36}',b):return bind()
        except (OSError,subprocess.SubprocessError):pass
        subprocess.run(['sdb','connect',serial.split(':')[0]],capture_output=True,timeout=12)
        time.sleep(4)
    raise ValueError('reconnect deadline')
def l1(n):
    old,_=bind()
    boot,folder=reboot(old)
    print('L1_BOOT',n,boot,flush=True)
    account('on','0')
    capture(folder,'l1-early.txt','cat /proc/uptime; cat /proc/swaps; dmesg | grep -Ei "ENUM_INPUT:|JackId_Status|eSrc.*disconnect" | tail -60; pidof tv-viewer; true')
    subprocess.run([sys.executable,'-B',aj/'warm-roster.py',root,serial,qb,boot],check=True)
    subprocess.run([sys.executable,'-B',aj/'boot-units.py',root,serial,qb,boot],check=True)
    result=capture(folder,'l1-launch.txt',"""echo PRIOR; pidof tv-viewer; app_launcher -r org.tizen.tv-viewer; echo CALL; cat /proc/uptime; app_launcher -s org.tizen.tv-viewer; sleep 3; pidof tv-viewer; n=$(cut -d. -f1 /proc/uptime); vlogutil -s -v hwclock --start-from=0 --end-to=$((n+2)) | grep -E 'PROC_PRELAUNCH.*org.tizen.tv-viewer\\|org.tizen.tv-viewer|app_launcher:.*APP_START.*appid\\(org.tizen.tv-viewer\\)|tv-viewer:.*ui_app_resume' | tail -100""",100)
    capture(folder,'l1-close.txt','app_launcher -t org.tizen.tv-viewer; sleep 3; aul_window get_focused_pid')
    print('L1_READBACK',n,result[:160],flush=True)
    account('off','5001')
def playback():
    b,folder=bind()
    account('on','0')
    raw=capture(folder,'an-play-start.txt','cat /proc/uptime; sha256sum /root/pm0013aj-4k.mp4; aul_window get_focused_pid')
    if '51622e2a8c8189aae93f995d8baf5e061cad1b86b9252e68b51f21c71237fcf3' not in raw:raise ValueError('clip')
    capture(folder,'an-play-launch.txt','cat /proc/uptime; aul_test launch org.tizen.video-player-tv __APP_SVC_OPERATION__ http://tizen.org/appcontrol/operation/view __APP_SVC_URI__ file:///root/pm0013aj-4k.mp4 __APP_SVC_MIME__ video/mp4')
    def media(name,seconds):
        capture(folder,name,'n=$(cut -d. -f1 /proc/uptime); vlogutil -s -v hwclock --start-from=$((n-'+str(seconds)+')) --end-to=$((n+2)) | grep -Ei "DvdeCodecStart|GST_MESSAGE_EOS received|intercepted EOS event on the sinkpad of video sink" | tail -80',60)
    start=time.monotonic()
    with (folder/'an-play-cpu.txt').open('x') as log:
        for i in range(65):
            time.sleep(max(0,start+10*i-time.monotonic()))
            result=shell('cat /proc/sys/kernel/random/boot_id; cat /proc/uptime; head -1 /proc/stat; aul_window get_focused_pid')
            if result.splitlines()[0]!=b:raise ValueError('boot changed')
            print(result,file=log,flush=True)
            if i==2:media('an-play-decoder.txt',35)
    media('an-play-eos.txt',35)
    capture(folder,'an-play-focus-at-eos.txt','p=$(aul_window get_focused_pid | tail -1); p=${p##* }; echo "$p"; cat /proc/$p/comm')
    capture(folder,'an-play-home.txt','app_launcher -t org.tizen.video-player-tv; sleep 2; p=$(aul_window get_focused_pid | tail -1); p=${p##* }; echo "$p"; cat /proc/$p/comm')
try:
    if sys.argv[1]=='l1':
        for n in range(int(sys.argv[3]),6):l1(n)
    elif sys.argv[1]=='play':playback()
    else:raise ValueError('mode')
finally:
    if shell('id -u')!='5001':account('off','5001')
    print('FINAL_UID',shell('id -u'),flush=True)
