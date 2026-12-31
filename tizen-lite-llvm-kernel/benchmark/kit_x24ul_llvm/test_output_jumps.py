"""Check X24UL OUTPUT isolation against saved rule formats without SDB."""
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import update2 as u


POLICY = '-P OUTPUT ACCEPT'
ALLOW = '-A OUTPUT -d 192.168.107.11/32 -o eth0 -p tcp -m tcp --sport 26101 -j ACCEPT'
DROP = '-A OUTPUT ' + u.DROP
DROP6 = '-A OUTPUT ' + u.DROP6
DPM = tuple('-A OUTPUT -j ' + name for name in u.DPM_CHAINS)
OTHER = '-A OUTPUT -j OTHER'


def snapshot(*rules):
    return '\n'.join((POLICY, *rules)) + '\n'


class OutputJumpTests(unittest.TestCase):
    def setUp(self):
        self.boot = Mock()
        self.boot.args = SimpleNamespace(workstation='192.168.107.11')
        self.boot.save.side_effect = lambda _name, output: output
        self.fw = u.Isolation(self.boot, u.DPM_CHAINS)
        self.fw.label = 'A-fw'
        self.fw.tools = [u.IP4, u.IP6]
        self.fw.before = {u.IP4: snapshot(), u.IP6: snapshot()}
        self.fw.added = [(u.IP4, u.allow_rule('192.168.107.11')), (u.IP4, u.DROP), (u.IP6, u.DROP6)]

    def check_restore(self, restored4, restored6, *, pre4=None):
        active4 = pre4 if pre4 is not None else snapshot(ALLOW, DROP, *DPM)
        active6 = snapshot(DROP6, *DPM)
        with patch('update2.sh') as sh:
            def reply(cmd):
                if ' -D OUTPUT ' in cmd:
                    return ''
                if cmd.startswith('if test -x'):
                    return 'audit\n'
                ipv4 = cmd.startswith(u.IP4)
                if self.fw.added:
                    chain = active4 if ipv4 else active6
                else:
                    chain = restored4 if ipv4 else restored6
                return chain + 'Chain OUTPUT (policy ACCEPT)\n' if '; ' in cmd else chain

            sh.side_effect = reply
            self.fw.restore()
        return [call.args[0] for call in sh.call_args_list]

    def test_only_exact_dpm_differences_are_review_only(self):
        original6 = snapshot(*DPM)
        self.fw.before[u.IP6] = original6
        commands = self.check_restore(snapshot(*DPM), original6)
        self.boot.issue.assert_called_once_with(u.DPM_CHANGE)
        saves = {call.args[0]: call.args[1] for call in self.boot.save.call_args_list}
        self.assertIn('+-A OUTPUT -j DPM-ALLOW', saves['A-fw-restored-dpm'])
        self.assertIn('A-fw-pre-restore', saves)
        for tool in (u.IP4, u.IP6):
            for name in u.DPM_CHAINS:
                self.assertIn(f'{tool} -S {name}', saves['A-fw-restored-dpm-chains'])
        deletes = [cmd for cmd in commands if ' -D OUTPUT ' in cmd]
        self.assertEqual(deletes, [f'{u.IP6} -D OUTPUT {u.DROP6}', f'{u.IP4} -D OUTPUT {u.DROP}',
                                   f'{u.IP4} -D OUTPUT {u.allow_rule("192.168.107.11")}'])

    def test_dpm_before_or_between_owned_rules_is_blocking(self):
        for bad in (snapshot(*DPM, ALLOW, DROP), snapshot(ALLOW, *DPM, DROP)):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, 'precedes or splits'):
                self.fw.validate_active(u.IP4, bad)
        with self.assertRaisesRegex(ValueError, 'precedes or splits'):
            self.fw.validate_active(u.IP6, snapshot(*DPM, DROP6))

    def test_order_checks_apply_to_all_active_receipts(self):
        for label in ('guard', 'isolated', 'after-ping', 'pre-restore', 'G'):
            with self.subTest(label=label), patch('update2.sh') as sh:
                sh.side_effect = lambda cmd: (
                    'audit\n' if cmd.startswith('if test -x')
                    else (snapshot(ALLOW, *DPM, DROP) if cmd.startswith(u.IP4)
                          else snapshot(DROP6, *DPM)) + 'Chain OUTPUT (policy ACCEPT)\n'
                )
                with self.assertRaisesRegex(ValueError, 'precedes or splits'):
                    self.fw.record(label)

    def test_guard_audits_both_ip_versions_even_when_ipv6_is_absent(self):
        self.fw.tools = [u.IP4]
        self.fw.added = self.fw.added[:1]
        with patch('update2.sh') as sh:
            sh.side_effect = [snapshot(ALLOW, *DPM) + 'Chain OUTPUT (policy ACCEPT)\n',
                              'allow\n', 'deny\n', '/sbin/ip6tables unavailable\n',
                              '/sbin/ip6tables unavailable\n']
            self.fw.record('guard')
        name, audit = self.boot.save.call_args.args
        self.assertEqual(name, 'A-fw-guard-dpm-chains')
        for tool in (u.IP4, u.IP6):
            for chain in u.DPM_CHAINS:
                self.assertIn(f'{tool} -S {chain}', audit)
        self.assertIn('/sbin/ip6tables unavailable', audit)

    def test_dpm_out_of_order_at_restore_is_recorded_and_cleanup_proceeds(self):
        commands = self.check_restore(snapshot(), snapshot(), pre4=snapshot(ALLOW, *DPM, DROP))
        issues = [call.args[0] for call in self.boot.issue.call_args_list]
        self.assertEqual(len(issues), 1)
        self.assertIn('pre-restore OUTPUT check failed', issues[0])
        self.assertEqual(sum(' -D OUTPUT ' in cmd for cmd in commands), 3)

    def test_unrelated_change_is_blocking(self):
        with self.assertRaisesRegex(ValueError, 'unexpected active OUTPUT rules'):
            self.fw.validate_active(u.IP4, snapshot(ALLOW, DROP, *DPM, OTHER))
        self.check_restore(snapshot(*DPM, OTHER), snapshot())
        self.boot.issue.assert_called_once_with('A-fw OUTPUT changed, inspect rules')

    def test_leftover_collector_rule_is_blocking(self):
        self.check_restore(snapshot(DROP, *DPM), snapshot())
        self.boot.issue.assert_called_once_with('A-fw OUTPUT changed, inspect rules')

    def test_option_off_preserves_the_original_behavior(self):
        self.fw.tolerated_jumps = u.Isolation(self.boot).tolerated_jumps
        commands = self.check_restore(snapshot(*DPM), snapshot())
        self.boot.issue.assert_called_once_with('A-fw OUTPUT changed, inspect rules')
        self.assertFalse(any(' -S DPM-' in cmd for cmd in commands))
        self.assertNotIn('A-fw-pre-restore', [c.args[0] for c in self.boot.save.call_args_list])


if __name__ == '__main__':
    unittest.main()
