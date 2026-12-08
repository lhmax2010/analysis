"""Regression for the retained shared root and the relink acceptance boundary."""
from pathlib import Path
import runpy
import tempfile
import unittest

worker = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'r0013az/bt-map.py'))


class RetainedRelink(unittest.TestCase):
    def test_shared_root_and_baseline_proof(self):
        with tempfile.TemporaryDirectory() as tmp:
            package = Path(tmp)
            suffix = Path('GBS-ROOT/local/BUILD-ROOTS/scratch.armv7l.0')
            # Stale per-lane roots must never be selected.
            (package / 'baseline' / suffix).mkdir(parents=True)
            with self.assertRaisesRegex(ValueError, 'found 0'):
                worker['retained_inputs'](package, 'pinned')
            (package / suffix).mkdir(parents=True)
            self.assertEqual(worker['retained_inputs'](package, 'pinned'),
                             (package / suffix, package / 'baseline/elf-proof/pinned.elf'))
            (package / suffix.with_suffix('.1')).mkdir()
            with self.assertRaisesRegex(ValueError, 'found 2'):
                worker['retained_inputs'](package, 'pinned')

    def test_all_allocated_sections_and_program_headers(self):
        compare = worker['mismatch']
        reference = {'.text': {'flags': 6, 'sha256': 'a'}, '.bss': {'flags': 3, 'size': 20}}
        base = (reference, bytes(64), None)
        self.assertEqual(compare(base, (dict(reference, debug={'flags': 0}), bytes(64), None)), '')
        for name, value in [('.text', {'flags': 6, 'sha256': 'b'}),
                            ('.bss', {'flags': 3, 'size': 19}),
                            ('.new', {'flags': 2})]:
            diff = compare(base, (dict(reference, **{name: value}), bytes(40) + b'x' + bytes(23), None))
            self.assertIn('first differing allocated section ' + name, diff)
            self.assertIn('program_header[1] byte 8', diff)
        self.assertIn('.bss', compare(base, ({'.text': reference['.text']}, bytes(64), None)))
        self.assertIn('program_header', compare(base, (reference, bytes(32), None)))


if __name__ == '__main__':
    unittest.main()
