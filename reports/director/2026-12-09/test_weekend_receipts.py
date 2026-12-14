"""Fixtures for the Native weekend transcript formats."""

from contextlib import redirect_stdout
from pathlib import Path
import io
import json
import runpy
import tempfile
import unittest

HERE=Path(__file__).resolve().parent
PARSER=runpy.run_path(str(HERE/'parse-weekend-receipts.py'))
EMITTER=runpy.run_path(str(HERE.parents[2]/'artifacts/scripts/r0013bh/native-arm-evidence.py'))
GCC=PARSER['GCC']
GCC_CENSUS=dict(elfs=4796,exec_bytes=735633578,a32_est_bytes=276117548,unclassified=159)
OFF_CENSUS=dict(elfs=4793,exec_bytes=701762092,a32_est_bytes=300990787,unclassified=162)
CUSTOM_FIXTURE=dict(elfs=4700,exec_bytes=698000000,a32_est_bytes=290000000,unclassified=165)


def line(kind,qb,data):
    return f'{kind} {qb} '+json.dumps(data)


def perf_fixture(gate=None):
    observed=GCC_CENSUS if gate is None else gate
    return '\n'.join([
        'NATIVE_WORKDIR /fixture',
        line('IMAGE_BYTES',GCC,{'platform.img':1233125376,'data.img':1118674944,'systemrw.img':1630208}),
        line('IMAGE_CENSUS',GCC,GCC_CENSUS),
        line('GCC_METHOD_CHECK',GCC,dict(status='PASS',reference=GCC_CENSUS,observed=observed)),
        line('IMAGE_CENSUS','38075781',OFF_CENSUS),
        line('IMAGE_CENSUS','38075783',CUSTOM_FIXTURE),
    ])


def packet(prefix,payload):
    with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()) as out:
        EMITTER['packet'](prefix,payload,Path(temp))
        return out.getvalue()


def xz_fixture():
    pro=dict(flags=dict(optimization=['-O2'],thumb=['-mthumb'],ssp=['-fstack-protector-strong'],
                        lto=[],inline=['-fno-inline-functions']))
    xz=dict(component='xz',build_id='a',matched_debuginfo=[{'build_id':'a'}],producer_groups=[pro],
            notes=dict(recorded_switches=[dict(flags=dict(lto=['-flto']))]))
    soft=dict(optimization=['-Os'],thumb=['-mthumb'],ssp=['-fstack-protector'],lto=[],inline=[])
    return {'lanes':{
        'GCC':dict(version='5.8.1',release='1.15',binaries=[xz]),
        'LLVM':dict(version='5.8.1',release='1.65',binaries=[],obs_fallback=dict(
            exit=0,nevra_evidence=[[1,'building xz-5.8.1-1.65.src.rpm']],
            groups=[dict(component='liblzma',flags=soft)]))
    }}


def u1_fixture():
    def flip(name,weight):
        return dict(package=name,LLVM=dict(arm_bytes=weight,text_bytes=weight),
                    GCC=dict(arm_bytes=12,text_bytes=815))
    return dict(flip_count=2,top_flips=[flip('small',45),flip('large',25000)],top20_sources={
        'large':dict(evidence=[dict(path='pkg/CMakeLists.txt',line=42,text='set(CFLAGS "-marm") | evidence')],
                     evidence_count=2)})


class TestReceipts(unittest.TestCase):
    def test_perf_rows_and_delta(self):
        output=PARSER['perf_table'](perf_fixture())
        self.assertIn('701,762,092',output)
        self.assertIn('-33,871,486 (-4.60%)',output)
        self.assertIn('1,233,125,376',output)

    def test_perf_rejects_forged_gate(self):
        with self.assertRaisesRegex(ValueError,'differs from'):
            PARSER['perf_table'](perf_fixture(GCC_CENSUS|{'exec_bytes':735633579}))

    def test_perf_rejects_llvm_before_gate(self):
        row=line('IMAGE_CENSUS','38075781',OFF_CENSUS)
        with self.assertRaisesRegex(ValueError,'precedes'):
            PARSER['perf_table'](row+'\n'+perf_fixture())

    def test_perf_reports_a_held_lane(self):
        text=perf_fixture().rsplit('\n',1)[0]+'\n'+line('IMAGE_HOLD','38075783',{'reason':'member missing'})
        self.assertIn('member missing',PARSER['perf_table'](text))

    def test_xz_tiers_by_component(self):
        output=PARSER['xz_table'](packet('XZ_BASE_FLAGS',xz_fixture()))
        self.assertIn('-O2 (DWARF)',output)
        self.assertIn('-flto (ELF recorded switches)',output)
        self.assertIn('-Os (OBS compile argv)',output)
        self.assertIn('Unrecorded',output)

    def test_xz_unknown_with_mismatched_identity(self):
        payload=xz_fixture()
        payload['lanes']['LLVM']['obs_fallback']['nevra_evidence']=[[1,'xz-5.8.1-1.67.src.rpm']]
        output=PARSER['xz_table'](packet('XZ_BASE_FLAGS',payload))
        self.assertNotIn('-Os',output)

    def test_u1_rank_and_render_evidence(self):
        output=PARSER['u1_table'](packet('U1_PRODUCT_ISA',u1_fixture()))
        self.assertLess(output.index('| large |'),output.index('| small |'))
        self.assertIn('pkg/CMakeLists.txt:42',output)
        self.assertIn('&#124;',output)

    def test_packets_reject_bad_or_missing_parts(self):
        original=packet('U1_PRODUCT_ISA',u1_fixture()).splitlines()
        with self.assertRaisesRegex(ValueError,'incomplete'):
            PARSER['u1_table']('\n'.join([original[0],original[-1]]))
        parts=original[1].split()
        parts[2]=('A' if parts[2][0]!='A' else 'B')+parts[2][1:]
        with self.assertRaisesRegex(ValueError,'encoded SHA'):
            PARSER['u1_table']('\n'.join([original[0],' '.join(parts),original[-1]]))

    def test_installed_flip_table_covers_all_packages(self):
        names=['package'+str(i) for i in range(108)]
        raw=''.join(json.dumps({'package':n})+'\n' for n in names)
        items=[dict(package=n,hits=[],status='No installed ELF path match',
                    installed_elf_count=0,installed_arm_bytes=0) for n in names]
        items[1].update(hits=[dict(path='/usr/lib/installed.so')],installed_elf_count=1,
                        installed_arm_bytes=6000,historical_a32_est_bytes=2500,
                        optflags_classification=[dict(route='Spec overwrites CFLAGS/CXXFLAGS',
                        evidence=[dict(path='app.spec',line=2,text='export CFLAGS=-Os')])])
        report=dict(qb='38075781',original_flip_jsonl=raw,flip_count=108,
                    original_flip_sha256=PARSER['sha'](raw.encode()),installed_join=items)
        text=PARSER['u1_installed_table'](packet('U1_INSTALLED_FLIPS',report))
        self.assertIn('/usr/lib/installed.so',text)
        self.assertIn('6,000',text)
        self.assertNotIn('package100',text)
        report['installed_join'].pop()
        with self.assertRaisesRegex(ValueError,'does not cover'):
            PARSER['u1_installed_table'](packet('U1_INSTALLED_FLIPS',report))

    def test_packet_end_digest_is_independent(self):
        original=packet('XZ_BASE_FLAGS',xz_fixture()).splitlines()
        original[-1]='XZ_BASE_FLAGS_END '+'0'*64
        with self.assertRaisesRegex(ValueError,'JSON SHA'):
            PARSER['xz_table']('\n'.join(original))


if __name__=='__main__':
    unittest.main()
