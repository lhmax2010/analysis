"""Fixtures for the ELF provider scan and release-bound OBS source lookup."""

import gzip
import hashlib
import io
from pathlib import Path
import runpy
import tempfile
import unittest
import zipfile

ROOT=Path(__file__).resolve().parents[3]
U1=runpy.run_path(str(ROOT/'artifacts/scripts/r0013bh/native-u1-image-providers.py'))
XZ=runpy.run_path(str(ROOT/'artifacts/scripts/r0013bh/native-xz-165-source-flags.py'))
ID='1'*32


def archive(entries):
    result=bytearray()
    for name,blob in [*entries,('TRAILER!!!',b'')]:
        name=name.encode()+b'\0'
        fields=(1,0o100644,0,0,1,0,len(blob),0,0,0,0,len(name),0)
        result+=b'070701'+''.join(f'{n:08x}' for n in fields).encode()+name
        result+=b'\0'*((-len(result))%4)
        result+=blob
        result+=b'\0'*((-len(result))%4)
    return gzip.compress(bytes(result))


class TestProvenance(unittest.TestCase):
    def test_scan_member_without_a_nominal_path_and_nested_elf(self):
        elf=b'\x7fELFtest member'
        capsule=io.BytesIO()
        with zipfile.ZipFile(capsule,'w',compression=zipfile.ZIP_DEFLATED) as out:
            out.writestr('bin/libv.so',elf)
        data=archive([('other/lib-unrelated-name.so',elf),('apps/qa.wgt',capsule.getvalue())])
        found={}
        with tempfile.TemporaryDirectory() as temp:
            U1['scan_members'](io.BytesIO(data),Path(temp),lambda name,digest:found.update({name:digest}))
        expected=hashlib.sha256(elf).hexdigest()
        self.assertEqual(found,{'other/lib-unrelated-name.so':expected,'apps/qa.wgt!bin/libv.so':expected})

    def test_installed_arm_bytes_independent_of_providers(self):
        paths={
            '/lib/a':dict(mode='ARM',sha256='h1',flip_packages=['base'],exec_bytes=10,a32_est_bytes=8),
            '/lib/b':dict(mode='THUMB',sha256='h2',flip_packages=['b'],exec_bytes=40,a32_est_bytes=1),
        }
        matched={'h1':[{'name':'base-perf','member':'var/a'}]}
        below=U1['breakdown'](paths,matched,False)
        self.assertEqual(below['installed_a32_est_bytes'],9)
        self.assertEqual(below['unique_image_paths'],2)
        self.assertEqual(paths['/lib/a']['provider_status'],'different package provides identical bytes')
        self.assertEqual(paths['/lib/b']['provider_status'],'provider unresolved, RPM scan incomplete')
        U1['breakdown'](paths,matched,True)
        self.assertEqual(paths['/lib/b']['provider_status'],'no provider in this repo')

    def test_obs_release_provenance_and_conflict(self):
        rows=[dict(versrel='5.8.1-1',bcnt='65',srcmd5=ID,rev='31',time='140',duration='40'),
              dict(versrel='5.8.1-1',bcnt='66',srcmd5='2'*32,rev='32',time='150',duration='20')]
        rpms=[dict(source_md5=ID,buildtime=124),dict(source_md5=ID,buildtime=128)]
        binding=XZ['bind_source'](rows,rpms)
        self.assertEqual(binding['srcmd5'],ID)
        self.assertEqual(XZ['build_window'](binding,rpms)[:2],(100,140))
        with self.assertRaisesRegex(ValueError,'conflicts'):
            XZ['bind_source'](rows,[dict(source_md5='2'*32)])

    def test_project_config_revision_and_context(self):
        rows=[dict(rev='17',time='90'),dict(rev='18',time='142')]
        self.assertEqual(XZ['historical_config'](rows,100,140)['rev'],'17')
        with self.assertRaisesRegex(ValueError,'changed within'):
            XZ['historical_config'](rows+[dict(rev='19',time='121')],100,140)
        text=b'%ifarch armv7l\nOptflags: armv7l -Os -mthumb\n%else\nOptflags: x86_64 -O2\n%endif\n'
        self.assertEqual(XZ['relevant_text'](text,'config')[0]['conditions'],['%ifarch armv7l'])
        listing=b'<directory><entry name="_config" md5="11111111111111111111111111111111"/></directory>'
        self.assertEqual(XZ['file_md5'](listing,'_config'),ID)
        with self.assertRaisesRegex(ValueError,'digest differs'):
            XZ['verify_bytes'](text,ID,'_config')

    def test_current_log_requires_build_source_and_exact_runtime_filename(self):
        log=(f"Building xz for project OBS srcmd5 '{ID}'\n"
             'arm-cc -Os -mthumb -c src/liblzma/common.c -o liblzma_la-common.o\n'
             'Wrote: /pkgs/xz-5.8.1-1.65.armv7l.rpm\n').encode()
        parsed=XZ['log_argv'](log,ID)
        self.assertEqual(parsed['compile_argv_count'],1)
        self.assertEqual(parsed['groups'][0]['component'],'liblzma')
        self.assertEqual(parsed['groups'][0]['flags']['optimization'],['-Os'])
        wrong=log.replace(b'-1.65.',b'-1.66.')
        self.assertIn('hold',XZ['log_argv'](wrong,ID))


if __name__=='__main__':
    unittest.main()
