"""Workstation tests for the v2.1.1-llvm SDB transport."""
import base64
import gzip
from pathlib import Path
import random
import string
import unittest
from unittest.mock import patch

import collect


def legacy(payload):
    return ('printf %s '+base64.b64encode(payload).decode('ascii')
            +' | base64 -d | sh | gzip -1 | base64 -w 0')


def unpack(request):
    fields = request.split()
    body = base64.b64decode(fields[2], validate=True)
    return gzip.decompress(body) if ' | gzip -dc | ' in request else body


def reply(text):
    return base64.b64encode(gzip.compress(text.encode(), mtime=0)).decode('ascii')


class ShellTransport(unittest.TestCase):
    def test_short_request_matches_legacy_at_boundary(self):
        payload = b'X'
        while len(legacy(payload+b'X').encode()) <= 900:
            payload += b'X'
        self.assertEqual(collect.shell_request(payload), legacy(payload))
        self.assertGreater(len(legacy(payload+b'X').encode()), 900)
        self.assertIn(' | gzip -dc | ', collect.shell_request(payload+b'X'))

    def test_compressed_round_trip(self):
        payload = ('printf %s "汉字 %s $HOME \\n"\n'*90).encode()
        request = collect.shell_request(payload)
        self.assertGreater(len(legacy(payload).encode()), 900)
        self.assertLessEqual(len(request.encode()), 900)
        self.assertIn(' | gzip -dc | ', request)
        self.assertEqual(unpack(request), payload)

    def test_short_shell_reply_is_unchanged(self):
        with patch('collect.local', return_value=reply('out\nSTATUS=0\n')) as local:
            self.assertEqual(collect.sh('printf out', 7), 'out')
            local.assert_called_once_with(collect.SDB+['shell', legacy(b'(\nprintf out\n) 2>&1; r=$?; echo; echo STATUS=$r')], 7)

    def exercise_push(self, failure=None):
        cmd = '# '+''.join(random.Random(45).choices(string.ascii_letters+string.digits, k=2500))
        payload = ('(\n'+cmd+'\n) 2>&1; r=$?; echo; echo STATUS=$r').encode()
        self.assertIsNone(collect.shell_request(payload))
        target = collect.PUSH_DIR+'a1b2c3d4'
        remote = target+'/request.sh'
        calls = []
        staged = None

        def local(argv, timeout):
            nonlocal staged
            self.assertEqual(argv[:3], collect.SDB)
            self.assertEqual(timeout, 7)
            if argv[3] == 'push':
                calls.append('push')
                staged = Path(argv[4])
                self.assertEqual(staged.read_bytes(), payload)
                self.assertEqual(argv[5], remote)
                if failure == 'push':
                    raise RuntimeError('push failed')
                return 'pushed'
            request = argv[4]
            self.assertLessEqual(len(request.encode()), 900)
            if request.startswith('sh < '):
                calls.append('execute')
                self.assertEqual(request, 'sh < '+remote+collect.SHELL_REPLY)
                if failure == 'execute':
                    raise RuntimeError('execute failed')
                return reply('out\nSTATUS=0\n')
            script = unpack(request).decode()
            if 'mktemp -d ' in script:
                calls.append('allocate')
                return reply(target+'\nSTATUS=0\n')
            self.assertIn('rm -f -- '+remote+' && rmdir -- '+target, script)
            calls.append('cleanup')
            return reply('\nSTATUS=0\n')

        with patch('collect.local',side_effect=local):
            if failure:
                with self.assertRaisesRegex(RuntimeError, failure+' failed'):
                    collect.sh(cmd, 7)
            else:
                self.assertEqual(collect.sh(cmd, 7), 'out')
        self.assertEqual(calls, ['allocate', 'push', *([] if failure == 'push' else ['execute']), 'cleanup'])
        self.assertFalse(staged.exists())

    def test_push_is_byte_exact_and_cleans_up(self):
        self.exercise_push()

    def test_push_error_cleans_up(self):
        self.exercise_push('push')

    def test_execute_error_cleans_up(self):
        self.exercise_push('execute')


if __name__ == '__main__':
    unittest.main()
