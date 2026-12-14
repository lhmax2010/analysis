"""Read-only RPM, repository and ELF readers for the Native weekend receipts."""

import base64
import bz2
from collections import defaultdict
from contextlib import contextmanager
import ctypes
import gzip
import hashlib
import io
import json
import lzma
import os
from pathlib import Path
import re
import stat
import struct
from urllib.parse import urljoin, urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, ProxyHandler
import xml.etree.ElementTree as ET
import zlib

WORKSPACE = Path('/home1/chengkai/vd-tree/workspace')
MIB = 1024**2
RPM_MAX = 768*MIB
ELF_MAX = 256*MIB


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def file_sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(MIB), b''):
            digest.update(block)
    return digest.hexdigest()


def read_exact(stream, size):
    value = stream.read(size)
    need(len(value) == size, 'unexpected end of input')
    return value


def skip(stream, size):
    while size:
        step = min(size, MIB)
        read_exact(stream, step)
        size -= step


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ValueError('unexpected repository redirect')


OPENER = build_opener(ProxyHandler({}), NoRedirect())


def open_repo(url):
    parsed = urlsplit(url)
    need(parsed.scheme == 'http' and parsed.netloc == 'repos.vd.sec.samsung.net'
         and not parsed.query and not parsed.fragment and '..' not in parsed.path.split('/'),
         'unexpected repository origin')
    return OPENER.open(url, timeout=30)


def fetch(url, limit):
    with open_repo(url) as response:
        payload = response.read(limit+1)
    need(0 < len(payload) <= limit, 'repository response outside size bound')
    return payload


class ZstdStream(io.RawIOBase):
    class Buffer(ctypes.Structure):
        _fields_ = [('data', ctypes.c_void_p), ('size', ctypes.c_size_t),
                    ('pos', ctypes.c_size_t)]

    def __init__(self, source):
        super().__init__()
        self.source = source
        self.lib = ctypes.CDLL('libzstd.so.1')
        self.lib.ZSTD_createDStream.restype = ctypes.c_void_p
        self.lib.ZSTD_initDStream.argtypes = [ctypes.c_void_p]
        self.lib.ZSTD_initDStream.restype = ctypes.c_size_t
        self.lib.ZSTD_freeDStream.argtypes = [ctypes.c_void_p]
        self.lib.ZSTD_isError.argtypes = [ctypes.c_size_t]
        self.lib.ZSTD_decompressStream.argtypes = [ctypes.c_void_p,
            ctypes.POINTER(self.Buffer), ctypes.POINTER(self.Buffer)]
        self.lib.ZSTD_decompressStream.restype = ctypes.c_size_t
        self.state = self.lib.ZSTD_createDStream()
        need(self.state, 'unable to create a zstd decompressor')
        need(not self.lib.ZSTD_isError(self.lib.ZSTD_initDStream(self.state)), 'zstd initialization failed')
        self.input = self.Buffer(None, 0, 0)
        self.last = 1

    def readable(self):
        return True

    def readinto(self, output):
        target = (ctypes.c_ubyte * len(output)).from_buffer(output)
        result = self.Buffer(ctypes.addressof(target), len(output), 0)
        while not result.pos:
            if self.input.pos == self.input.size:
                chunk = self.source.read(128*1024)
                if not chunk:
                    need(self.last == 0, 'truncated zstd stream')
                    return 0
                self.input_raw = ctypes.create_string_buffer(chunk)
                self.input = self.Buffer(ctypes.addressof(self.input_raw), len(chunk), 0)
            self.last = self.lib.ZSTD_decompressStream(self.state, ctypes.byref(result), ctypes.byref(self.input))
            need(not self.lib.ZSTD_isError(self.last), 'invalid zstd stream')
        return result.pos

    def close(self):
        if getattr(self, 'state', None):
            self.lib.ZSTD_freeDStream(self.state)
            self.state = None
        super().close()


@contextmanager
def decompressed(stream):
    start = stream.tell()
    magic = stream.read(6)
    stream.seek(start)
    if magic.startswith(b'\x1f\x8b'):
        with gzip.GzipFile(fileobj=stream) as reader:
            yield reader
    elif magic.startswith(b'BZh'):
        with bz2.BZ2File(stream) as reader:
            yield reader
    elif magic == b'\xfd7zXZ\x00':
        with lzma.LZMAFile(stream) as reader:
            yield reader
    elif magic.startswith(b'\x28\xb5\x2f\xfd'):
        with io.BufferedReader(ZstdStream(stream)) as reader:
            yield reader
    else:
        yield stream


