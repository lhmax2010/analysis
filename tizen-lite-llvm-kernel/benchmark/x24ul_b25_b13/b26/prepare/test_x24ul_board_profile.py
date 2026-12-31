import unittest
from types import SimpleNamespace
from unittest.mock import patch

import collect_u11
from x24ul_board_profile import install


class Board26ProfileTest(unittest.TestCase):
    def setUp(self):
        self.collector = collect_u11.u7
        self.run_type = self.collector.FixedStateRun
        self.run = object.__new__(self.run_type)
        self.run.args = SimpleNamespace(serial='192.168.108.26:26101', board='26')

    def test_x24ul_does_not_require_kantsu2e_memtotal(self):
        detail = 'model: X24UL MT5873\nMemTotal:        1101936 kB\n'
        with self.assertRaisesRegex(RuntimeError, 'Board model or MemTotal changed'):
            self.run_type.validate_board(self.run, detail)

        with patch.object(self.run_type, 'validate_board', wraps=self.run_type.validate_board) as original:
            install(self.collector)
            self.run_type.validate_board(self.run, detail)
            self.assertFalse(self.run.kantsu2e)
            original.assert_not_called()

    def test_x24ul_requires_memtotal(self):
        with patch.object(self.run_type, 'validate_board', self.run_type.validate_board):
            install(self.collector)
            for detail in ('model: X24UL MT5873\n', 'MemTotal: 0 kB\n'):
                with self.subTest(detail=detail):
                    with self.assertRaisesRegex(RuntimeError, 'platform MemTotal unavailable'):
                        self.run_type.validate_board(self.run, detail)

    def test_other_serial_retains_original_validation(self):
        self.run.args.serial = '192.168.108.100:26101'
        with patch.object(self.run_type, 'validate_board', autospec=True) as original:
            install(self.collector)
            self.run_type.validate_board(self.run, 'original detail')
            original.assert_called_once_with(self.run, 'original detail')


if __name__ == '__main__':
    unittest.main()
