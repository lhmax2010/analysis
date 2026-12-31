"""Derive the published memory and performance metrics for one measured boot."""
import argparse
import csv
import gzip
import json
from collections import defaultdict
from pathlib import Path
import re
from statistics import median
import sys

KIT = Path(__file__).resolve().parents[2] / 'kit_x24ul_llvm'
sys.path.insert(0, str(KIT))
from render import B_SAMPLES, vd_totals, vd_values

MEM_FIELDS = ('MemTotal', 'MemAvailable', 'KernelStack', 'Slab', 'SReclaimable', 'SUnreclaim',
              'PageTables', 'VmallocUsed', 'Percpu', 'CmaTotal', 'CmaFree')
KERNEL_FIELDS = ('kernel code', 'rwdata', 'rodata', 'init', 'bss', 'reserved', 'cma-reserved')
GPU_PATH = re.compile(r'^(?:/dev/dri/|/dev/mali|anon_inode:dmabuf(?:$|\s)|/dmabuf(?:$|\s))')
MAP = re.compile(r'^[a-f0-9]+-[a-f0-9]+\s+\S+\s+\S+\s+\S+\s+\d+\s*(.*)')
CSSP_PATH = re.compile(r'(?:/opt)?/usr/apps/com\.samsung\.tv\.CSSP/bin/[\w.-]+')
NETFLIX_PATH = '/opt/usr/apps/org.tizen.netflix-app/bin/netflix-app'


def smaps_pss(path):
    devices = defaultdict(int)
    gpu = total = 0
    mapping = ''
    with gzip.open(path, 'rt', errors='replace') as stream:
        for line in stream:
            match = MAP.match(line)
            if match:
                mapping = match[1].strip()
            elif line.startswith('/proc/'):
                mapping = ''
            elif line.startswith('Pss:'):
                pss = int(line.split()[1])
                total += pss
                if mapping.startswith('/dev/'):
                    devices[mapping] += pss
                if GPU_PATH.search(mapping):
                    gpu += pss
    if total <= 0:
        raise ValueError('C600 smaps lacks PSS data')
    return dict(total_kib=total, gpu_display_kib=gpu, device_paths_pss_kib=dict(sorted(devices.items())))


def vd_processes(text):
    rows = []
    header = next(line.split() for line in text.splitlines() if re.match(r'^\s*PID\s+PPID\s+PGID', line))
    for line in text.splitlines():
        if not re.match(r'^\s*\d+\s+\d+\s+\d+\s', line):
            continue
        fields = line.split(maxsplit=len(header) - 1)
        if len(fields) == len(header):
            fields = dict(zip(header, fields))
            command = fields['CMDLINE']
            arguments = command.split()
            argv0 = arguments[0]
            executable = Path(argv0).name
            rows.append(dict(pid=int(fields['PID']), parent=int(fields['PPID']), group=int(fields['PGID']),
                             executable=executable, pss=int(fields['PSS'].replace(',', '')),
                             explicit_app=('netflix' if argv0 == NETFLIX_PATH else 'cssp' if
                                           any(CSSP_PATH.fullmatch(arg) for arg in arguments) else '')))
    if not rows:
        raise ValueError('vd_memps emitted no per-process rows')
    return rows


def collect_pss(rows):
    collectors = {'sdbd', 'sdbd-user', 'vd_memps'}
    tool_groups = {row['group'] for row in rows if row['executable'] == 'vd_memps' and row['group'] > 0}
    helpers = {'sh', 'bash', 'gzip', 'base64', 'cat', 'awk', 'sed', 'grep', 'sleep'}
    return [row for row in rows if row['executable'] in collectors
            or (row['group'] in tool_groups and row['executable'] in helpers)]


def modules_at(path):
    return {name: int(size) for name, size in re.findall(r'(?m)^([\w.-]+)[ \t]+(\d+)[ \t]+\d+', path.read_text())}


def selected_app_pss(receipt, rows, sample_uptime):
    result = {'netflix': None, 'cssp': None}
    values = {key: [] for key in result}
    if not receipt.is_file():
        return result, values
    lines = receipt.read_text().splitlines()
    if 'DONE|yes' not in lines or 'exit_code=0' not in lines:
        return result, values
    tags = {key: value for line in lines if not line.startswith('MATCH|') and '|' in line
            for key, value in [line.split('|', 1)]}
    ticks = int(tags['HZ'])
    if ticks < 1 or float(tags['UPTIME'].split()[0]) < sample_uptime:
        raise ValueError(f'{receipt.name}: invalid executable receipt clocks')
    per_pid = {row['pid']: row['pss'] for row in rows}
    for line in lines:
        if not line.startswith('MATCH|'):
            continue
        _, pid, start, method, entry, executable = line.split('|', 5)
        pid = int(pid)
        if pid not in per_pid or int(start) / ticks > sample_uptime:
            continue
        family = method.split('-', 1)[0]
        values[family].append(dict(pid=pid, entrypoint=entry, executable=executable,
                                   method=method, pss_kib=per_pid[pid]))
    for family, matches in values.items():
        observed = {row['pid'] for row in rows if row['explicit_app'] == family}
        if observed <= {row['pid'] for row in matches} and (family != 'cssp' or tags['CSSP_ENTRY']):
            result[family] = sum(row['pss_kib'] for row in matches)
    return result, values