def repository(root):
    repomd = fetch(root+'repodata/repomd.xml', 2*MIB)
    primary = ET.fromstring(repomd).find("{*}data[@type='primary']")
    need(primary is not None, 'repository has no Primary metadata')
    location = urljoin(root, primary.find('{*}location').get('href'))
    need(location.startswith(root+'repodata/'), 'Primary path outside repository')
    packed = fetch(location, 64*MIB)
    check = primary.find('{*}checksum')
    algorithm = 'sha1' if check.get('type') == 'sha' else check.get('type')
    need(hashlib.new(algorithm, packed).hexdigest() == check.text.strip(), 'Primary checksum mismatch')
    with decompressed(io.BytesIO(packed)) as stream:
        raw = stream.read(192*MIB+1)
    need(len(raw) <= 192*MIB, 'Primary metadata too large')
    rows = []
    keys = set()
    for node in ET.fromstring(raw):
        arch = node.findtext('{*}arch')
        if arch not in ('armv7l','noarch'):
            continue
        version = node.find('{*}version')
        digest = node.find('{*}checksum')
        loc = urljoin(root, node.find('{*}location').get('href'))
        need(loc.startswith(root) and urlsplit(loc).path.endswith('.rpm')
             and digest.get('type') == 'sha256' and re.fullmatch(r'[a-f0-9]{64}',digest.text.strip()),
             'unexpected RPM checksum or path in Primary')
        size = node.find('{*}size')
        row = dict(name=node.findtext('{*}name'), arch=arch, epoch=version.get('epoch','0'),
                   version=version.get('ver'), release=version.get('rel'),
                   srpm=node.findtext('{*}format/{*}sourcerpm'), sha256=digest.text.strip(),
                   size=int(size.get('package')) if size is not None else None, url=loc)
        key = tuple(row[k] for k in ('name','arch','epoch','version','release'))
        need(key not in keys, 'duplicate NEVRA in Primary: '+str(key))
        keys.add(key)
        rows.append(row)
    need(rows, 'empty armv7l/noarch Primary roster')
    return rows, dict(url=root, repomd_sha256=sha(repomd), primary_sha256=sha(packed),
                      primary_url=location, rows=len(rows))


@contextmanager
def downloaded(row, work):
    path = work/'rpm-in-progress'
    digest = hashlib.sha256()
    size = 0
    try:
        with path.open('xb') as output, open_repo(row['url']) as source:
            for block in iter(lambda:source.read(MIB), b''):
                size += len(block)
                need(size <= RPM_MAX, 'RPM exceeds configured download size')
                digest.update(block)
                output.write(block)
        need((row['size'] is None or row['size'] == size) and digest.hexdigest()==row['sha256'],
             'RPM size or SHA-256 differs from Primary')
        yield path
    finally:
        path.unlink(missing_ok=True)


def rpm_header(stream, inspect=True):
    magic, count, size = struct.unpack('>8sII',read_exact(stream,16))
    need(magic[:4] == b'\x8e\xad\xe8\x01' and count <= 100000 and size <= 64*MIB,
         'bad or oversized RPM header')
    index = read_exact(stream,16*count)
    data = read_exact(stream,size)
    if not inspect:
        return {}
    fields = {}
    for tag, kind, offset, items in struct.iter_unpack('>IIII',index):
        if tag in (1000,1001,1002,1022,1044):
            need(kind == 6 and items == 1 and 0 <= offset < len(data), 'bad RPM string tag')
            end = data.find(b'\0',offset)
            need(end >= 0,'unterminated RPM string')
            fields[tag] = data[offset:end].decode()
        elif tag == 1003 and kind == 4 and items == 1:
            fields[tag] = str(struct.unpack_from('>I',data,offset)[0])
    return fields


def rpm_identity(stream):
    need(read_exact(stream,96)[:4] == b'\xed\xab\xee\xdb', 'unrecognized RPM lead')
    rpm_header(stream,inspect=False)
    stream.seek((stream.tell()+7)&~7)
    fields = rpm_header(stream)
    row = {key:fields.get(tag,'0' if key=='epoch' else '') for key,tag in
           [('name',1000),('version',1001),('release',1002),('epoch',1003),('arch',1022),('srpm',1044)]}
    need(all(row[k] for k in ('name','version','release','arch')), 'RPM missing identity')
    return row


