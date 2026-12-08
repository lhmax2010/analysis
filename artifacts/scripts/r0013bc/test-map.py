import hashlib
from pathlib import Path
import runpy
import struct
import unittest

compare = runpy.run_path(str(Path(__file__).with_name('bt-map.py')))['compare']


class Relink(unittest.TestCase):
    def test_all_differences_and_note_scope(self):
        def sample(note, text='a', bss=96):
            return ({'.note.gnu.build-id': dict(offset=0, type=7, flags=2, size=len(note),
                                                sha256=hashlib.sha256(note).hexdigest()),
                     '.text': dict(flags=6, sha256=text), '.bss': dict(flags=3,size=bss)}, bytes(32), None)
        a = struct.pack('<III',4,20,3) + b'GNU\0' + bytes(20)
        b = a[:-1] + b'y'
        original = sample(a)
        self.assertTrue(compare(original,sample(b),a,b)['qualified'])
        replay = (sample(b,'b',100)[0], struct.pack('<8I',1,10,0,0,0,0,0,0)+bytes(32),None)
        diff = compare(original,replay,a,b)
        self.assertFalse(diff['qualified'])
        self.assertEqual(set(diff['allocated_sections']),{'.text','.bss'})
        self.assertEqual(len(diff['program_headers']),10)
        broken = b[:12]+b'BAD\0'+b[16:]
        with self.assertRaisesRegex(ValueError,'unexpected GNU'):
            compare(original,sample(broken),a,broken)


if __name__=='__main__':
    unittest.main()
