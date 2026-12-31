"""Workstation-only raw archive and per-boot CSV export. No board commands."""
import argparse
import csv
from decimal import Decimal
import gzip
import hashlib
from pathlib import Path
import re
from statistics import mean, median

PSS = ['pss_kib','pss_file_kib','pss_anon_kib','swap_kib']
MEM = 'MemTotal MemAvailable Slab SReclaimable SUnreclaim KernelStack PageTables VmallocUsed SwapTotal SwapFree'.split()
MICRO = 'getpid_ns pipe_switch_us fork_exit_wait_us faults_per_s read_MB_per_s'.split()
B_SAMPLES = tuple(f'B{second}' for second in range(600, 841, 60))
ZRAM_FIELDS = ['orig_data_size_B', 'compr_data_size_B', 'mem_used_total_B',
               'mem_limit_B', 'mem_used_max_B', 'same_pages', 'pages_compacted',
               'huge_pages', 'huge_pages_since']


def find(pattern, text):
    m = re.search(pattern, text)
    if not m:
        raise ValueError('missing '+pattern)
    return m.group(1)


def score(name, text, hz):
    if name == 'coremark':
        if 'Correct operation validated' not in text or 'ERROR!' in text:
            raise ValueError('CoreMark invalid')
        return {'coremark_iterations_s': float(find(r'Iterations/Sec\s*:\s*([\d.]+)', text))}
    if name == 'whet':
        val, scale = re.search(r'Whetstones:\s*([\d.]+) ([MK])IPS', text).groups()
        return {'whetstone_mwips': float(val) / (1000 if scale == 'K' else 1)}
    if name == 'dhry':
        if '100000000 runs' not in text:
            raise ValueError('Dhrystone run count')
        raw = float(find(r'Dhrystones per Second:\s*([\d.]+)', text))
        return {'dhrystones_s': raw * hz / 100}
    if name != 'micro':
        raise ValueError(name)
    return {k: float(find(r'(?m)^'+k+r'=([\d.]+)$', text)) for k in MICRO}


def pss_rows(text):
    for line in text.splitlines():
        path, rest = line.split('|', 1)
        name, *values = rest.rsplit('|', 4)
        if values == ['-']*4:
            continue  # Kernel thread, vanished task or unreadable rollup. Never impute zero.
        if len(values) != 4 or not all(v.isdigit() for v in values):
            raise ValueError(line)
        yield int(path.split('/')[-1]), name, *map(int, values)


def vd_totals(text):
    totals = re.search(r'(?m)^\s*TOTAL:([^\n]*)\n([ \d,]+)', text)
    if not totals:
        raise ValueError('vd_memps format')
    keys = totals[1].replace('GPU(DEVICE)','GPU').split()
    nums = [int(x.replace(',','')) for x in totals[2].split()]
    if len(nums) != len(keys) or len(keys) not in (8,11):
        raise ValueError('vd_memps TOTAL')
    return dict(zip(keys, nums))


def vd_values(text):
    def size(field):
        m = re.search(r'(?m)^\s*'+field+r':\s+\d+ MB \(\s*([\d,]+) kB\)', text)
        return int(m[1].replace(',','')) if m else 'NA'
    if size('MemUsed') == 'NA':
        raise ValueError('vd_memps format')
    m = vd_totals(text)
    fields = 'S(CODE) S(DATA) P(CODE) P(DATA) RSS PSS USS GEMRSS GEMPSS GPU SWAP CODE DATA'.split()
    return [find(r'Start_time \[([\d.]+)\]',text), size('MemUsed'),size('VmallocUsed'),
            *[m.get(k,'NA') for k in fields]]


def optional_text(path):
    try:
        text = path.read_text()
    except OSError:
        return ''
    status = re.search(r'(?m)^exit_code=(\S+)\s*\Z', text)
    return '' if status and status[1] != '0' else text


def receipt_uptime(text):
    match = re.search(r'(?m)^uptime_s=([\d.]+)$', text)
    return match[1] if match else ''