def rpm_members(stream, path_filter):
    remaining = 8*1024*MIB
    with decompressed(stream) as payload:
        while True:
            head = read_exact(payload,110)
            need(head[:6] in (b'070701',b'070702'), 'expected a newc RPM payload')
            mode = int(head[14:22],16)
            size = int(head[54:62],16)
            nsize = int(head[94:102],16)
            need(0 < nsize <= 8192 and size <= remaining, 'oversized RPM member or payload')
            remaining -= size+110+nsize
            name_raw = read_exact(payload,nsize)
            need(name_raw.endswith(b'\0'), 'invalid RPM pathname')
            name = name_raw[:-1].decode(errors='replace').removeprefix('./')
            skip(payload,(-(110+nsize))%4)
            if name == 'TRAILER!!!':
                return
            if stat.S_ISREG(mode) and size >= 16 and path_filter(name):
                prefix = read_exact(payload,16)
                if prefix[:4] == b'\x7fELF':
                    need(size <= ELF_MAX,'oversized ELF: '+name)
                    yield name,prefix+read_exact(payload,size-16)
                else:
                    skip(payload,size-16)
            else:
                skip(payload,size)
            skip(payload,(-size)%4)


def text_at(raw, start):
    need(0 <= start < len(raw), 'string offset outside section')
    end = raw.find(b'\0',start)
    need(end >= 0, 'unterminated string')
    return raw[start:end].decode(errors='replace')


class ELF:
    def __init__(self, raw):
        self.raw = raw
        bits, order = raw[4],raw[5]
        need(bits in (1,2) and order in (1,2), 'unsupported ELF format')
        self.endian = '<' if order==1 else '>'
        self.bits = bits
        fmt = 'HHIIIIIHHHHHH' if bits==1 else 'HHIQQQIHHHHHH'
        hdr = struct.unpack_from(self.endian+fmt,raw,16)
        self.kind, self.machine = hdr[:2]
        self.sections = []
        self.names = {}
        sh_off, sh_size, count, name_index = hdr[5],hdr[10],hdr[11],hdr[12]
        if not sh_off:
            return
        sfmt = self.endian+('IIIIIIIIII' if bits==1 else 'IIQQQQIIQQ')
        need(sh_size >= struct.calcsize(sfmt), 'short ELF section header')
        section0 = struct.unpack_from(sfmt,raw,sh_off)
        count = count or section0[5]
        name_index = section0[6] if name_index==0xffff else name_index
        need(0 < count <= 65536 and 0 <= name_index < count and sh_off+count*sh_size <= len(raw),
             'invalid ELF section table')
        self.sections = [struct.unpack_from(sfmt,raw,sh_off+i*sh_size) for i in range(count)]
        strings = self.contents(self.sections[name_index]) if name_index else b'\0'
        for sec in self.sections:
            self.names[text_at(strings,sec[0])] = sec

    def contents(self, section):
        # SHT_NULL has no payload. SHT_NOBITS describes memory size, including
        # the placeholders in a debug companion produced by objcopy.
        if section[1] in (0,8):
            return b''
        offset,size = section[4:6]
        need(offset+size <= len(self.raw), 'ELF section exceeds file')
        return self.raw[offset:offset+size]

    def by_name(self, name):
        sec = self.names.get(name)
        if sec is None and name.startswith('.debug_'):
            sec = self.names.get('.zdebug_'+name[7:])
            if sec and sec[1] not in (0,8):
                raw = self.contents(sec)
                need(raw.startswith(b'ZLIB') and len(raw)>=12, 'invalid GNU compressed DWARF section')
                return unzlib(raw[12:],int.from_bytes(raw[4:12],'big'))
        if sec is None or sec[1] in (0,8):
            return b''
        raw = self.contents(sec)
        if sec[2]&0x800:
            fmt = self.endian+('III' if self.bits==1 else 'IIQQ')
            header = struct.unpack_from(fmt,raw)
            need(header[0]==1,'unsupported ELF section compression')
            return unzlib(raw[struct.calcsize(fmt):],header[-2])
        return raw

    def notes(self):
        for section in self.sections:
            if section[1] != 7:
                continue
            raw = self.contents(section)
            pos = 0
            while pos+12 <= len(raw):
                ns,ds,typ = struct.unpack_from(self.endian+'III',raw,pos)
                pos += 12
                name = raw[pos:pos+ns].rstrip(b'\0')
                pos += (ns+3)&~3
                need(pos+ds <= len(raw),'truncated ELF note')
                yield name,typ,raw[pos:pos+ds]
                pos += (ds+3)&~3

    def build_id(self):
        return next((data.hex() for name,typ,data in self.notes() if name==b'GNU' and typ==3),None)


