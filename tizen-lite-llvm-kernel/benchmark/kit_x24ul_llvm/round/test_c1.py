"""Offline tests for Update 11 optional receipts."""

import gzip
import hashlib
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, call, patch

import c1
import collect_u11
from r1 import Run


class OptionalReceipts(unittest.TestCase):
    def test_zram_after_verified_smaps_write_with_optional_failure(self):
        smaps = gzip.compress(b'Pss: 32 kB\n', mtime=0)
        digest = hashlib.sha256(smaps).hexdigest()
        for failed in (False, True):
            with self.subTest(failed=failed), TemporaryDirectory() as directory:
                run = Mock(out=Path(directory))
                steps = Mock()
                run.capture = steps.capture
                run.save = steps.save
                local_file = run.out/'C600-smaps.gz'

                def pull(argv, seconds):
                    steps.pull(seconds)
                    self.assertEqual(argv[-1], str(local_file))
                    local_file.write_bytes(smaps)

                def zram(command, seconds):
                    steps.zram(seconds)
                    self.assertEqual(local_file.read_bytes(), smaps)
                    self.assertIn('/sys/block/zram*', command)
                    if failed:
                        raise subprocess.TimeoutExpired('mm_stat', seconds)
                    return 'uptime_s=606.15\nzram0\t1 2 3072 4 5 6 7 8 9\nexit_code=0\n'

                with patch('r1.local', side_effect=pull), patch('r1.sh',
                        side_effect=['', digest, '']), patch('c1.sh', side_effect=zram):
                    Run.full(run, after_write=lambda: c1.after_smaps(run))

                self.assertEqual([entry[0] for entry in steps.mock_calls],
                                 ['capture', 'pull', 'zram', 'save', 'save', 'capture'])
                name, data = run.save.call_args_list[0].args
                self.assertEqual(name, 'C600-zram-after-smaps')
                self.assertIn('exit_code=unverified' if failed else 'zram0\t1 2 3072', data)
                self.assertEqual(run.save.call_args_list[1].args[0], 'C600-info')
                run.issue.assert_not_called()

    def idle_calls(self, c1_enabled):
        run = Mock()
        run.state.return_value = ('boot', 608, '')
        with patch('r1.timing', return_value='unchanged D summary'), patch(
            'c1.sh', side_effect=subprocess.TimeoutExpired('optional read', 3)
        ):
            Run.idle(run, after_b_sample=(lambda label: c1.b_sample(run, label)) if c1_enabled else None)
        run.issue.assert_not_called()
        return run.mock_calls

    def test_b_additions_follow_legacy_sample_and_verbose_steps_even_on_failure(self):
        originals = self.idle_calls(False)
        with_c1 = self.idle_calls(True)
        optional = {'-vmstat', '-zram', '-lsmod'}

        def is_optional(record):
            return record[0] == 'save' and any(record.args[0].endswith(suffix) for suffix in optional)

        self.assertEqual([record for record in with_c1 if not is_optional(record)], originals)
        slots = ('B600', 'B660', 'B720', 'B780', 'B840')
        self.assertEqual([record.args[0] for record in with_c1 if is_optional(record)],
                         [label + suffix for label in slots for suffix in ('-vmstat', '-zram', '-lsmod')])
        for label in slots:
            index = next(i for i, record in enumerate(with_c1)
                         if is_optional(record) and record.args[0] == label + '-vmstat')
            self.assertLess(with_c1.index(call.snapshot(label, 'default')), index)
            self.assertTrue(any(record[0] == 'capture' and record.args[0] == label + '-vm'
                                for record in with_c1[:index]))
        b600_ref = with_c1.index(call.save('B600-lsmod', 'reference=B-modules.txt\n'))
        self.assertLess(with_c1.index(call.capture('B-slab', 'cat /proc/slabinfo')), b600_ref)
        self.assertLess(b600_ref, with_c1.index(call.drop(620, 'B620')))
        self.assertIn(call.save('D-summary', 'unchanged D summary'), with_c1)

    def test_nonzero_and_timeout_systemd_analyze_are_supplemental(self):
        for status in (7, 124, 127):
            with self.subTest(status=status), TemporaryDirectory() as directory:
                stub = Path(directory) / 'timeout'
                stub.write_text('#!/bin/sh\nprintf "%s\\n" "Bootup is not yet finished"\n'
                                f'printf "%s\\n" "diagnostic stderr" >&2\nexit {status}\n')
                stub.chmod(0o700)

                def shell(command, timeout):
                    self.assertTrue(command.startswith('timeout 10 systemd-analyze\n'))
                    env = {**os.environ, 'PATH': f'{directory}:/usr/bin:/bin'}
                    return subprocess.check_output(['sh', '-c', command], text=True, env=env,
                                                   stderr=subprocess.STDOUT, timeout=timeout)

                run = Mock()
                with patch('c1.sh', side_effect=shell):
                    c1.systemd_analyze(run)
                run.save.assert_called_once_with('D-systemd-analyze',
                                                 f'Bootup is not yet finished\ndiagnostic stderr\n\nexit_code={status}\n')
                run.issue.assert_not_called()

    def test_kernel_memory_prefers_dmesg_and_falls_back_to_named_log(self):
        with TemporaryDirectory() as directory:
            run = Mock(out=Path(directory))
            receipt = run.out / 'A-early-kernel.txt'
            receipt.write_text('15.0 4.0\n[    0.100] Memory: 20K/24K available\n')
            with patch('c1.sh') as shell:
                c1.memory_line(run)
            shell.assert_not_called()
            run.save.assert_called_once_with('A-kernel-memory-line',
                                             'source=dmesg (A-early-kernel.txt)\n'
                                             '[    0.100] Memory: 20K/24K available\n')

            log = run.out / 'boot.log'
            receipt.write_text('Memory_line_absent\n')

            def shell(command, timeout):
                self.assertIn("grep -rH -m1 'Memory:' /var/log", command)
                return subprocess.check_output(['sh', '-c', command.replace('/var/log', directory)],
                                               text=True, timeout=timeout)

            log.write_text('no memory record\n')
            run.save.reset_mock()
            with patch('c1.sh', side_effect=shell):
                c1.memory_line(run)
            run.save.assert_called_once_with('A-kernel-memory-line', 'unverified\n\nexit_code=0\n')

            log.write_text('[0.1] Memory: 20K/24K available\n')
            run.save.reset_mock()
            with patch('c1.sh', side_effect=shell):
                c1.memory_line(run)
            run.save.assert_called_once_with('A-kernel-memory-line',
                                             f'{log}:[0.1] Memory: 20K/24K available\n\nexit_code=0\n')

    def test_e_and_d_c1_errors_do_not_flag_successful_measurement(self):
        with TemporaryDirectory() as directory:
            run = Mock(out=Path(directory), issues=[])
            run.state.return_value = ('boot', 1000, '')
            observed = []

            def benchmark(_run, *, before_first, after_last):
                before_first()
                observed.append('benchmark')
                after_last()

            with patch('collect_u11.p1', return_value=True), patch('collect_u11.p2', return_value=(True, 0)), \
                    patch('collect_u11.select_hdmi1'), patch('collect_u11.netflix_presence'), \
                    patch('collect_u11.netflix_e_endpoint',
                          side_effect=lambda _run, endpoint: observed.append(endpoint)), \
                    patch('collect_u11.g', side_effect=lambda _run: observed.append('G')), \
                    patch('collect_u11.run_bench', side_effect=benchmark), \
                    patch('c1.sh', side_effect=OSError('unreadable')):
                collect_u11.measure(run)
            self.assertEqual(observed, ['t0', 'benchmark', 't1', 'G'])
            run.issue.assert_not_called()
            labels = [entry.args[0] for entry in run.save.call_args_list]
            self.assertEqual([label for label in labels if label.startswith(('E-pre-', 'E-post-'))],
                             ['E-pre-vmstat', 'E-pre-zram', 'E-post-vmstat', 'E-post-zram'])
            self.assertIn('D-systemd-analyze', labels)
            self.assertIn('F-status', labels)


if __name__ == '__main__':
    unittest.main()
