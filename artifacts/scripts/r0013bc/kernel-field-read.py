"""Show context for every still-unexplained byte in the three measured PERF kernel pairs."""
import hashlib
import json
from pathlib import Path
import runpy

SHA256 = '4115f266cdc12a966403f84be8b25a72908ea5e6a85bd7b6773ce8a52196af7c'
EXPECTED = {
    'edfeeb6ca5d93084857e81a71b7cae7ec51d370f97e93ef9bad9f459992d77f9': (12, 8028220),
    '11d745acfcfe8d925490018f3c1150393cf7d520b201ecfea9b1649d6a8561e1': (15, 8568892),
    '0ff293fcb3259fac66219a62b24ae3acbfac73ec148f100d60ea49705f9c3283': (18, 8319034),
}

def groups(offsets):
    rows = []
    for offset in offsets:
        if rows and offset <= rows[-1][-1] + 24:
            rows[-1].append(offset)
        else:
            rows.append([offset])
    return rows

def context(old, new, receipt):
    spans = [(r['at'], r['at'] + len(bytes.fromhex(r['old']))) for r in receipt['fields']]
    diffs = [i for i, (a, b) in enumerate(zip(old, new)) if a != b and not any(lo <= i < hi for lo, hi in spans)]
    expected_count, expected_first = EXPECTED[hashlib.sha256(old).hexdigest()]
    if len(old) != len(new) or len(diffs) != expected_count or diffs[0] != expected_first:
        raise ValueError('comparison differs from previous receipt')
    for row in groups(diffs):
        start, end = max(0, row[0] - 40), min(len(old), row[-1] + 41)
        print('FIELD_CONTEXT', json.dumps(dict(offsets=row, start=start, old=old[start:end].hex(),
                                                new=new[start:end].hex())), flush=True)

def main():
    path = Path(__file__).with_name('compare.py')
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError('retained reader hash differs')
    lib = runpy.run_path(str(path))
    compare = lib['compare_flat']
    def inspect(old, new):
        result = compare(old, new)
        context(old, new, result)
        return result
    lib['main'](inspect)

if __name__ == '__main__':
    main()
