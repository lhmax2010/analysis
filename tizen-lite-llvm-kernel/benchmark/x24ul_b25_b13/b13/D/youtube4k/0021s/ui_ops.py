"""X24UL .13 YouTube UI controls after authorization and T0."""

import argparse
import csv
import hashlib
import io
import re
import subprocess
import time

from cpu_playback import board, configure
from sample import APP, DECODE_KERNEL
from tv_state import SOURCE_READ, is_hdmi1
from ui import keys, rec, screen, show_state, YOUTUBE


def ocr_screen(r):
    """Keep a screenshot digest and remove the image after the local read."""
    path=r.out/'screen.png'
    try:
        screen(r)
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        (r.out/'screen-sha256.txt').write_text(digest+'  screen.png (deleted after reading)\n')
        output=subprocess.run(['tesseract',str(path),'stdout','--psm','11','tsv'],
                              capture_output=True,text=True,timeout=10,check=True)
        groups={}
        for item in csv.DictReader(io.StringIO(output.stdout),delimiter='\t'):
            text=item['text'].strip()
            if not text:
                continue
            key=tuple(item[field] for field in ('block_num','par_num','line_num'))
            groups.setdefault(key,[]).append((int(item['left']),int(item['top']),text))
        for group in list(groups.values())[:50]:
            words=' '.join(text for _,_,text in sorted(group))
            words=re.sub(r'[^\s]+@[^\s]+','[account]',words)
            print(min(x for x,_,_ in group),min(y for _,y,_ in group),words)
    finally:
        path.unlink(missing_ok=True)


def exit_app(r):
    if r.peers('peer')!='0':
        raise RuntimeError('SDB or UID 0 not verified')
    record=board.helpers.get(r,'app-before',APP,10)
    if 'cobalt' in record.lower():
        board.helpers.get(r,'terminate',f'app_launcher -t {YOUTUBE}',12)
    for n in range(8):
        state=board.helpers.get(r,f'check-app-{n}',APP,10)
        if 'cobalt' not in state.lower():
            break
        time.sleep(.5)
    else:
        raise RuntimeError('Cobalt still present after terminate')
    focus=board.helpers.get(r,'focus-after','aul_window get_focused_pid',10)
    pid=re.search(r'(?m)^\[get_focused_pid\] result: ([1-9]\d*)$',focus)
    if pid:
        board.helpers.get(r,'focus-after-comm',f'cat /proc/{pid[1]}/comm')
    source=board.helpers.get(r,'source-after',SOURCE_READ,10)
    board.helpers.usb_check(r,board.usb_baseline('13'))
    board.network(r,'network-after')
    board.checkpoint(r,'exit')
    if not is_hdmi1(source):
        raise RuntimeError('HDMI1 baseline not verified after exit')
    print(focus,source,'Cobalt not running',flush=True)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('image',choices=('D','O2'))
    cli.add_argument('label')
    cli.add_argument('action',choices=('screen','key','state','decoder','exit'))
    cli.add_argument('keys',nargs='*')
    args=cli.parse_args()
    if not re.fullmatch(r'[a-z0-9_-]+',args.label):
        raise ValueError('Invalid operation label')
    configure(args.image)
    r=rec('13',1,args.label)
    if args.action=='key':
        keys(r,args.keys)
    elif args.action=='screen':
        ocr_screen(r)
    elif args.action=='state':
        show_state(r)
    elif args.action=='exit':
        exit_app(r)
    else:
        print(board.helpers.get(r,'decoder',DECODE_KERNEL,10))
