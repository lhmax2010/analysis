"""Read full retained flash archives; authenticate compressed bytes before releasing member sizes."""
import hashlib
import json
from pathlib import Path
import tarfile

STORE=Path('/home1/chengkai/vd-tree/workspace/qb-evidence')
QBS=('37564293','37864535','37864724','37864601','37864774')


def inspect(qb):
    folder, = STORE.glob(qb+'-*')
    record=json.loads((folder/'identity.json').read_bytes())
    if str(record['qb_id_operator_supplied']) != qb:
        raise ValueError('capture identity')
    item, = [p for p in record['payloads'] if p['file'].endswith('.tar.gz')]
    name=item['file']
    if name != Path(name).name or not name.startswith(folder.name[len(qb)+1:]+'_'):
        raise ValueError('archive label')
    arc=folder/name
    checks=record['files']
    if arc.is_symlink() or arc.stat().st_size!=item['bytes'] or checks[name]!=item['sha256']:
        raise ValueError('archive manifest')
    sha=hashlib.sha256()
    with arc.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):
            sha.update(block)
        if sha.hexdigest()!=checks[name]:
            raise ValueError('archive checksum')
        stream.seek(0)
        with tarfile.open(fileobj=stream,mode='r|gz') as tar:
            sizes={m.name:m.size for m in tar if m.isfile() and m.name.endswith(('.img','/uImage','/zImage'))}
    print('FLASH_ARCHIVE',qb,record['product'],item['bytes'],sha.hexdigest(),'members',json.dumps(sizes,sort_keys=True))


if __name__=='__main__':
    for qb in QBS:
        try:
            inspect(qb)
        except (OSError,ValueError,KeyError,tarfile.TarError) as exc:
            print('ARCHIVE_OPEN',qb,str(exc))
