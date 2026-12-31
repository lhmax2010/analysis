"""Read the v7.7 USB baselines without rebooting or accessing media files."""
import json
from pathlib import Path
import sys

sys.path.append('.0021g')
from workflow import helpers

WORK=Path('.0021i')
helpers.capture.WORK=WORK


def main(board):
    old=json.loads(Path(f'.0021h/cohort-{board}.json').read_text())
    boot=old['attempts'][-1]['boot_id']
    r=helpers.Recorder(board,f'usb-baseline-{board}',boot)
    if r.local('connect',['sdb','connect',r.serial])[0] != 0 or r.peers('peer')!='0':
        raise RuntimeError('SDB peer or standard root receipt unavailable')
    r.identify()
    flags=helpers.get(r,'usb',helpers.USB)
    devices=[line.split('|')[1:] for line in flags.splitlines() if line.startswith('USB|')]
    if not devices or any(not len(row)==8 for row in devices):
        raise RuntimeError('USB inventory missing or malformed')
    powered=[row for row in devices if row[5]!='0']
    if any(row[3].lower()=='09' for row in powered):
        raise RuntimeError('External USB hub present')
    status=helpers.get(r,'usb-storage-mounts',"""grep -E ' /opt/media/USBDrive| /run/media/' /proc/mounts || true
for d in /sys/class/block/sd*; do
    test -e "$d" || continue
    printf 'BLOCK|%s\n' "${d##*/}"
done""")
    if board=='25':
        if any(row[1].lower() in ('090c','046d') or re_search_storage(row) for row in powered) or status.strip():
            raise RuntimeError('Removable USB storage or Logitech still visible on .25')
    else:
        q=helpers.BASE/'b13/D/step0/reconnected/usb.txt'
        if sorted(flags.splitlines())!=sorted(q.read_text().splitlines()):
            raise RuntimeError('.13 USB inventory differs from the existing Kingston baseline')
    if r.peers('peer-final')!='0':
        raise RuntimeError('SDB peer or UID changed')
    output=dict(board=board,boot_id=boot,disposition='new no-drive baseline' if board=='25' else 'existing Kingston baseline verified',
                devices=devices,uptime_s=r.last_uptime,storage_mounts=status.splitlines(),result='PASS')
    (r.out/'result.json').write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(output,ensure_ascii=False),flush=True)


def re_search_storage(row):
    name=(' '.join(row[6:])).lower()
    return any(word in name for word in ('flash drive','datatraveler','mass storage','logitech'))


if __name__=='__main__':
    main(sys.argv[1])
