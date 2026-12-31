"""Host-only tests. All pressure thresholds and process entries are fixtures."""

import os
from pathlib import Path
import signal
import subprocess
from tempfile import TemporaryDirectory
import time
import unittest


KIT = Path(__file__).resolve().parent


class MemholdTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.build = TemporaryDirectory()
        cls.addClassCleanup(cls.build.cleanup)
        cls.out = Path(cls.build.name)
        compiler = os.environ.get('CC', 'cc')
        cls.program = cls.out/'memhold'
        flags = ['-O2', '-Wall', '-Wextra', '-Werror', '-pthread']
        subprocess.run([compiler, *flags, '-DMEMHOLD_TEST', KIT/'memhold.c', '-o', cls.program], check=True)
        unit = cls.out/'unit.c'
        unit.write_text('''
#define main memhold_command
#include "memhold.c"
#undef main
#include <assert.h>

int main(void) {
    const size_t page = 4096;
    const struct config cfg = {.target = 110*MIB, .step = 16*MIB};
    assert(next_step(109*MIB, &cfg, page) == 0);
    assert(next_step(110*MIB, &cfg, page) == 0);
    assert(next_step(110*MIB + 4095, &cfg, page) == 0);
    assert(next_step(110*MIB + 4097, &cfg, page) == page);
    assert(next_step(113*MIB + 1024, &cfg, page) == 3*MIB);
    assert(next_step(127*MIB, &cfg, page) == 16*MIB);
    uint32_t memory[64*4096 / sizeof(uint32_t)];
    uint32_t next[4096 / sizeof(uint32_t)];
    uint32_t seed = UINT32_C(0x7c159e37);
    seed = fill(memory, sizeof(memory), seed);
    fill(next, sizeof(next), seed);
    for (size_t i = 0; i < 64; ++i) {
        assert(memory[1024*i] != 0);
        assert(memcmp(memory + 1024*i, next, page) != 0);
        for (size_t j = 0; j < i; ++j)
            assert(memcmp(memory + 1024*i, memory + 1024*j, page) != 0);
    }
    return 0;
}
''')
        cls.unit = cls.out/'unit'
        subprocess.run([compiler, *flags, '-I', KIT, unit, '-o', cls.unit], check=True)

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.fixture = Path(tmp.name)
        self.proc = self.fixture/'proc'
        (self.proc/'self').mkdir(parents=True)
        (self.proc/'self/oom_score_adj').write_text('0\n')
        (self.proc/'vmstat').write_text('pgmajfault 9\nworkingset_refault_anon 2\n'
                                        'workingset_refault_file 3\npswpin 4\npswpout 5\n')
        zram = self.proc/'sys/block/zram0'
        zram.mkdir(parents=True)
        (zram/'mm_stat').write_text('1 2 4096 4 5 6 7 8 9\n')
        self.heartbeat = self.fixture/'heartbeat'
        self.log = self.fixture/'log'
        self.memory(110*1024)

    def memory(self, kib):
        staging = self.proc/'meminfo.new'
        staging.write_text(f'MemTotal: 1024000 kB\nMemAvailable: {kib} kB\n')
        staging.replace(self.proc/'meminfo')

    def task(self, pid, start, comm, adj):
        directory = self.proc/str(pid)
        directory.mkdir(exist_ok=True)
        fields = ['S'] + ['0']*18 + [str(start)]
        (directory/'stat').write_text(f'{pid} ({comm}) ' + ' '.join(fields) + '\n')
        (directory/'oom_score_adj').write_text(f'{adj}\n')
        return directory

    def log_text(self):
        return self.log.read_text() if self.log.exists() else ''

    def start(self, *args, stall=None):
        self.heartbeat.touch()
        env = dict(os.environ)
        env.pop('MEMHOLD_TEST_FILL_MS', None)
        if stall is not None:
            env['MEMHOLD_TEST_FILL_MS'] = str(stall)
        child = subprocess.Popen([self.program, '--proc-root', self.proc, '--heartbeat', self.heartbeat,
                                  '--log', self.log, '--hold-s', '2', *args],
                                 env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.addCleanup(self.finish, child)
        return child

    @staticmethod
    def finish(child):
        if child.poll() is None:
            child.kill()
        child.wait(timeout=3)

    def wait_log(self, token, child):
        stop = time.monotonic()+4
        while time.monotonic() < stop:
            text = self.log_text()
            if token in text:
                return text
            if child.poll() is not None:
                break
            time.sleep(0.01)
        self.fail(f'{token!r} missing from {self.log_text()}')

    def assert_abort(self, child, expected_code, reason):
        self.assertEqual(child.wait(timeout=4), expected_code)
        self.assertIn(f'code={expected_code} reason={reason}', self.log_text())
        self.assertNotIn('HOLD_END', self.log_text())

    def test_planning_and_distinct_pages(self):
        subprocess.run([self.unit], check=True)

    def test_partial_step_and_constant_hold(self):
        self.memory(113*1024+2)
        child = self.start(stall=250)
        self.wait_log('STEP_START ', child)
        self.memory(110*1024)
        self.wait_log('TARGET ', child)
        self.memory(150*1024)
        self.assertEqual(child.wait(timeout=4), 0)
        log = self.log_text()
        self.assertIn('effective=-1000', log)
        steps = [line for line in log.splitlines() if line.startswith('STEP_END ')]
        self.assertEqual(len(steps), 1)
        self.assertIn('allocated_bytes=3145728', steps[0])
        self.assertRegex(log, r'HOLD_END .+ allocated_bytes=3145728')
        self.assertRegex(log, r'RELEASED .+ allocated_bytes=0')

    def test_floor_abort_before_allocating_with_forced_threshold(self):
        child = self.start('--abort-below-mb', '2000')
        self.assert_abort(child, 10, 'MemAvailable_below_floor')
        self.assertNotIn('STEP_START ', self.log_text())

    def test_floor_abort_during_hold(self):
        child = self.start()
        self.wait_log('TARGET ', child)
        self.memory(89*1024)
        self.assert_abort(child, 10, 'MemAvailable_below_floor')

    def test_deadline_while_worker_is_still_filling(self):
        self.memory(120*1024)
        child = self.start('--step-mb', '1', '--step-timeout-s', '1', stall=5000)
        self.assert_abort(child, 11, 'step_timeout')
        self.assertNotIn('STEP_END ', self.log_text())

    def test_heartbeat_stops_hold(self):
        child = self.start('--hold-s', '5', '--heartbeat-timeout-s', '1')
        self.wait_log('TARGET ', child)
        self.heartbeat.touch()
        time.sleep(0.6)
        self.heartbeat.touch()
        time.sleep(0.6)
        self.assertIsNone(child.poll())
        self.assert_abort(child, 12, 'heartbeat_timeout')

    def test_missing_heartbeat_fails_safe(self):
        self.heartbeat.touch()
        os.utime(self.heartbeat, (1, 1))
        with self.log.open('w') as log:
            child = subprocess.run([self.program, '--proc-root', self.proc, '--heartbeat', self.heartbeat,
                                    '--log', self.fixture/'stale-log'], stdout=log,
                                   stderr=subprocess.STDOUT, timeout=3)
        self.assertEqual(child.returncode, 12)
        self.assertIn('reason=heartbeat_timeout', (self.fixture/'stale-log').read_text())

    def test_term_releases(self):
        child = self.start()
        self.wait_log('TARGET ', child)
        child.send_signal(signal.SIGTERM)
        self.assert_abort(child, 13, 'SIGTERM')

    def test_interrupt_releases(self):
        child = self.start()
        self.wait_log('TARGET ', child)
        child.send_signal(signal.SIGINT)
        self.assert_abort(child, 14, 'SIGINT')

    def test_logs_and_process_disappearance_with_pid_reuse(self):
        path = self.task(12, 30, 'example old', 100)
        self.task(13, 31, 'vanishing task', 200)
        child = self.start('--hold-s', '3')
        self.wait_log('comm=vanishing task', child)
        self.task(12, 40, 'example new', 0)
        removed = self.proc/'13'
        for file in removed.iterdir():
            file.unlink()
        removed.rmdir()
        self.assertEqual(child.wait(timeout=5), 0)
        self.assertTrue(path.is_dir())
        log = self.log_text()
        self.assertRegex(log, r'VMSTAT uptime_ms=\d+ pgmajfault=9 workingset_refault_anon=2 '
                              r'workingset_refault_file=3 pswpin=4 pswpout=5')
        self.assertRegex(log, r'ZRAM uptime_ms=\d+ device=zram0 mm_stat=1 2 4096 4 5 6 7 8 9')
        self.assertRegex(log, r'PROCESS_EXIT uptime_ms=\d+ pid=12 starttime=30 oom_score_adj=100 comm=example old')
        self.assertRegex(log, r'PROCESS_EXIT uptime_ms=\d+ pid=13 starttime=31 oom_score_adj=200 comm=vanishing task')
        self.assertRegex(log, r'PROCESS uptime_ms=\d+ pid=12 starttime=40 oom_score_adj=0 comm=example new')
        self.assertGreaterEqual(sum(line.startswith('SAMPLE ') for line in log.splitlines()), 3)


if __name__ == '__main__':
    unittest.main()
