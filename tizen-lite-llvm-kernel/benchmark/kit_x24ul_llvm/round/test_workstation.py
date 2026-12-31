import unittest
from types import SimpleNamespace
from unittest.mock import patch

from collect_u11 import parse_args
from r1 import OutputIsolation, peer_pattern
from update2 import (
    DEFAULT_WORKSTATION, IP4, Isolation, accept_counter_pattern, allow_rule,
    preexisting_rule_pattern,
)


class WorkstationTests(unittest.TestCase):
    def test_default(self):
        args = parse_args(['--serial', '192.168.108.13:26101', '--expected-build', 'build'])
        self.assertEqual(str(args.workstation), '192.168.107.10')
        self.assertEqual(DEFAULT_WORKSTATION, '192.168.107.10')

    def patterns(self, configured, candidate):
        guard = f'1 1 1 ACCEPT tcp -- eth0 * 0.0.0.0/0 {candidate} tcp spt:26101'
        return (
            bool(preexisting_rule_pattern(configured).search(f'-d {candidate}/32')),
            bool(accept_counter_pattern(configured).search(guard)),
            bool(peer_pattern('13', configured).search(
                f'192.168.108.13:26101 {candidate}:40000 ESTABLISHED')),
            bool(accept_counter_pattern(configured).search(guard)),
        )

    def test_workstation_tokens(self):
        ip = '192.168.107.11'
        args = parse_args(['--serial', '192.168.108.13:26101', '--expected-build',
                           'build', '--workstation', ip])
        self.assertEqual(str(args.workstation), ip)
        self.assertEqual(allow_rule(ip), '-o eth0 -d 192.168.107.11/32 -p tcp --sport 26101 -j ACCEPT')
        self.assertEqual(self.patterns(ip, ip), (True,) * 4)
        for candidate in ('192.168.107.1', '192.168.107.12', '192.168.107.19',
                          '192.168.107.110', '192.168.107.111', '192.168.107X11'):
            with self.subTest(candidate=candidate):
                self.assertEqual(self.patterns(ip, candidate), (False,) * 4)
        self.assertEqual(self.patterns(DEFAULT_WORKSTATION, '192.168.107.100'), (False,) * 4)

    def test_output_isolation_uses_the_cli_address(self):
        args = parse_args(['--serial', '192.168.108.13:26101', '--expected-build',
                           'build', '--workstation', '192.168.107.11'])
        args.board = '13'
        boot = SimpleNamespace(args=args, save=lambda *a: None, state=lambda: ('id', 100))
        isolation = OutputIsolation(boot)
        responses = ['', '192.168.108.13:26101 192.168.107.11:40000 ESTABLISHED']
        with patch('r1.sh', side_effect=responses), patch.object(isolation, 'chains',
             return_value={IP4: '-P OUTPUT ACCEPT'}), patch.object(isolation, 'record',
             side_effect=['', '1 1 1 ACCEPT tcp 192.168.107.110 tcp spt:26101']), \
             patch.object(isolation, 'insert') as insert, patch.object(isolation, 'restore'), \
             patch.object(boot, 'issue', create=True):
            self.assertFalse(isolation.apply('A'))
            insert.assert_called_once_with(IP4, 1, allow_rule('192.168.107.11'))

    def test_base_isolation_rejects_preexisting_workstation_rule(self):
        boot = SimpleNamespace(args=SimpleNamespace(workstation='192.168.107.11'),
                               save=lambda *a: None, issue=lambda *a: None)
        isolation = Isolation(boot)
        with patch('update2.sh', side_effect=['', '1A6CA8C0:65F5 FFFF0A6BA8C0:1234']), \
             patch.object(isolation, 'chains', return_value={IP4: '-d 192.168.107.11/32'}), \
             patch.object(isolation, 'record'), patch.object(isolation, 'restore'), \
             patch.object(isolation, 'insert') as insert:
            self.assertFalse(isolation.apply('A'))
            insert.assert_not_called()
