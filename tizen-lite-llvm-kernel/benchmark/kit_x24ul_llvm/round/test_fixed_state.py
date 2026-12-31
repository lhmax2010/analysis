import unittest
from unittest.mock import Mock, patch

from fixed_state import Proc, evaluate_p1, evaluate_p2
from tv_state import is_hdmi1, measure_a, source_value


def stat(pid, comm, cpu=0, start=100, ppid=1, flags=0):
    fields = ['0'] * 22
    fields[0] = 'S'
    fields[1] = str(ppid)
    fields[6] = str(flags)
    fields[11] = str(cpu)
    fields[19] = str(start)
    return f'STAT|{pid} ({comm}) ' + ' '.join(fields)


def snapshot(uptime, *rows, boot='boot', shell=90):
    return '\n'.join([f'BOOT|{boot}', f'UPTIME|{uptime} 0', 'HZ|100',
                      f'CPU|cpu {uptime*100} 0 0 400 0 0 0 0', f'COLLECTOR|{shell}',
                      'PRESSURE|absent', *rows, 'DONE|yes'])


class Checks(unittest.TestCase):
    def test_p1_ps_and_proc_fallback(self):
        self.assertTrue(evaluate_p1('580.0 0\n100\nFAULTS|0\nMETHOD|ps etimes\n200 494 bt-service\n')[0])
        raw = '580.0 0\n100\nFAULTS|0\nMETHOD|/proc stat starttime\n'
        self.assertTrue(evaluate_p1(raw + stat(200, 'bt-service', start=12000))[0])
        self.assertFalse(evaluate_p1(raw + stat(200, 'bt-service', start=12100))[0])
        self.assertFalse(evaluate_p1(raw.replace('FAULTS|0','FAULTS|1') + stat(200, 'bt-service'))[0])
        self.assertFalse(evaluate_p1(raw)[0])

    def test_update_12_preserves_faults_but_passes_on_age(self):
        raw = '580.0 0\n100\nFAULTS|3\nMETHOD|ps etimes\n200 500 bt-service\n'
        result = evaluate_p1(raw, require_fault_free=False)
        self.assertTrue(result[0])
        self.assertEqual(result[3], 3)
        self.assertFalse(evaluate_p1(raw)[0])
        self.assertFalse(evaluate_p1(raw.replace('500 bt-service', '400 bt-service'), require_fault_free=False)[0])
        self.assertTrue(evaluate_p1(raw.replace('FAULTS|3','FAULTS|unavailable'), require_fault_free=False)[0])

    def test_cpu_threshold_kernel_exclusion_and_pid_reuse(self):
        old = snapshot(540, stat(21, 'bms-service', 0), stat(2, 'kworker', 0, flags=0x200000),
                       stat(90, 'sh'), stat(91, 'awk', ppid=90), stat(66, 'old', 1000))
        new = snapshot(600, stat(21, 'bms-service', 600), stat(2, 'kworker', 1100, flags=0x200000),
                       stat(90, 'sh', 1000), stat(91, 'awk', 1100, ppid=90),
                       stat(66, 'primevideo', 400, start=55000))
        passed, report = evaluate_p2(old, new, 'boot')
        self.assertTrue(passed)
        self.assertIn('bms-service | t0=present | t1=present | 10.000%', report)
        self.assertIn('primevideo | t0=absent | t1=present | 6.667%', report)
        bad = new.replace(stat(21,'bms-service',600), stat(21,'bms-service',601))
        self.assertFalse(evaluate_p2(old, bad, 'boot')[0])

    def test_process_with_parentheses_and_unifiedplayer_alias(self):
        old = snapshot(540, stat(31, 'my (worker)', 0), stat(44,'photo-player-ty',0))
        new = snapshot(600, stat(31, 'my (worker)', 50), stat(44,'photo-player-ty',300))
        self.assertIn('UnifiedPlayer.dll | t0=present | t1=present | 5.000%',
                      evaluate_p2(old,new,'boot')[1])
        with self.assertRaisesRegex(ValueError,'boot identity'):
            evaluate_p2(old,new.replace('BOOT|boot','BOOT|new'),'boot')
        with self.assertRaisesRegex(ValueError,'duration'):
            evaluate_p2(old,new.replace('UPTIME|600','UPTIME|610'),'boot')


    def test_a_bms_probe_preserves_boot_and_reports_delta(self):
        run = Mock(boot='test-boot')
        a = 'BOOT|test-boot\nUPTIME|130.00 0\nHZ|100\n' + stat(55, 'bms-service', 30)
        z = 'BOOT|test-boot\nUPTIME|135.00 0\nHZ|100\n' + stat(55, 'bms-service', 80)
        with patch('tv_state.read_state'), patch('tv_state.time.sleep'), patch('tv_state.sh', side_effect=[a, z]):
            measure_a(run, Proc.parse)
        run.save.assert_any_call('A-bms', 't0=130.00 t1=135.00\nbms-service=10.000%\n')
        with patch('tv_state.read_state'), patch('tv_state.time.sleep'), patch('tv_state.sh', side_effect=[a, z.replace('test-boot', 'other')]):
            with self.assertRaisesRegex(ValueError, 'changed boot'):
                measure_a(run, Proc.parse)


    def test_source_gate_requires_successful_current_source_query(self):
        self.assertTrue(is_hdmi1('CURRENT_SOURCE_RC|0\nCURRENT_SOURCE|[memory] memory/eden/source/current_source = String: SOURCE_TYPE_HDMI1\n'))
        self.assertFalse(is_hdmi1('CURRENT_SOURCE_RC|1\nCURRENT_SOURCE|error SOURCE_TYPE_HDMI1'))
        self.assertFalse(is_hdmi1('SOURCE_TYPE_RC|0\nSOURCE_TYPE|SOURCE_TYPE_HDMI1'))
        self.assertEqual(source_value('CURRENT_SOURCE_RC|1\nCURRENT_SOURCE|missing key', 'CURRENT_SOURCE'),
                         'unavailable: missing key')


if __name__ == '__main__':
    unittest.main()
