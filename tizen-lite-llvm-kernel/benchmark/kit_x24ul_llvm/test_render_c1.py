import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from render import Export


class C1Export(unittest.TestCase):
    def test_memmetric_uses_adjacent_mem_and_default_vd_only(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            source = root/'source'
            source.mkdir()
            vd = 'TOTAL: CODE DATA RSS PSS USS GEMRSS GPU SWAP\n10 20 30 1,440 50 60 70 80\n'
            mem = 'MemAvailable: 700 kB\nFilename Type Size Used Priority\n'
            receipts = {
                'B600-vd': vd, 'B600-mem': mem + '1 2 3072 0 4 5 6 7 8 9 10\n',
                'B600-zram': 'zram0\t1 2 65536 0 4 5 6 7 8\n',
                'C600-zram-after-smaps': 'zram0\t1 2 49152 0 4 5 6 7 8\n',
                'B620-verbose': vd, 'B620-mem': mem,
                'B660-vd': vd, 'B660-mem': mem,
                'B720-mem': mem + '1 2 1536 0 4 5 6 7 8\n',
                'B840-vd': vd, 'B840-mem': mem + '1 2 1536 0 4 5 6 7 8\n',
            }
            for name, content in receipts.items():
                (source/f'{name}.txt').write_text(content)
            dest = root/'csv'
            Export(source, dest).memmetric()
            self.assertEqual((dest/'memmetric.csv').read_text(),
                             'sample,vd_pss_total_kib,zram_mem_used_total_kib,primary_kib,memavailable_kib\n'
                             'B600,1440,3,1443,700\n'
                             'B660,1440,NA,NA,700\n'
                             'B720,NA,1.5,NA,700\n'
                             'B840,1440,1.5,1441.5,700\n')

    def test_exports_c1_tables_and_preserves_existing_memory_columns(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            source, target = root/'source', root/'csv'
            source.mkdir()
            fixtures = {
                'A-HDMI1-before-C-clock': 'boot_id=boot\nuptime_s=145.12\n',
                'B600-clock': '595.25 1\n600.40 2\n',
                'B600-mem': 'MemTotal: 1024 kB\nMemAvailable: 512 kB\n1 2 3\n',
                'B600-vmstat': 'uptime_s=622.1\nnr_free_pages 100\npgfault 50\nexit_code=0\n',
                'B660-vmstat': 'uptime_s=661.5\nnr_free_pages 90\npgfault 73\npgmajfault 8\nexit_code=0\n',
                'B720-vmstat': 'pgfault 120\nexit_code=1\n',
                'B780-vmstat': 'pgfault 140\nexit_code=0\n',
                'B600-zram': ('uptime_s=622.2\nzram0\t10 11 120 13 140 15 16 17 18 19 20\n'
                              'unverified: zram1 mm_stat unavailable\nexit_code=0\n'),
                'E-post-zram': 'uptime_s=1410.1\nzram1\t0 0 4096 0 8192 0 0 0 0\nexit_code=0\n',
                'B600-lsmod': 'reference=B-modules.txt\n',
                'B-modules': 'Module Size Used by\nzram 65536 0\nlib 2048 2 a,b\n',
                'B660-lsmod': 'Module Size Used by\nzram 65536 1 use\nexit_code=0\n',
                'B720-lsmod': 'Module Size Used by\nhidden 65536 1 use\nexit_code=1\n',
            }
            for label, contents in fixtures.items():
                (source/f'{label}.txt').write_text(contents)
            exporter = Export(source, target)
            exporter.meminfo('AB')
            original = (target/'memory.csv').read_text()
            exporter.c1('BE')
            exporter.meminfo('AB')
            self.assertEqual((target/'memory.csv').read_text(), original)
            self.assertEqual(original, 'sample,uptime_s,MemTotal_KiB,MemAvailable_KiB,Slab_KiB,'
                             'SReclaimable_KiB,SUnreclaim_KiB,KernelStack_KiB,PageTables_KiB,'
                             'VmallocUsed_KiB,SwapTotal_KiB,SwapFree_KiB,zram_orig_B,zram_compr_B,zram_mem_B\n'
                             'B600,600.4,1024,512,NA,NA,NA,NA,NA,NA,NA,NA,1,2,3\n')

            def rows(filename):
                with (target/filename).open() as receipt:
                    return list(csv.DictReader(receipt))

            deltas = rows('vmstat-deltas.csv')
            self.assertEqual([(row['field'], row['delta']) for row in deltas],
                             [('nr_free_pages', '-10'), ('pgfault', '23')])
            self.assertEqual({(row['from_uptime_s'], row['to_uptime_s']) for row in deltas},
                             {('622.1', '661.5')})
            devices = rows('zram-mm-stat.csv')
            self.assertEqual([(row['sample'], row['device'], row['mem_used_total_B'], row['extra_fields'])
                              for row in devices], [('B600', 'zram0', '120', '19 20'), ('E-post', 'zram1', '4096', '')])
            modules = rows('lsmod.csv')
            self.assertEqual([(row['sample'], row['module'], row['size_B'], row['used_by'], row['receipt'])
                              for row in modules], [('B600', 'zram', '65536', '', 'B-modules.txt'),
                                                  ('B600', 'lib', '2048', 'a,b', 'B-modules.txt'),
                                                  ('B660', 'zram', '65536', 'use', 'B660-lsmod.txt')])


if __name__ == '__main__':
    unittest.main()
