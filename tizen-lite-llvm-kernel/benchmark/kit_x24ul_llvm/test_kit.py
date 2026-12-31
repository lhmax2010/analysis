"""Local checks only. No sdb calls."""
import gzip
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

import collect
import finish
import render


class Tests(unittest.TestCase):
    def test_same_binary_timebase(self):
        s = 'Execution starts, 100000000 runs through Dhrystone\nDhrystones per Second: 1200000.0\n'
        self.assertEqual(render.score('dhry',s,250), {'dhrystones_s':3000000})
        with self.assertRaises(ValueError):
            render.score('dhry',s.replace('100000000','100'),250)

    def test_no_invalid_coremark(self):
        with self.assertRaises(ValueError):
            render.score('coremark','Iterations/Sec : 4500\nERROR!',250)
        self.assertEqual(render.score('coremark','Iterations/Sec : 1.5\nCorrect operation validated',250),
                         {'coremark_iterations_s':1.5})

    def test_other_metrics(self):
        self.assertEqual(render.score('whet','Whetstones: 1110.2 MIPS',250),{'whetstone_mwips':1110.2})
        self.assertEqual(len(render.score('micro','\n'.join(k+'=1.5' for k in render.MICRO),250)),5)

    def test_rollup(self):
        lines = '/proc/2|kthread|-|-|-|-\n/proc/42|app name|33|12|20|2'
        self.assertEqual(list(render.pss_rows(lines)),[(42,'app name',33,12,20,2)])
        cmd = collect.ROLLUP.replace('/proc/[0-9]*','/proc/self')
        txt = subprocess.check_output(cmd,shell=True,text=True)
        self.assertEqual(len(list(render.pss_rows(txt.replace('/proc/self|','/proc/1|')))),1)

    def test_missing_rollup(self):
        with self.assertRaises(ValueError):
            list(render.pss_rows('/proc/1|app|30|-|20|2'))

    def test_vd(self):
        root = Path(__file__).resolve().parents[1]
        p = root/'DRYRUN-20261222.3/raw/C360-verbose.txt.gz'
        start, used, vm, *totals = render.vd_values(gzip.decompress(p.read_bytes()).decode())
        self.assertEqual((start,used,vm,totals[5]),('361.4952',486072,132356,205978))

    def test_counters(self):
        self.assertEqual(finish.counters('NRestarts=1\nId=a.service\n\nId=b.service\nNRestarts=0'),
                         {'a.service':1,'b.service':0})

    def test_firewall_undo(self):
        import update2 as u
        from unittest.mock import Mock
        fw = u.Isolation(Mock())
        fw.added = [(u.IP4,u.ALLOW),(u.IP4,u.DROP),(u.IP6,u.DROP6)]
        with patch('update2.sh') as call:
            fw.restore()
            self.assertEqual([a.args[0] for a in call.call_args_list],
                             [x+' -D OUTPUT '+y for x,y in
                              [(u.IP6,u.DROP6),(u.IP4,u.DROP),(u.IP4,u.ALLOW)]])
        self.assertFalse(fw.added)

    def test_unsupported_isolation(self):
        from unittest.mock import Mock
        b = collect.Boot.__new__(collect.Boot)
        b.isolation_supported = None
        with patch('update2.Isolation') as factory:
            factory.return_value.apply.return_value = False
            b.offline('A')
            b.offline('G')
            self.assertEqual(factory.call_count,1)
        self.assertFalse(b.pinned)

    def test_unexpected_sdb_peer(self):
        import update2 as u
        from unittest.mock import Mock
        fw = u.Isolation(Mock())
        with patch('update2.sh', return_value='other') as call:
            self.assertFalse(fw.apply('A'))
            self.assertFalse(any(' -I ' in x.args[0] for x in call.call_args_list))

    def test_time_receipts(self):
        import update2 as u
        from unittest.mock import mock_open
        root = Path(__file__).resolve().parents[1]/'DRYRUN2-20261222.3'
        text = {k:gzip.decompress((root/'raw'/(k+'.txt.gz')).read_bytes()).decode()
                for k in ['D-manager','D-list','D-units','D-summary']}
        with patch.object(Path,'read_text',lambda path: text[path.stem]), \
                patch.object(Path,'open',mock_open()):
            self.assertEqual(u.timing(root,root), text['D-summary'])


if __name__ == '__main__':
    unittest.main()
