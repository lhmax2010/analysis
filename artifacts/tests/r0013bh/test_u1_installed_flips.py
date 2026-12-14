"""Tests for path-and-hash binding and optflags-source routing."""

from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[3]
JOIN=runpy.run_path(str(ROOT/'artifacts/scripts/r0013bh/native-u1-installed-flips.py'))
MODULE=JOIN['rpm_join'].__globals__


class TestInstalledJoin(unittest.TestCase):
    def test_credit_identical_paths_and_record_digest_mismatch(self):
        raw=b'fixture ELF payload'
        sha=JOIN['lib']['sha'](raw)
        files={
            '/prd/usr/lib/a.so':dict(path='/prd/usr/lib/a.so',sha256=sha,a32_est_bytes=55),
            '/usr/lib/b.so':dict(path='/usr/lib/b.so',sha256='a'*64,a32_est_bytes=28),
            '/usr/lib/unrelated.so':dict(path='/usr/lib/unrelated.so',sha256=sha,a32_est_bytes=50),
        }
        metrics={k:0 for k in JOIN['ISA_METRICS']}
        metrics['arm_bytes']=40
        elfs={f'usr/lib/{n}.so':metrics for n in ('a','b')}
        with tempfile.TemporaryDirectory() as t:
            mirror=Path(t)
            rpm=mirror/'pkg.rpm'
            rpm.write_bytes(b'fixture RPM')
            clause=dict(name='pkg',origin=str(rpm),rpm_sha256=JOIN['lib']['sha'](rpm.read_bytes()),
                        srpm='pkg-1-2.src.rpm',arch='armv7l',epoch='0',version='1',release='2')

            def members(_,select):
                for n in elfs:
                    if select(n):
                        yield n,raw

            with patch.dict(MODULE,MIRROR=mirror), patch.dict(MODULE['lib'],
                     rpm_identity=lambda _:clause,rpm_members=members,ELF=lambda data:data,isa=lambda _:metrics):
                result=JOIN['rpm_join']('pkg',clause,elfs,files)
        self.assertEqual(result['status'],'Verified installed ELF')
        self.assertEqual([h['path'] for h in result['hits']],['/prd/usr/lib/a.so'])
        self.assertEqual([h['path'] for h in result['mismatches']],['/usr/lib/b.so'])
        dup=result | {'package':'pkg2'}
        counts=JOIN['aggregate']([result,dup])
        self.assertEqual(counts['arm_bytes'],40)
        self.assertEqual(counts['historical_a32_est_bytes'],55)
        self.assertEqual(counts['unique_installed_ELFs'],1)
        self.assertEqual(counts['shared_install_paths'],1)

    def test_no_match_does_not_open_uninstalled_rpm(self):
        result=JOIN['rpm_join']('test-ut-component-tomato',
             dict(rpm_sha256='test',srpm='test.src.rpm',origin='/missing'),
             {'usr/lib/test.so':{}},{})
        self.assertEqual(result['candidate_elfs'],0)
        self.assertFalse(result['hits'])

    def test_classify_replacement_and_inheritance(self):
        evidence=[
            dict(path='pkg/pkg.spec',line=11,text='export CFLAGS="-O3"'),
            dict(path='pkg/pkg.spec',line=12,text='export CXXFLAGS="$CXXFLAGS -ggdb"'),
            dict(path='pkg/CMakeLists.txt',line=32,text='set(CMAKE_C_FLAGS "-Os" CACHE STRING "" FORCE)'),
            dict(path='pkg/CMakeLists.txt',line=35,text='set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -g")'),
        ]
        items=JOIN['classification'](dict(evidence=evidence))
        self.assertEqual([x['route'] for x in items],[
            'Spec overwrites CFLAGS/CXXFLAGS','CMake replaces flags'])
        self.assertEqual([h['line'] for x in items for h in x['evidence']],[11,32])
        self.assertIn('Other',JOIN['classification'](dict(evidence=evidence[1:2]))[0]['route'])


if __name__=='__main__':
    unittest.main()
