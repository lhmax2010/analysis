import contextlib
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from collect_u11 import main, parse_args


SERIAL = '192.168.108.13:26101'
BUILD = 'test-build'
ARGS = ['--serial', SERIAL, '--expected-build', BUILD]


def connect(args):
    args.build = BUILD
    args.board = '13'


class AttemptLimitTests(unittest.TestCase):
    def test_default_stops_at_five(self):
        self.check_boundary(5, [])

    def test_configured_limit_stops_at_eight(self):
        self.check_boundary(8, ['--max-attempts', '8'])

    def check_boundary(self, limit, options):
        with TemporaryDirectory() as tmp:
            cohort = Path(tmp) / SERIAL.replace(':', '_') / BUILD
            cohort.mkdir(parents=True)
            argv = ['collect_u11.py', *ARGS, '--output-dir', tmp, *options]
            for count in range(1, limit):
                (cohort / f'attempt-{count:02d}').mkdir()

            class ReachedCollector(Exception):
                pass

            with patch('sys.argv', argv), patch('collect_u11.u7.connect', side_effect=connect), \
                    patch('collect_u11.u7.FixedStateRun', side_effect=ReachedCollector) as collector:
                with self.assertRaises(ReachedCollector):
                    main()
                self.assertEqual(Path(collector.call_args.args[0].out).name, f'attempt-{limit:02d}')

                collector.reset_mock()
                (cohort / f'attempt-{limit:02d}').mkdir()
                with self.assertRaisesRegex(RuntimeError, f'reached {limit} attempts'):
                    main()
                collector.assert_not_called()

    def test_rejects_nine(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as raised:
            parse_args([*ARGS, '--max-attempts', '9'])
        self.assertEqual(raised.exception.code, 2)


if __name__ == '__main__':
    unittest.main()
