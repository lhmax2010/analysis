"""Regression tests for real GNU split debug and release-bound OBS argv."""

from pathlib import Path
import runpy
import struct
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[3]
XZ=runpy.run_path(str(ROOT/'artifacts/scripts/r0013bh/native-xz-base-flags.py'))
LIB=XZ['lib']


class TestSplitDebug(unittest.TestCase):
    def test_split_debug_file_uses_nobits(self):
        with tempfile.TemporaryDirectory() as t:
            directory=Path(t)
            source=directory/'test.c'
            source.write_text('__attribute__((section(".llvmcmd"),used)) '
                              'const char switches[]="-marm";\n'
                              'int sample(int x){return x+1;}\n')
            runtime=directory/'libtest.so'
            debug=directory/'libtest.so.debug'
            subprocess.run(['gcc','-g','-gdwarf-4','-O2','-fstack-protector-strong',
                            '-fno-inline-functions','-shared','-fPIC',
                            '-Wl,--build-id',source,'-o',runtime],check=True)
            subprocess.run(['objcopy','--only-keep-debug',runtime,debug],check=True)
            subprocess.run(['objcopy','--strip-debug',runtime],check=True)
            original=LIB['ELF'](runtime.read_bytes())
            companion=LIB['ELF'](debug.read_bytes())
            self.assertEqual(companion.names['.text'][1],8)
            self.assertEqual(companion.names['.llvmcmd'][1],8)
            self.assertEqual(companion.by_name('.text'),b'')
            self.assertEqual(XZ['recorded_notes'](companion)['recorded_switches'],[])
            self.assertTrue(original.build_id())
            self.assertEqual(original.build_id(),companion.build_id())
            self.assertEqual(XZ['recorded_notes'](original)['recorded_switches'][0]['flags']['thumb'],['-marm'])
            units,holds=XZ['cu_producers'](companion)
            self.assertEqual(holds,[])
            flags=XZ['evidence_groups'](units)[0]['flags']
            self.assertIn('-O2',flags['optimization'])
            self.assertIn('-fstack-protector-strong',flags['ssp'])
            self.assertIn('-fno-inline-functions',flags['inline'])
            data=bytearray(debug.read_bytes())
            offset=struct.unpack_from(companion.endian+'Q',data,40)[0]
            section_size=struct.unpack_from(companion.endian+'H',data,58)[0]
            section=companion.sections.index(companion.names['.debug_info'])
            struct.pack_into(companion.endian+'Q',data,offset+section*section_size+24,len(data)+512)
            with self.assertRaisesRegex(ValueError,'ELF section exceeds file'):
                LIB['ELF'](bytes(data)).by_name('.debug_info')

    def test_last_success_only_yields_exact_shipped_release(self):
        args=[]
        sources=[
            b'[ 3s] Wrote: /out/xz-5.8.1-1.65.2.armv7l.rpm\n',
            b'[ 4s] Building xz-5.8.1-1.65.src.rpm\n'
            b'[ 7s] arm-linux-gnueabi-clang -Os -mthumb -o xz-main.o -c main.c\n',
        ]

        def run(command,*,stdout,env,**kw):
            self.assertIn('168.219.245.220',env['no_proxy'])
            stdout.write(sources[len(args)])
            args.append(command)
            return SimpleNamespace(returncode=0)

        with tempfile.TemporaryDirectory() as t, patch('shutil.which',return_value='/mock/osc'), patch('subprocess.run',side_effect=run):
            receipt=XZ['obs_log'](Path(t),'1.65')
        self.assertIn('--lastsucceeded',args[0])
        self.assertEqual(len(receipt['prior_attempts']),1)
        self.assertEqual(receipt['groups'][0]['flags']['optimization'],['-Os'])


if __name__=='__main__':
    unittest.main()
