import contextlib
import io
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from collect_u11 import parse_args
from fixed_state import B3_EXCLUSION, EXE_SCAN, NETFLIX_EXE, Executables, evaluate_p2
from test_fixed_state import snapshot, stat


def endpoint(uptime, *rows):
    return snapshot(uptime, *rows, 'EXE_SCAN|yes')


def executable(pid, path=NETFLIX_EXE):
    return f'EXE|{pid}|100|{path}'


class NetflixP2(unittest.TestCase):
    def endpoints(self, name='GIBBON_MAIN', before=None, after=None, extra_before=(), extra_after=()):
        before = before or executable(31)
        after = after or executable(31)
        first = endpoint(540, stat(31, name), before, *extra_before)
        last = endpoint(600, stat(31, name, 660), after, *extra_after)
        return first, last

    def test_option_off_keeps_failure_and_records_netflix_by_executable(self):
        first, last = self.endpoints()
        okay, receipt = evaluate_p2(first, last, 'boot')
        self.assertFalse(okay)
        self.assertIn('over 10%: 31 GIBBON_MAIN 11.000%', receipt)
        self.assertIn('netflix-app | t0=present | t1=present | 11.000%', receipt)
        self.assertNotIn(B3_EXCLUSION, receipt)

    def test_only_netflix_above_cap_is_exempted_and_threads_are_recorded(self):
        before = ('THREAD|31|' + stat(32, 'gibbon worker', 10)[5:], 'NETFLIX_CLOCK|31|541')
        after = ('THREAD|31|' + stat(32, 'gibbon worker', 130)[5:], 'NETFLIX_CLOCK|31|601')
        first, last = self.endpoints(extra_before=before, extra_after=after)
        okay, receipt = evaluate_p2(first, last, 'boot', p2_exempt='netflix-app')
        self.assertTrue(okay)
        self.assertIn(f'31 | GIBBON_MAIN | 11.000 | {B3_EXCLUSION}', receipt)
        self.assertIn('Thread | 31 | 32 | gibbon worker | 2.000%', receipt)

    def test_netflix_and_another_high_process_both_fail(self):
        first, last = self.endpoints(
            extra_before=(stat(42, 'worker'), executable(42, '/usr/bin/worker')),
            extra_after=(stat(42, 'worker', 800), executable(42, '/usr/bin/worker')))
        okay, receipt = evaluate_p2(first, last, 'boot', p2_exempt='netflix-app')
        self.assertFalse(okay)
        self.assertIn('over 10%: 42 worker 13.333%', receipt)
        self.assertNotIn(B3_EXCLUSION, receipt)

    def test_comm_name_cannot_override_other_executable(self):
        first, last = self.endpoints('netflix-app', executable(31, '/usr/bin/other'),
                                     executable(31, '/usr/bin/other'))
        okay, receipt = evaluate_p2(first, last, 'boot', p2_exempt='netflix-app')
        self.assertFalse(okay)
        self.assertIn('31 t1 exe: /usr/bin/other', receipt)
        self.assertNotIn(B3_EXCLUSION, receipt)

    def test_unreadable_exe_at_either_endpoint_fails_with_reason(self):
        error = 'EXE_ERROR|31|100|permission denied'
        for endpoint_name in ('t0', 't1'):
            with self.subTest(endpoint=endpoint_name):
                first, last = self.endpoints(before=error if endpoint_name == 't0' else None,
                                             after=error if endpoint_name == 't1' else None)
                okay, receipt = evaluate_p2(first, last, 'boot', p2_exempt='netflix-app')
                self.assertFalse(okay)
                self.assertIn(f'31 {endpoint_name} exe unreadable: permission denied', receipt)

    def test_cli_accepts_only_the_requested_value(self):
        base = ['--serial', '192.168.108.13:26101', '--expected-build', 'test']
        self.assertIsNone(parse_args(base).p2_exempt)
        self.assertEqual(parse_args(base + ['--p2-exempt', 'netflix-app']).p2_exempt, 'netflix-app')
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            parse_args(base + ['--p2-exempt', 'GIBBON_MAIN'])

    def test_shell_records_executable_and_threads_in_same_snapshot(self):
        with TemporaryDirectory() as directory:
            proc = Path(directory)
            (proc/'31/task/32').mkdir(parents=True)
            (proc/'31/stat').write_text(stat(31, 'GIBBON_MAIN')[5:] + '\n')
            (proc/'31/exe').symlink_to(NETFLIX_EXE)
            (proc/'31/task/32/stat').write_text(stat(32, 'gibbon worker', 10)[5:] + '\n')
            (proc/'uptime').write_text('540.2 0\n')
            source = EXE_SCAN.replace('/proc/', directory + '/') + '\nscan_executables p2\n'
            raw = subprocess.check_output(['sh', '-c', source], text=True)
        sample = Executables(raw)
        self.assertTrue(sample.captured)
        self.assertEqual(sample.paths[(31, 100)], NETFLIX_EXE)
        self.assertEqual(sample.threads[31][(32, 100)].comm, 'gibbon worker')
        self.assertEqual(sample.clocks[31], 540.2)


if __name__ == '__main__':
    unittest.main()
