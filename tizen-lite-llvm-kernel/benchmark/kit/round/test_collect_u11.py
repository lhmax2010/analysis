import re
import struct
import subprocess
import unittest

from collect_u11 import bms_rate, event_bytes, hdmi_command, hdmi_plan
from test_fixed_state import stat


class Update11(unittest.TestCase):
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