class Export:
    def __init__(self, src, dst):
        self.src, self.dst = src, dst
        self.raw = dst/'raw'
        self.raw.mkdir(parents=True, exist_ok=True)

    def read(self, label):
        return (self.src/(label+'.txt')).read_text()

    def table(self, name, header, rows):
        with (self.dst/(name+'.csv')).open('w', newline='') as f:
            writer = csv.writer(f, lineterminator='\n')
            writer.writerow(header)
            writer.writerows(rows)

    def archive(self, blocks):
        for p in sorted(self.src.glob('*.txt')):
            if p.name[0] not in blocks and not p.name.startswith('before'):
                continue
            data = gzip.compress(p.read_bytes(), mtime=0)
            if len(data) >= 1000000:
                raise ValueError(p)
            (self.raw/(p.name+'.gz')).write_bytes(data)
        if 'G' in blocks:
            for name in ('timeline.log','video.start','issues.txt'):
                p = self.src/name
                if p.exists():
                    (self.raw/(name+'.gz')).write_bytes(gzip.compress(p.read_bytes(), mtime=0))
            manifest = []
            for p in sorted(self.src.iterdir()):
                if p.is_file():
                    manifest.append((p.name,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest()))
            self.table('raw-sha256',['local_file','bytes','sha256'], manifest)

    def process(self):
        rows = []
        values = {}
        for t in range(233,594,30):
            sample = list(pss_rows(self.read('C'+str(t)+'-pss')))
            if not sample:
                raise ValueError(t)
            for pid, name, *metrics in sample:
                rows.append([t,pid,name,*metrics])
                values.setdefault((pid,name), []).append(metrics)
        self.table('rollups', ['target_s','pid','comm',*PSS], rows)
        means = [[pid,name,len(samples),*[round(mean(col),2) for col in zip(*samples)]]
                 for (pid,name), samples in values.items()]
        for col in (0,1):
            ranked = sorted(means, key=lambda row: (-row[3+col],row[0]))
            self.table('top20-'+PSS[col], ['pid','comm','observations',*PSS], ranked[:20])

    def bench(self):
        kernel = self.read('A-kernel')
        hz = int(find(r'(?m)^\s*17\s+(\d+)$', kernel))
        if str(hz) not in kernel.splitlines():
            raise ValueError('auxv and getconf disagree')
        metrics = {}
        statuses = []
        for name in ('coremark','dhry','whet','micro'):
            for i in range(1, 6 if name == 'micro' else 4):
                label = 'E-'+name+str(i)
                try:
                    data = self.read(label)
                    result = score(name,data,hz)
                except (FileNotFoundError, ValueError, AttributeError) as error:
                    detail = str(error)
                    if (self.src/(label+'.txt')).exists() and 'Operation not permitted' in data:
                        detail = 'execution denied'
                    statuses.append([name,i,'INVALID',detail])
                    continue
                statuses.append([name,i,'OK',''])
                for k, v in result.items():
                    metrics.setdefault(k, []).append(v)
        self.table('benchmark-status',['binary','trial','status','detail'],statuses)
        if any(row[2] != 'OK' for row in statuses):
            metrics.clear()
        self.table('benchmarks', ['metric','n','min','median','max','r1','r2','r3','r4','r5'],
                   [[k,len(a),min(a),median(a),max(a),*a,*['']*(5-len(a))] for k,a in metrics.items()])

    def meminfo(self, blocks):
        times, rows = [], []
        for path in sorted(self.src.glob('*-clock.txt')):
            label = path.stem.split('-')[0]
            if not re.fullmatch(r'[BCF]\d+', label) or label[0] not in blocks:
                continue
            drop, sample = [float(x.split()[0]) for x in path.read_text().splitlines()]
            target = float(label[1:])
            if label[0] == 'F':
                target = round(target + float(find(r'reference_uptime=([0-9.]+)',self.read('F-start'))), 3)
            times.append([label,target,drop,sample,round(sample-target,3)])
            if label == 'C360':
                continue
            txt = self.read(label+'-mem')
            sizes = dict(re.findall(r'(?m)^(\w+):\s+(\d+) kB',txt))
            zram = txt.splitlines()[-1].split()
            rows.append([label,sample,*[sizes.get(k,'NA') for k in MEM],*zram[:3]])
        times.sort(key=lambda r:r[1])
        rows.sort(key=lambda r:r[1])
        self.table('timing',['sample','target_s','drop_s','post_wait_s','offset_s'], times)
        self.table('memory',['sample','uptime_s',*[k+'_KiB' for k in MEM],
                             'zram_orig_B','zram_compr_B','zram_mem_B'],rows)

    def vd(self, blocks):
        rows = []
        for path in sorted(self.src.glob('*-vd.txt')):
            label = path.stem.split('-')[0]
            if label[0] not in blocks:
                continue
            rows.append([label,'default',*vd_values(path.read_text())])
        for path in sorted(self.src.glob('*-verbose.txt')):
            label = path.stem.split('-')[0]
            if label[0] in blocks:
                rows.append([label,'verbose',*vd_values(path.read_text())])
        self.table('vd_memps',['sample','mode','start_uptime_s','MemUsed_KiB','VmallocUsed_KiB',
                              'SC','SD','PC','PD','RSS','PSS','USS','GEMRSS','GEMPSS','GPU','SWAP','CODE','DATA'],rows)
        vm = []
        if 'B' in blocks:
            for path in sorted(self.src.glob('B*-vm.txt')):
                text = path.read_text()
                vm.append([path.stem.split('-')[0],text.splitlines()[1].split()[0],
                           find(r'VmallocUsedVirt:\s+(\d+) kB',text),find(r'(\d+) kB ModulesUsedVirt',text)])
            self.table('vmalloc',['sample','uptime_s','VmallocUsedVirt_KiB','ModulesUsedVirt_KiB'],vm)

    def memmetric(self):
        rows = []
        for label in B_SAMPLES:
            vd_path = self.src/f'{label}-vd.txt'
            mem_path = self.src/f'{label}-mem.txt'
            if not (vd_path.is_file() or mem_path.is_file()):
                continue
            try:
                pss = vd_totals(optional_text(vd_path)).get('PSS', 'NA')
            except ValueError:
                pss = 'NA'
            mem = optional_text(mem_path)
            available = re.search(r'(?m)^MemAvailable:\s+(\d+) kB$', mem)
            # The legacy -mem read immediately follows vd_memps and appends zram0 mm_stat.
            # Later C1, C600 and E receipts represent different instants.
            lines = mem.splitlines()
            fields = lines[-1].split() if lines else []
            zram = 'NA'
            if len(fields) >= len(ZRAM_FIELDS) and all(field.isdecimal() for field in fields):
                zram = Decimal(fields[2]) / 1024
            primary = pss + zram if pss != 'NA' and zram != 'NA' else 'NA'
            rows.append((label, pss, zram, primary, available[1] if available else 'NA'))
        self.table('memmetric', ['sample', 'vd_pss_total_kib', 'zram_mem_used_total_kib',
                                 'primary_kib', 'memavailable_kib'], rows)

    def kernel(self):
        modules = self.read('B-modules').splitlines()[1:]
        lsmod = sum(int(line.split()[1]) for line in modules if line.strip())
        vm = find(r'(\d+) kB ModulesUsedVirt',self.read('B-vmalloc'))
        self.table('kernel',['lsmod_sum_B','ModulesUsedVirt_KiB'],[[lsmod,vm]])
        slabs = [x.split() for x in self.read('B-slab').splitlines()[2:] if x.strip()]
        rows = [(x[0],int(x[-1].removesuffix('KB')),int(x[1]),int(x[2]),int(x[3])) for x in slabs]
        self.table('slab-top15',['cache','memory_KiB','active','objects','object_B'],
                   sorted(rows,key=lambda x: -x[1])[:15])

    def c1(self, blocks):
        if 'B' in blocks:
            counters = {}
            for label in B_SAMPLES:
                text = optional_text(self.src/f'{label}-vmstat.txt')
                counters[label] = (receipt_uptime(text), {
                    key: int(value)
                    for key, value in re.findall(r'(?m)^(\w+)\s+(-?\d+)$', text)
                })
            deltas = []
            for start, stop in zip(B_SAMPLES, B_SAMPLES[1:]):
                t0, before = counters[start]
                t1, after = counters[stop]
                for key in sorted(before.keys() & after.keys()):
                    deltas.append((start, stop, t0, t1, key, before[key], after[key], after[key]-before[key]))
            self.table('vmstat-deltas', ['from_sample', 'to_sample', 'from_uptime_s', 'to_uptime_s',
                                         'field', 'from_value', 'to_value', 'delta'], deltas)

            modules = []
            for label in B_SAMPLES:
                receipt = f'{label}-lsmod.txt'
                text = optional_text(self.src/receipt)
                if label == 'B600' and (text.strip() == 'reference=B-modules.txt' or
                                        not (self.src/receipt).exists()):
                    receipt = 'B-modules.txt'
                    text = optional_text(self.src/receipt)
                for module, size, used, users in re.findall(
                    r'(?m)^\s*([\w.-]+)[ \t]+(\d+)[ \t]+(\d+)(?:[ \t]+([^\n]*))?$',
                    text,
                ):
                    modules.append((label, module, int(size), int(used), users.strip(), receipt))
            self.table('lsmod', ['sample', 'module', 'size_B', 'use_count', 'used_by', 'receipt'], modules)

        labels = (B_SAMPLES if 'B' in blocks else ()) + (('E-pre', 'E-post') if 'E' in blocks else ())
        if labels:
            devices = []
            for label in labels:
                text = optional_text(self.src/f'{label}-zram.txt')
                uptime = receipt_uptime(text)
                for line in text.splitlines():
                    words = line.split()
                    if not words:
                        continue
                    device, *fields = words
                    if (re.fullmatch(r'zram\d+', device) and len(fields) >= len(ZRAM_FIELDS)
                            and all(re.fullmatch(r'-?\d+', field) for field in fields)):
                        data = fields[:len(ZRAM_FIELDS)]
                        extras = ' '.join(fields[len(ZRAM_FIELDS):])
                        devices.append((label, uptime, device, *data, extras))
            self.table('zram-mm-stat', ['sample', 'uptime_s', 'device', *ZRAM_FIELDS, 'extra_fields'], devices)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('src', type=Path)
    parser.add_argument('dst', type=Path)
    parser.add_argument('--blocks', default='ABCDEFG')
    arg = parser.parse_args()
    x = Export(arg.src,arg.dst)
    x.archive(arg.blocks)
    x.c1(arg.blocks)
    x.meminfo(arg.blocks)
    x.vd(arg.blocks)
    if 'C' in arg.blocks:
        x.process()
    if 'B' in arg.blocks:
        x.memmetric()
        x.kernel()
    if 'E' in arg.blocks:
        x.bench()
