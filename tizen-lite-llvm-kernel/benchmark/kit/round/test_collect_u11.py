import re
from pathlib import Path
import struct
import subprocess
import tempfile
from types import SimpleNamespace
import unittest

from collect_u11 import bms_rate, check_system_ram, event_bytes, hdmi_command, hdmi_plan
from r1 import Run
from test_fixed_state import stat


class Update11(unittest.TestCase):
    def test_kantsu2e_memtotal_by_kernel(self):
        product = 'KantSU2e\nMemTotal:        807608 kB\n'
        llvm = product.replace('807608', '807924')
        legacy = SimpleNamespace(args=SimpleNamespace())
        r3b = SimpleNamespace(args=SimpleNamespace(expected_memtotal=807924))
        Run.validate_board(legacy, product)
        Run.validate_board(r3b, llvm)
        for run, incorrect in ((legacy, llvm), (r3b, product), (r3b, llvm.replace('KantSU2e', 'X24UL'))):
            with self.assertRaisesRegex(RuntimeError, 'MemTotal gate failed'):
                Run.validate_board(run, incorrect)

    def test_first_boot_compares_only_system_ram(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            baseline = out / 'r3.txt'
            baseline.write_text('03000000-35913fff : System RAM\n03000000-0384e000 : Kernel code\n')
            current = out / 'A-iomem.txt'
            current.write_text('03000000-35913fff : System RAM\n03000000-03801000 : Kernel code\n')
            run = SimpleNamespace(out=out, save=lambda key, text: (out / (key + '.txt')).write_text(text))
            check_system_ram(run, baseline)
            current.write_text('03000000-35912fff : System RAM\n')
            with self.assertRaisesRegex(RuntimeError, 'System RAM gate failed'):
                check_system_ram(run, baseline)

    def test_derives_ir_device_from_bitmap(self):
        keymap = '    371 XF86DiscretHDMI1 1009007b 0\n384 XF86DiscretSourceTV 10090088 0\n'
        mask = '800' + ' 0' * 11
        devs = ('/sys/class/input/event10 other KEY=' + mask + '\n'
                '/sys/class/input/event3 wt61p807 rc device KEY=' + mask + '\n'
                '/sys/class/input/event1 panel KEY=0\n')
        code, event, name, receipt = hdmi_plan(keymap, devs)
        self.assertEqual((code, event, name), (363, 'event3', 'wt61p807 rc device'))
        self.assertIn('word[11]=0x00000800 mask=0x00000800 supported=True', receipt)
        with self.assertRaisesRegex(ValueError, 'unique'):
            hdmi_plan(keymap, devs.replace('wt61p807 rc device', 'other'))

    def test_input_records_match_32_bit_layout_and_guard(self):
        encoded = [bytes(int(x, 8) for x in re.findall(r'\\([0-7]{3})', event_bytes(363, value)))
                   for value in (1, 0)]
        for value, data in zip((1, 0), encoded):
            self.assertEqual(len(data), 32)
            self.assertEqual(struct.unpack('<IIHHi', data[:16]), (0, 0, 1, 363, value))
            self.assertEqual(data[16:], bytes(16))
        shell = hdmi_command('expected-boot', 363, 'event3', "owner's IR")
        subprocess.run(['sh', '-n'], input=shell, text=True, check=True)
        self.assertIn('up < 200', shell)
        self.assertEqual(shell.count(' > /dev/input/event3'), 2)
        self.assertIn('sleep 0.2', shell)

    def test_a_bms_uses_board_clock_and_same_boot(self):
        a = 'BOOT|same\nUPTIME|130.00 0\nHZ|250\n' + stat(500, 'bms-service', cpu=60)
        z = 'BOOT|same\nUPTIME|140.20 0\nHZ|250\n' + stat(500, 'bms-service', cpu=62)
        self.assertIn('bms-service=0.078%', bms_rate(a, z, 'same'))
        with self.assertRaisesRegex(ValueError, 'changed boot'):
            bms_rate(a, z.replace('BOOT|same', 'BOOT|other'), 'same')
        with self.assertRaisesRegex(ValueError, 'clocks'):
            bms_rate(a, z.replace('140.20', '138.00'), 'same')


if __name__ == '__main__':
    unittest.main()