def unzlib(payload, size):
    need(0 <= size <= ELF_MAX,'DWARF expanded section exceeds limit')
    d = zlib.decompressobj()
    result = d.decompress(payload,size+1)
    need(len(result)==size and d.eof,'compressed DWARF section size mismatch')
    return result


def isa(elf):
    if elf.bits!=1 or elf.machine!=40 or elf.kind not in (2,3):
        return None
    executable = {i:sec for i,sec in enumerate(elf.sections) if sec[1]==1 and sec[2]&4 and sec[5]}
    if not executable:
        return None
    functions = defaultdict(dict)
    mapping = defaultdict(lambda:defaultdict(set))
    for sec in elf.sections:
        if sec[1] not in (2,11):
            continue
        need(sec[6] < len(elf.sections) and sec[9] >= 16,'invalid symbol table')
        strings = elf.contents(elf.sections[sec[6]])
        body = elf.contents(sec)
        for off in range(0,len(body)-15,sec[9]):
            no,value,size,info,_,idx = struct.unpack_from(elf.endian+'IIIBBH',body,off)
            if idx not in executable:
                continue
            target = executable[idx]
            mode = 'thumb' if value&1 else 'arm'
            offset = (value&~1)-target[3]
            if not 0 <= offset < target[5]:
                continue
            if info&15 == 2:
                previous = functions[idx].setdefault((offset,mode),0)
                functions[idx][(offset,mode)] = max(size,previous)
            elif no < len(strings) and strings[no:no+2] in (b'$a',b'$t',b'$d'):
                name = text_at(strings,no)
                if re.fullmatch(r'\$[atd](?:[.].*)?',name):
                    mapping[idx][offset].add({'a':'arm','t':'thumb','d':'data'}[name[1]])
    result = dict(arm_functions=0,thumb_functions=0,arm_bytes=0,thumb_bytes=0,
                  data_bytes=0,unknown_bytes=0,text_bytes=elf.names.get('.text',(0,)*6)[5],
                  mapped_bytes=0,symbol_bytes=0)
    for idx,sec in executable.items():
        length = sec[5]
        marks = mapping[idx]
        deltas = defaultdict(lambda:defaultdict(int))
        for (start,mode),size in functions[idx].items():
            result[mode+'_functions'] += 1
            if size:
                deltas[start][mode] += 1
                deltas[min(length,start+size)][mode] -= 1
        active = defaultdict(int)
        map_mode = None
        points = sorted({0,length,*marks,*deltas})
        for start,end in zip(points,points[1:]):
            if start in marks:
                map_mode = next(iter(marks[start])) if len(marks[start])==1 else 'unknown'
            for kind,delta in deltas.get(start,{}).items():
                active[kind] += delta
            width = end-start
            if map_mode:
                result[map_mode+'_bytes'] += width
                result['mapped_bytes'] += width
            else:
                modes = [kind for kind,count in active.items() if count]
                result[(modes[0] if len(modes)==1 else 'unknown')+'_bytes'] += width
                if len(modes)==1:
                    result['symbol_bytes'] += width
    return result


def work_directory():
    import sys
    need(sys.version_info[:2]==(3,12), 'expected /usr/bin/python3 (3.12)')
    need(len(sys.argv)==2, 'supply the fresh Native work directory')
    path = Path(sys.argv[1]).resolve(strict=True)
    need(path.parent==WORKSPACE/'temp' and path.name.startswith('pm-dec12-'),
         'output directory must be under Native workspace/temp')
    return path


def packet(prefix, report, work):
    raw = (json.dumps(report,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
    target = work/(prefix.lower()+'.json')
    target.write_bytes(raw)
    compact = json.dumps(report,ensure_ascii=False,separators=(',',':')).encode()
    encoded = base64.b64encode(zlib.compress(compact,9)).decode('ascii')
    chunks = [encoded[i:i+5000] for i in range(0,len(encoded),5000)]
    print(prefix+'_BEGIN',sha(encoded.encode()),len(chunks),flush=True)
    for index,chunk in enumerate(chunks,1):
        print(prefix+'_PART',f'{index}/{len(chunks)}',chunk,flush=True)
    print(prefix+'_END',sha(raw),'NATIVE_WORKDIR',work,flush=True)
