#!/usr/bin/env python3
"""Render the pinned Native weekend receipts as director-ready Markdown."""

import argparse
import base64
import binascii
import hashlib
import json
from pathlib import Path
import re
import sys
import zlib

GCC = '37564293'
GCC_BYTES = 735633578
IMAGES = {GCC:'G', '38075781':'Official MLGO', '38075783':'Custom MLGO'}
METRICS = ('elfs','exec_bytes','a32_est_bytes','unclassified')
FLAGS = ('optimization','thumb','ssp','lto','inline')
SHA = re.compile(r'[a-f0-9]{64}')
MAX_PACKET = 16*1024*1024


class ReceiptError(ValueError):
    """A receipt is incomplete, inconsistent, or outside the expected format."""


def need(condition,message):
    if not condition:
        raise ReceiptError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def json_object(raw):
    def unique(pairs):
        result = {}
        for key,value in pairs:
            need(key not in result,'duplicate JSON field '+key)
            result[key]=value
        return result

    parsed=json.loads(raw,object_pairs_hook=unique)
    need(isinstance(parsed,dict),'expected a JSON object')
    return parsed


def decode_packet(text,prefix):
    start = None
    end = None
    parts = {}
    for line in text.splitlines():
        fields = line.strip().split()
        if not fields:
            continue
        if fields[0]==prefix+'_BEGIN':
            need(start is None and len(fields)==3 and SHA.fullmatch(fields[1])
                 and fields[2].isascii() and fields[2].isdigit(),'invalid packet BEGIN')
            count=int(fields[2])
            need(1 <= count <= MAX_PACKET//5000+1,'packet part count outside supported range')
            start = (fields[1],count)
        elif fields[0]==prefix+'_PART':
            need(start is not None and end is None and len(fields)==3,'invalid packet PART')
            sequence = re.fullmatch(r'(\d+)/(\d+)',fields[1],re.ASCII)
            need(sequence is not None,'invalid packet part numbering')
            index,total=map(int,sequence.groups())
            need(total==start[1] and 1<=index<=total and index not in parts,'inconsistent or duplicate part')
            need(len(fields[2])<=5000,'packet part larger than emitter limit')
            parts[index]=fields[2]
        elif fields[0]==prefix+'_END':
            need(start is not None and end is None and len(fields)>=2
                 and SHA.fullmatch(fields[1]),'invalid packet END')
            end=fields[1]
    need(start is not None and end is not None,'missing packet envelope for '+prefix)
    need(len(parts)==start[1],'incomplete '+prefix+' packet')
    encoded=''.join(parts[n] for n in range(1,start[1]+1)).encode('ascii')
    need(sha(encoded)==start[0],prefix+' encoded SHA-256 mismatch')
    data=base64.b64decode(encoded,validate=True)
    codec=zlib.decompressobj()
    raw=codec.decompress(data,MAX_PACKET+1)
    need(len(raw)<=MAX_PACKET and codec.eof and not codec.unused_data,'invalid or oversized zlib packet')
    result=json_object(raw)
    pretty=(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
    need(sha(pretty)==end,prefix+' JSON SHA-256 mismatch')
    return result


def field_text(value):
    return str(value).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('|','&#124;').replace('\n',' ')


def table(headers,rows):
    output=['| '+' | '.join(headers)+' |','| '+' | '.join('---' for _ in headers)+' |']
    output += ['| '+' | '.join(str(item) for item in row)+' |' for row in rows]
    return '\n'.join(output)


def counters(value,fields):
    need(isinstance(value,dict),'missing metric record')
    result={k:value.get(k) for k in fields}
    need(all(type(x) is int and x>=0 for x in result.values()),'invalid or missing numeric field')
    return result


def perf_table(text):
    result,sizes,holds = {},{},{}
    gate=None
    for line in text.splitlines():
        parts=line.strip().split(maxsplit=2)
        if not parts or parts[0] not in ('IMAGE_CENSUS','IMAGE_BYTES','GCC_METHOD_CHECK','IMAGE_HOLD'):
            continue
        need(len(parts)==3,'truncated PERF receipt line')
        kind,qb,raw=parts
        need(qb in IMAGES,'unexpected PERF QB '+qb)
        record=json_object(raw)
        if kind=='GCC_METHOD_CHECK':
            need(gate is None and qb==GCC,'duplicate or unexpected GCC method gate')
            need(record.get('status')=='PASS','GCC method check is on hold')
            need(all(counters(record.get(k),METRICS)['exec_bytes']==GCC_BYTES for k in ('reference','observed')),
                 'GCC executable-byte method check differs from 735,633,578 B')
            gate=counters(record['observed'],METRICS)
            need(result.get(GCC)==gate,'GCC census and method-check observation disagree')
        elif kind=='IMAGE_CENSUS':
            need(qb==GCC or gate is not None,'LLVM census precedes a valid GCC gate')
            need(qb not in result and qb not in holds,'duplicate census or conflicting hold for '+qb)
            result[qb]=counters(record,METRICS)
        elif kind=='IMAGE_BYTES':
            need(qb not in sizes,'duplicate image-size receipt for '+qb)
            sizes[qb]=counters(record,('platform.img','data.img','systemrw.img'))
        elif kind=='IMAGE_HOLD':
            need(qb not in result and qb not in holds,'duplicate hold or conflicting census for '+qb)
            holds[qb]=record.get('reason','reason unreported')
    need(gate is not None,'missing successful GCC method gate')
    rows=[]
    for qb,lane in IMAGES.items():
        if qb not in result:
            rows.append([f'{lane} {qb}', '—','—','—','—','—',field_text(holds.get(qb,'Receipt pending'))])
            continue
        totals=result[qb]
        d=totals['exec_bytes']-GCC_BYTES
        delta=f'{d:+,} ({d/GCC_BYTES:+.2%})' if d else '0 (0.00%)'
        rows.append([f'{lane} {qb}',*(f'{totals[k]:,}' for k in METRICS),delta,'GCC gate passed'])
    sections=['## User-space executable census · platform + prd','',
              table(['Image','ELFs','Executable bytes','A32 estimate (B)','Unclassified','Δ executable vs G','Status'],rows)]
    if sizes:
        sections+=['','## Image file sizes (B)','',
                   table(['Image','platform.img','data image','systemrw.img'],
                         [[f'{IMAGES[qb]} {qb}',*(f'{v:,}' for v in sizes[qb].values())]
                          for qb in IMAGES if qb in sizes])]
    return '\n'.join(sections)


def group_options(groups,key):
    options = []
    for group in groups:
        flags=group.get('flags',{}).get(key,[])
        need(isinstance(flags,list) and all(isinstance(item,str) for item in flags),'invalid '+key+' flag array')
        value=' '.join(flags)
        if value and value not in options:
            options.append(value)
    return options


def xz_table(text):
    packet=decode_packet(text,'XZ_BASE_FLAGS')
    lanes=packet.get('lanes',{})
    rows=[]
    notes=[]
    for label,release in (('GCC','1.15'),('LLVM','1.65')):
        lane=lanes.get(label)
        need(isinstance(lane,dict),'missing xz lane '+label)
        bound=lane.get('version')=='5.8.1' and lane.get('release')==release
        need(bound or lane.get('hold'),'xz lane identity differs from 5.8.1-'+release)
        fallback=lane.get('obs_fallback',{})
        log_bound=(label=='LLVM' and fallback.get('exit')==0 and not fallback.get('hold')
                   and any(re.search(r'\bxz[-_]5[.]8[.]1-'+re.escape(release)+r'(?=[.]|\s|$)',str(item))
                           for item in fallback.get('nevra_evidence',[])))
        for component in ('xz','liblzma'):
            items=[b for b in lane.get('binaries',[]) if b.get('component')==component] if bound else []
            tiers=[
                ('DWARF', [g for b in items if b.get('build_id') and len(b.get('matched_debuginfo',[]))==1
                           and b['matched_debuginfo'][0].get('build_id')==b['build_id']
                           for g in b.get('producer_groups',[])]),
                ('ELF recorded switches',[g for b in items for g in b.get('notes',{}).get('recorded_switches',[])]),
                ('OBS compile argv',[g for g in fallback.get('groups',[]) if g.get('component')==component] if log_bound else []),
            ]
            row = [f'{label} 5.8.1-{release}',component]
            for key in FLAGS:
                for source,groups in tiers:
                    values=group_options(groups,key)
                    if values:
                        row.append(field_text(' / '.join(values)+f' ({source})'))
                        break
                else:
                    row.append('Unrecorded')
            rows.append(row)
        for message in (lane.get('hold'),fallback.get('hold')):
            if message:
                notes.append(f'- {label} · {field_text(message)}')
    return '\n'.join(['## Shipped xz/liblzma Base flags','',
                      table(['Lane','Component','Optimization','ARM/Thumb','SSP','LTO','Inline'],rows),'',
                      'Slash-separated entries are distinct recorded option sets. Each cell names its evidence source.',
                      *(['']+notes if notes else [])])


def u1_table(text):
    packet=decode_packet(text,'U1_PRODUCT_ISA')
    flips=packet.get('top_flips',[])
    need(isinstance(flips,list),'invalid U1 flip list')
    source=packet.get('top20_sources',{})
    names=set()
    rows=[]
    for flip in sorted(flips,key=lambda r:(-r['LLVM']['arm_bytes'],r['package']))[:20]:
        name=flip['package']
        need(name not in names,'duplicate U1 package '+name)
        names.add(name)
        lm=counters(flip['LLVM'],('arm_bytes','text_bytes'))
        gm=counters(flip['GCC'],('arm_bytes','text_bytes'))
        block=source.get(name,{})
        evidence=[]
        for item in block.get('evidence',[]):
            location=f'{item["path"]}:{item["line"]}'
            evidence.append(field_text(location+' — '+item['text']))
        if block.get('hold'):
            evidence.append(field_text(block['hold']))
        count=block.get('evidence_count',len(evidence))
        if count>len(evidence):
            evidence.append(f'{count-len(evidence)} more lines in Native source-flags.json')
        rows.append([field_text(name),f'{lm["arm_bytes"]:,}',f'{gm["arm_bytes"]:,}',
                     f'{lm["text_bytes"]:,}',f'{gm["text_bytes"]:,}',
                     '<br>'.join(evidence) if evidence else 'No evidence lines returned'])
    parts=['## U1 Product ISA Census · Top 20 GCC Thumb to LLVM ARM flips','']
    if rows:
        parts.append(table(['Package','LLVM ARM bytes','GCC ARM bytes','LLVM .text (B)','GCC .text (B)','Local build-file evidence'],rows))
    else:
        parts.append('The packet returned zero ranked flips.')
    parts+=['', 'Source lines are local P4 evidence. Confirm the shipped source revision and effective argv before assigning a cause.']
    if isinstance(packet.get('flip_count'),int):
        parts.append(f'Matched flips reported for the full census: {packet["flip_count"]:,}.')
    for name,lane in packet.get('lanes',{}).items():
        identity=lane.get('identity',{})
        states=lane.get('status_counts',{})
        summary=lane.get('hold') or identity.get('coverage_hold')
        if summary:
            parts.append(f'- {field_text(name)} coverage hold · {field_text(summary)}')
        if states.get('HOLD',0) or states.get('partial ELF coverage',0):
            parts.append(f'- {field_text(name)} coverage · {states.get("HOLD",0)} RPM hold(s), '
                         f'{states.get("partial ELF coverage",0)} partially classified RPM(s)')
    return '\n'.join(parts)


def u1_installed_table(text):
    packet=decode_packet(text,'U1_INSTALLED_FLIPS')
    need(packet.get('status')!='HOLD',packet.get('reason','installed join held'))
    need(packet.get('qb')=='38075781','unexpected installed image')
    ledger=packet['original_flip_jsonl'].encode()
    need(sha(ledger)==packet['original_flip_sha256'],'raw flip ledger SHA-256 mismatch')
    packages=[json_object(line)['package'] for line in ledger.splitlines()]
    need(len(packages)==len(set(packages))==packet['flip_count']==108,'incomplete flip list')
    results=packet['installed_join']
    need(len(results)==len(packages) and {r['package'] for r in results}==set(packages),
         'installed join does not cover the flip list')
    installed=[]
    holds=[]
    for r in sorted(results,key=lambda x:(-x['installed_arm_bytes'],x['package'])):
        if r['status']=='HOLD':
            holds.append(field_text(r['package']+' · '+r.get('reason','reason unreported')))
        if not r['installed_elf_count']:
            continue
        evidence=[]
        for group in r['optflags_classification']:
            evidence.append(field_text(group['route']))
            for line in group['evidence']:
                evidence.append(field_text(f'{line["path"]}:{line["line"]} — {line["text"]}'))
        paths=sorted({hit['path'] for hit in r['hits']})
        need(len(paths)==r['installed_elf_count'],'installed ELF path count differs from receipt')
        installed.append([field_text(r['package']),str(len(paths)),f'{r["installed_arm_bytes"]:,}',
                          f'{r["historical_a32_est_bytes"]:,}','<br>'.join(map(field_text,paths)),
                          '<br>'.join(evidence)])
    return '\n'.join(['## Installed U1 flips · Official 38075781','',
          table(['Package','Verified ELFs','Classified ARM bytes','Historical A32 estimate (B)','Installed paths','Local build-file evidence'],installed),
          *(['']+[f'- Join hold · {notice}' for notice in holds] if holds else [])])



def u1_image_tables(text, prior_text, product_text):
    packet = decode_packet(text, 'U1_IMAGE_PROVIDERS')
    need(packet.get('qb') == '38075781', 'unexpected installed image')
    prior = decode_packet(prior_text, 'U1_INSTALLED_FLIPS')
    prior_raw = (json.dumps(prior,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
    need(sha(prior_raw) == packet['prior_join_sha256'], 'installed join digest differs')
    product = decode_packet(product_text, 'U1_PRODUCT_ISA')
    flips = {row['package']: row for row in map(json_object, prior['original_flip_jsonl'].splitlines())}
    paths = packet['paths']
    packages = packet['packages']
    need(set(flips) == set(packages) and len(packages) == 108, 'unexpected package roster')
    need(packet['perf_ledger_sha256'] == prior['perf_ledger_sha256'], 'PERF ledger digest differs')
    summary = packet['summary']
    metrics = ('exec_bytes', 'a32_est_bytes')
    bindings = {}
    by_mode = {}
    by_provider = {}
    for path, row in paths.items():
        need(path == row['path'] and all(type(row[k]) is int and row[k] >= 0 for k in metrics)
             and row['a32_est_bytes'] <= row['exec_bytes'], 'invalid image path or counters')
        need(row['flip_packages'] and len(set(row['flip_packages'])) == len(row['flip_packages']),
             'empty or duplicate package relationship')
        for name in row['flip_packages']:
            bindings.setdefault(name, set()).add(path)
        for index, key in ((by_mode, row['mode']), (by_provider, row['provider_status'])):
            counts = index.setdefault(key, {'paths': 0, **dict.fromkeys(metrics, 0)})
            counts['paths'] += 1
            for metric in metrics:
                counts[metric] += row[metric]
    need(by_mode == summary['by_image_mode'] and by_provider == summary['provider_breakdown']
         and len(paths) == summary['unique_image_paths']
         and all(sum(row[k] for row in paths.values()) == summary['installed_'+k] for k in metrics),
         'path counters do not reconcile with the summary')
    ranks = []
    for name, package in packages.items():
        names = package['candidate_image_paths']
        need(set(names) == bindings.get(name, set()) and len(set(names)) == len(names),
             'inconsistent package paths for '+name)
        if names:
            elfs = [paths[path] for path in names]
            ranks.append((name, len(names), sum(r['mode']=='ARM' for r in elfs),
                          *(sum(r[k] for r in elfs) for k in metrics)))
    ranks.sort(key=lambda r: (-r[-1], r[0]))
    rows = [[name, str(n), str(arm), f'{size:,}', f'{a32:,}'] for name,n,arm,size,a32 in ranks]
    evidence_rows = []
    for name, *_ in ranks[:15]:
        srpm = flips[name]['srpm']
        source = product['top20_sources'].get(name)
        if source:
            need(srpm == source['srpm'], 'source evidence SRPM mismatch for '+name)
        lines = [
            field_text(f'{line["path"]}:{line["line"]} — {line["text"]}')
            for line in (source or {}).get('evidence', [])
        ]
        evidence_rows.append([name, srpm, '<br>'.join(lines) or
                              'No build-file lines in the returned packet. Native evidence pending.'])
    def counts_table(population, title):
        return table([title,'Paths','Executable bytes','Estimated A32 bytes'],
                     [[label, *(f'{r[k]:,}' for k in ('paths', *metrics))]
                      for label,r in sorted(population.items())])

    installed = '\n'.join([
        f'**{len(ranks)} of {len(packages)} packages** have image paths. The distinct paths total '
        f'**{len(paths)}** ({by_mode.get("ARM",{}).get("paths",0)} ARM), '
        f'**{summary["installed_exec_bytes"]:,} executable bytes** and '
        f'**{summary["installed_a32_est_bytes"]:,} B estimated A32**.',
        '', counts_table(by_mode, 'Image ISA mode'), '',
        'Package rows are sorted by estimated A32 bytes. A path associated with multiple '
        'package names appears in each applicable row and counts once in the totals above.',
        '', table(['Package','Image paths','ARM paths','Executable bytes','Estimated A32 bytes'],rows),
        '', '### Matched build-file evidence for the top 15', '',
        'Evidence is from the retained local P4 source scan matched by package and Product SRPM. '
        'The exact shipped source revision and effective compile argv are unverified.',
        '', table(['Package','Product source RPM','Retained build-file lines'],evidence_rows),
    ])
    provider = '\n'.join([
        '## Exact-byte provider search · Official 38075781', '',
        f'The scan covered {packet["coverage"]["scanned_rpms"]:,} Product RPMs and '
        f'{packet["coverage"]["hashed_elf_members"]:,} ELF members.', '',
        counts_table(by_provider, 'Provider result'),
    ])
    return installed, provider


def xz_source_table(text):
    packet = decode_packet(text, 'XZ_165_SOURCE_FLAGS')
    need((packet.get('version_release'),packet.get('arch')) == ('5.8.1-1.65','armv7l'),
         'unexpected xz source receipt')
    binding = packet['source_binding']
    spec = packet['spec']
    producers = packet['prior_debug_cus']['flag_bearing_units']
    rows = [[field_text(row['name']),field_text(row['component']),
             field_text(' '.join(flag for group in row['options'].values() for flag in group))]
            for row in producers]
    return '\n'.join([
        '## LLVM xz 5.8.1-1.65 · HOLD with conclusion', '',
        table(['Evidence','Result'], [
            ['Shipped source revision',f'`{binding["srcmd5"]}` · {field_text(binding["basis"])}'],
            ['Matching spec',f'SHA-256 `{spec["sha256"]}` · uses `%{{optflags}}` plus `-fPIC`'],
            ['Historical project Optflags',field_text(packet['project_config']['hold'])],
            ['Actual compile argv',field_text(packet['recorded_argv']['hold'])],
        ]), '',
        'The flag-bearing GNU C units in the LLVM xz executable are glibc startup objects.', '',
        table(['Startup unit','Linked executable','Recorded flags'],rows), '',
        'The historical project configuration starts after the 12 November build. The Clang '
        'optflags and compiler command lines for xz and liblzma remain unproven. This receipt '
        'does not resolve the measured xz regression. The OBS investigation is closed.',
    ])


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('format',choices=('perf','xz','u1','u1-installed','u1-image','u1-providers','xz-source'))
    parser.add_argument('receipt',help='text file or - for stdin')
    parser.add_argument('--prior-installed', type=Path)
    parser.add_argument('--product-census', type=Path)
    args=parser.parse_args(argv)
    try:
        text=sys.stdin.read() if args.receipt=='-' else Path(args.receipt).read_text()
        methods={'perf':perf_table,'xz':xz_table,'u1':u1_table,'u1-installed':u1_installed_table,'xz-source':xz_source_table}
        if args.format in ('u1-image','u1-providers'):
            need(args.prior_installed and args.product_census, 'supply both source receipts')
            reports = u1_image_tables(text,args.prior_installed.read_text(),args.product_census.read_text())
            print(reports[args.format == 'u1-providers'])
        else:
            print(methods[args.format](text))
    except (ValueError,TypeError,AttributeError,KeyError,OSError,binascii.Error,zlib.error) as error:
        print(f'Receipt held · {error}',file=sys.stderr)
        return 2
    return 0


if __name__=='__main__':
    sys.exit(main())
