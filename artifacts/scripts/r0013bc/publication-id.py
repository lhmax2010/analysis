"""Native read-only publication check. Fetch metadata and the PERF RPM to local scratch only."""
from pathlib import Path
import base64
import csv
import hashlib
import json
import re
import runpy
import subprocess
import sys
import xml.etree.ElementTree as ET
import zlib

here = Path(__file__).resolve().parent
repo = runpy.run_path(str(here / 'preflight-base-qb.py.txt'))
retain = runpy.run_path(str(here / 'qb-retain.py.txt'))
check = runpy.run_path(str(here / 'product.py.txt'))['check_publication']
kernel = runpy.run_path(str(here / 'kernel-size.py.txt'))['raw_kernel']
sha = lambda data: hashlib.sha256(data).hexdigest()


def member(rpm, name):
    rows = subprocess.check_output(['rpm', '-qp', '--qf', r'[%{FILENAMES}\t%{FILESIZES}\t%{FILEDIGESTS}\n]', rpm], text=True)
    (_, size, digest), = [tuple(line.split('\t')) for line in rows.splitlines() if line.split('\t')[0] == name]
    with subprocess.Popen(['rpm2cpio', rpm], stdout=subprocess.PIPE) as proc:
        result = subprocess.run(['cpio', '--quiet', '-i', '--to-stdout', '.' + name, name.lstrip('/')],
                                stdin=proc.stdout, stdout=subprocess.PIPE, check=True)
        proc.stdout.close()
        if proc.wait() != 0:
            raise ValueError('rpm2cpio failed')
    if len(result.stdout) != int(size) or sha(result.stdout) != digest:
        raise ValueError('RPM member size or digest differs for ' + name)
    return result.stdout


def compare_archive(qb, flat, new_rows):
    original = {'37992109':'37864535', '37992127':'37864601', '37992177':'37864774'}[qb]
    capture = Path('/home1/chengkai/vd-tree/workspace/qb-evidence')
    path, = capture.glob(original+'-*/identity.json')
    receipt = json.loads(path.read_bytes())
    if str(receipt['qb_id_operator_supplied']) != original:
        raise ValueError('retained original identity differs')
    folder = path.parent
    def checked(name):
        p = folder / name
        if sha(p.read_bytes()) != receipt['files'][name]:
            raise ValueError('retained digest mismatch '+name)
        return p
    with checked('rpm-identities.tsv').open() as f:
        old_rows = list(csv.reader(f, delimiter='\t'))[1:]
    rpm_row, = [r for r in old_rows if r[:2] == ['tztv-kernel-perf','armv7l']]
    rpm = checked(rpm_row[-2][:16]+'-'+rpm_row[-1].rsplit('/',1)[1])
    u, z = (member(rpm, '/perf/'+n) for n in ('uImage','zImage'))
    old, old_id = kernel(u,z)
    note = bytes.fromhex('040000001400000003000000474e5500')
    def normalized(b):
        i=b.index(note)+len(note)
        return b[:i]+bytes(20)+b[i+20:]
    prev={tuple(r[:5]) for r in old_rows}
    now={tuple(r[:5]) for r in new_rows}
    print('ARCHIVE_PAIR',json.dumps(dict(qb=qb,original=original,old_build_id=old_id,old_Image_sha256=sha(old),
          Image_exact=flat==old, Image_equal_masking_only_build_id=normalized(old)==normalized(flat),
          product_repo_NEVRA_removed=len(prev-now),product_repo_NEVRA_added=len(now-prev),
          scope='published Product RPM inventory; installed platform membership requires image receipt')))
    (Path(qb)/'repo-nevra-differences.json').write_text(json.dumps(dict(removed=sorted(prev-now),added=sorted(now-prev)))+'\n')


def inspect(r):
    qb, url = r['qb'], r['product_url']
    folder = Path(qb)
    folder.mkdir()
    xml = repo['fetch'](url + 'builddata/build.xml', 2 << 20)
    check(xml, url, retain['BASE'] + r['base'] + '/')
    (folder/'build.xml').write_bytes(xml)
    tree = ET.fromstring(xml)
    print('BUILD_XML', qb, len(xml), sha(xml), base64.b64encode(zlib.compress(xml, 9)).decode(), flush=True)
    rows = retain['inventory'](repo, url, folder)
    row, = [v for v in rows if v[:2] == ('tztv-kernel-perf', 'armv7l')]
    rpm = folder / row[-1].rsplit('/', 1)[1]
    blob = repo['fetch'](row[-1], 256 << 20)
    if sha(blob) != row[-2]:
        raise ValueError('published PERF RPM hash mismatch')
    rpm.write_bytes(blob)
    u, z = (member(rpm, '/perf/'+s) for s in ('uImage','zImage'))
    flat, build_id = kernel(u,z)
    cl_fields = [(n.tag,n.text) for n in tree.iter()
                 if n.text and re.search(r'cl\b|changelist|shelf|shelve',n.tag,re.I)]
    print('PERF_IDENTITY',json.dumps(dict(qb_operator=qb,release=tree.findtext('id'),base=tree.findtext('base_repo'),
          buildconf=tree.findtext('buildconf_version'),cl_expected=r['cl'],xml_cl_fields=cl_fields,
          rpm=rpm.name,bytes=len(blob),sha256=row[-2],vcs=row[-3],build_id=build_id,
          Image_sha256=sha(flat),Image_bytes=len(flat),uImage_sha256=sha(u),zImage_sha256=sha(z),
          repository_ledger_sha256=sha((folder/'rpm-identities.tsv').read_bytes())),sort_keys=True))
    matches=[(k,v) for k,v in cl_fields if re.search(r'(?<!\d)'+re.escape(r['cl'])+r'(?!\d)',v)]
    print('SOURCE_CL',qb,'XML_MATCH' if matches else 'HOLD_OPERATOR_CL_ONLY',matches)
    try:
        compare_archive(qb,flat,rows)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        print('ARCHIVE_PAIR_HOLD',qb,str(exc)[:300])
    print('FLASH_PAYLOAD',qb,'workstation verification pending',retain['image_path'](url))


if __name__ == '__main__':
    rows = {r['qb']:r for r in csv.DictReader((here/'operator-products.tsv').open(), delimiter='\t')}
    failed = False
    for qb in ('37992177','37992109','37992127'):
        try:
            inspect(rows[qb])
        except (OSError, ValueError, KeyError, subprocess.SubprocessError, ET.ParseError) as exc:
            print('IDENTITY_HOLD', qb, str(exc)[:500])
            failed = True
    sys.exit(int(failed))
