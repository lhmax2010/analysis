from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import n5


class Delivery(unittest.TestCase):
    def test_top_die(self):
        text=""" <0><a>: Abbrev Number: 1 (DW_TAG_compile_unit)
   <b> DW_AT_producer : (indirect string, offset: 0x000): GNU C
   <c> DW_AT_name : (indexed string: 0): lib.c
   <d> DW_AT_comp_dir : /build
 <1><f>: Abbrev Number: 2 (DW_TAG_subprogram)
   <e> DW_AT_name : some_function"""
        self.assertEqual(list(n5.units(text)),[('lib.c','/build','GNU C')])

    def test_mixed_shipped_units(self):
        with tempfile.TemporaryDirectory() as tmp:
            w=Path(tmp)
            lanes={}
            for k,level in [('baseline','-O0'),('treatment','-Os')]:
                (w/k).mkdir()
                (w/k/'driver-argv.txt').write_text(f'PM12_DRIVER compile clang -c lib.c -O0 {level} HOOK=\n')
                lanes[k]=dict(error=None,metrics=dict(files=[dict(rpm='test',path='/lib',debug_file=k)]),
                    delivery=dict(relevant_links=1,treated_links=1,missing_dwarf_elfs=0,response_unresolved=False))
            foreign=('sqlite3.c','/vendor','GNU C17 -O0')
            def read(p):
                if p.name=='archive':return [foreign]
                return [('lib.c','/build','clang -O0'+(' -Os' if p.name=='treatment' else '')),foreign]
            with patch.object(n5,'read_units',side_effect=read),patch.object(n5,'candidates',return_value=[('P4:sqlite.a',Path('archive'),'same')]):
                self.assertTrue(n5.check(w,lanes)['pass'])
                (w/'treatment/driver-argv.txt').write_text('PM12_DRIVER compile clang -Os -O1 -c lib.c HOOK=\n')
                self.assertFalse(n5.check(w,lanes)['pass'])
            with patch.object(n5,'read_units',side_effect=read),patch.object(n5,'candidates',return_value=[]):
                self.assertEqual(n5.check(w,lanes)['held_foreign'],1)


if __name__=='__main__':
    unittest.main()