def memory_samples(raw, smaps):
    samples, module_map, top = [], {}, {}
    for label in B_SAMPLES:
        mem = (raw / f'{label}-mem.txt').read_text()
        fields = dict(re.findall(r'(?m)^(\w+):\s+(\d+) kB$', mem))
        vd = (raw / f'{label}-vd.txt').read_text(errors='replace')
        rows = vd_processes(vd)
        total_pss = vd_totals(vd)['PSS']
        collectors = collect_pss(rows)
        collector_pss = sum(row['pss'] for row in collectors)
        vd_start, used, *_ = vd_values(vd)
        memused = int(used)
        app_pss, matches = selected_app_pss(raw / f'{label}-process-entrypoints.txt', rows, float(vd_start))
        netflix, cssp = app_pss['netflix'], app_pss['cssp']
        without_netflix = memused - netflix if netflix is not None else None
        without_both = without_netflix - cssp if without_netflix is not None and cssp is not None else None
        mm = mem.splitlines()[-1].split()
        if len(mm) < 9 or not all(word.isdecimal() for word in mm):
            raise ValueError(f'{label}: same-sample zram mm_stat is unavailable')
        virtual = re.search(r'VmallocUsedVirt:\s+(\d+) kB', (raw / f'{label}-vm.txt').read_text())
        smaps_gpu = smaps['gpu_display_kib']
        module_map[label] = modules_at(raw / ('B-modules.txt' if label == 'B600' else f'{label}-lsmod.txt'))
        modules = module_map[label]
        if not modules:
            raise ValueError(f'{label}: no parsed module rows')
        sample = dict(sample=label, **{field: int(fields[field]) if field in fields else None for field in MEM_FIELDS})
        sample.update(MemUsed=memused, MemUsed_without_Netflix=without_netflix,
                      MemUsed_without_Netflix_and_CSSP=without_both, Netflix_PSS=netflix, CSSP_PSS=cssp,
                      vd_TOTAL_PSS=total_pss, collector_PSS=collector_pss, GPU_display_PSS=smaps_gpu,
                      zram_original=int(mm[0])/1024, zram_compressed=int(mm[1])/1024, zram_used=int(mm[2])/1024,
                      D1=total_pss+int(mm[2])/1024-collector_pss-smaps_gpu,
                      VmallocUsedVirt=int(virtual[1]) if virtual else None,
                      loaded_modules=len(modules), lsmod_sum_B=sum(modules.values()))
        samples.append(sample)
        top[label] = dict(collectors=collectors, app_executable_matches=matches,
                          pss_top20=sorted(rows, key=lambda row: -row['pss'])[:20])
    return samples, module_map, top


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('attempt', type=Path)
    args = parser.parse_args()
    raw = args.attempt
    smaps = smaps_pss(raw / 'C600-smaps.gz')
    samples, modules, top = memory_samples(raw, smaps)
    with (raw / 'B-derived.csv').open('w', newline='') as out:
        writer = csv.DictWriter(out, fieldnames=samples[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(samples)

    timing = {name: int(value)/1_000_000 for name, value in re.findall(
        r'\b(pre_userspace|userspace|finish)_us=(\d+)', (raw / 'D-summary.txt').read_text())}
    memory_line = (raw / 'A-kernel-memory-line.txt').read_text()
    layout = {}
    for field in KERNEL_FIELDS:
        match = re.search(rf'(\d+)K {field}(?=[,)])', memory_line)
        layout[field] = int(match[1]) if match else None

    with (raw / 'E-metrics.csv').open(newline='') as stream:
        scores = {row['metric']: [float(row[f'r{i}']) for i in range(1, int(row['n']) + 1)]
                  for row in csv.DictReader(stream)}
    with (raw / 'E-runs.csv').open(newline='') as stream:
        dhry = [row for row in csv.DictReader(stream) if row['binary'] == 'dhry']
    if len(dhry) != 3 or any(row['count'] != '33190000' or row['status'] != 'OK' for row in dhry):
        raise ValueError('Adjusted Dhrystone evidence must have three successful 33,190,000-run trials')
    data = dict(memory_samples=samples, modules=modules, kernel_memory_kib=layout,
                boot_timing_s=timing, scores=scores, smaps=smaps, vd_processes=top)
    with (raw / 'derived-metrics.json').open('w') as out:
        json.dump(data, out, ensure_ascii=False, indent=2)
        out.write('\n')
    print(f'{raw.name}: {len(samples)} memory samples; D1 median {median(row["D1"] for row in samples):.2f} KiB')


if __name__ == '__main__':
    main()
