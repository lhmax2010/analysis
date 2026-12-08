"""Export the exact Base package macro and the repository provenance for review."""
import base64
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET
import zlib

REPO = ('http://repos.vd.sec.samsung.net/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/'
        'standard/tizen-10.0-base-dev-llvm-standard_20261113.1/repos/base/armv7l/packages/')
NAME = 'gcc-warning-build-env-14.2.0-4.1.armv7l.rpm'


def fetch(path):
    if path.startswith(('/', '.')) or ':' in path or '..' in Path(path).parts:
        raise ValueError(path)
    return subprocess.check_output(['curl', '-fsSL', '--retry', '3', '--connect-timeout', '12',
                                    '--max-time', '180', REPO + path])


def verify(blob, node):
    if node is None or node.attrib['type'] != 'sha256' or hashlib.sha256(blob).hexdigest() != node.text:
        raise ValueError('Base publication digest mismatch')


def main():
    index = fetch('repodata/repomd.xml')
    primary, = [r for r in ET.fromstring(index) if r.get('type') == 'primary']
    packed = fetch(primary.find('{*}location').get('href'))
    verify(packed, primary.find('{*}checksum'))
    if packed.startswith(b'\xfd7zXZ'):
        xml = subprocess.run(['xz', '-dc'], input=packed, stdout=subprocess.PIPE, check=True).stdout
    else:
        xml = gzip.decompress(packed) if packed.startswith(b'\x1f\x8b') else packed
    row, = [p for p in ET.fromstring(xml) if p.find('{*}location').get('href').split('/')[-1] == NAME]
    href = row.find('{*}location').get('href')
    rpm = fetch(href)
    verify(rpm, row.find('{*}checksum'))
    Path(NAME).write_bytes(rpm)
    cpio = subprocess.check_output(['rpm2cpio', NAME])
    paths = subprocess.run(['cpio', '-it'], input=cpio, stdout=subprocess.PIPE, check=True).stdout.splitlines()
    path, = [p for p in paths if p.lstrip(b'./') == b'etc/rpm/macros.gcc_warning_force']
    macro = subprocess.run(['cpio', '-i', '--to-stdout', path.decode()], input=cpio,
                           stdout=subprocess.PIPE, check=True).stdout
    if not macro or macro.count(b'%__spec_prep_pre ') != 1:
        raise ValueError('missing or ambiguous prep definition')
    Path('macros.gcc_warning_force').write_bytes(macro)
    receipt = dict(rpm_url=REPO+href, repomd_sha256=hashlib.sha256(index).hexdigest(),
                   primary_sha256=hashlib.sha256(packed).hexdigest(), rpm_sha256=hashlib.sha256(rpm).hexdigest(),
                   source_rpm=row.findtext('{*}format/{*}sourcerpm'), archive_path=path.decode(),
                   macro_bytes=len(macro), macro_sha256=hashlib.sha256(macro).hexdigest())
    print('BASE_MACRO', json.dumps(receipt, sort_keys=True))
    print('MACRO_PART', base64.b64encode(zlib.compress(macro,9)).decode())


if __name__ == '__main__':
    main()
