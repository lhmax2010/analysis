"""Exercise the P2 opening allowance without changed CPU or duration criteria."""
import unittest
from unittest.mock import Mock, patch

from collect_u11 import parse_args
from fixed_state import p2


class P2Opening(unittest.TestCase):
    def run_window(self, actual, slack=0, start=540, stage='B', cpu_ok=True):
        run = Mock()
        run.boot = 'boot'
        run.state.return_value = ('boot', 861.25, '')
        raw = f'UPTIME|{actual} 0\n'
        summary = ('PASS' if cpu_ok else 'FAIL')+'\nCPU result\n'
        with patch('fixed_state.sh', side_effect=[raw, raw]), \
                patch('fixed_state.evaluate_p2', return_value=(cpu_ok, summary)) as evaluate, \
                patch('fixed_state.time.monotonic', side_effect=[1.0, 2.0]), \
                patch('fixed_state.time.sleep') as sleep:
            result = p2(run, stage, start, enforce=False, start_slack=slack)
        evaluate.assert_called_once_with(raw, raw, 'boot', None)
        sleep.assert_called_once_with(59.0)
        saved = {call.args[0]:call.args[1] for call in run.save.call_args_list}
        return result[0], saved, run

    def test_b_boundaries(self):
        for point,okay in [(539.99,False),(540,True),(541.51,True),(544.99,True),(545,True),(545.01,False)]:
            with self.subTest(point=point):
                result,saved,run=self.run_window(point,3.5)
                self.assertEqual(result,okay)
                self.assertIn(f'actual_s={point:.2f}',saved['B-P2-opening'])
                run.wait.assert_called_once_with(540)
                run.state.assert_not_called()

    def test_zero_slack_preserves_the_original_b_and_e_behavior(self):
        self.assertTrue(self.run_window(541.5)[0])
        result,saved,run=self.run_window(541.51)
        self.assertFalse(result)
        self.assertNotIn('B-P2-opening',saved)
        self.assertIn('P2 started outside the 540 s slot',saved['B-P2'])
        result,saved,run=self.run_window(999,stage='E',start=None)
        self.assertTrue(result)
        self.assertNotIn('E-P2-opening',saved)
        run.state.assert_not_called()

    def test_e_uses_its_own_target_when_slack_is_selected(self):
        for point,okay in [(866.24,True),(866.26,False)]:
            result,saved,run=self.run_window(point,3.5,start=None,stage='E')
            self.assertEqual(result,okay)
            self.assertIn('target_s=861.25 latest_s=866.25',saved['E-P2-opening'])
            run.state.assert_called_once_with()
            run.wait.assert_not_called()

    def test_slack_does_not_override_cpu_failure(self):
        self.assertFalse(self.run_window(541.51,3.5,cpu_ok=False)[0])

    def test_cli_default_and_explicit_allowance(self):
        args=['--serial','192.168.108.13:26101','--expected-build','image']
        self.assertEqual(parse_args(args).p2_start_slack,0)
        self.assertEqual(parse_args(args+['--p2-start-slack','3.5']).p2_start_slack,3.5)


if __name__=='__main__':
    unittest.main()
