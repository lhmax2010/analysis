"""Audit RPM capability providers using pinned GBS logs and repository metadata."""

import base64
import bz2
from collections import defaultdict
import ctypes
from ctypes.util import find_library
from datetime import datetime, timezone
import gzip
from hashlib import sha256, new as new_hash
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import tempfile
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, build_opener
import xml.etree.ElementTree as ET
import zlib


WORK = Path("/home1/chengkai/vd-tree/workspace/temp")
RUN = WORK / "lite-gbs-verify-20261214T075137Z-gklsiz4h"
MIRROR = WORK.parent / "qb-evidence/38075781-20261211.1"
HOST = "http://repos.vd.sec.samsung.net/"
REPOS = {
    "llvm-base": (HOST + "obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/"
                  "tizen-10.0-base-dev-llvm-standard_20261113.1/", "base"),
    "gcc-lite-base": (HOST + "bbs/tizen-rsa/tizen-10.1-base/standard/"
                      "tizen-10.1-base-standard_20261210.3/", "base"),
    "lite-product": (HOST + "priv/168.219.236.37:81/PRV/builds/b485/19619485/artifacts/"
                     "tizen_20261211.19619485/", "product"),
}
ARCHES = ("armv7l", "x86_64")
SCHEMA = "lite-repo-coverage-v1"
GBS_SHA = "6d5967b2086f016c704b95bc5d29ab3dcf7f3631fd56f0da4c41acb4342fd142"
CONF_SHA = "7513de109ccc82f96ccf984c09b0cecdbee192ae1610236a1950b6ae2d5cee65"
TARGETS = {}  # Populated by the workstation renderer.
RNS = "{http://linux.duke.edu/metadata/repo}"
CNS = "{http://linux.duke.edu/metadata/common}"
FNS = "{http://linux.duke.edu/metadata/filelists}"
RPMNS = "{http://linux.duke.edu/metadata/rpm}"
SENSE = {"LT": 2, "GT": 4, "EQ": 8, "LE": 10, "GE": 12}
OPERATORS = {"<": "LT", ">": "GT", "=": "EQ", "==": "EQ", "<=": "LE", ">=": "GE"}
REQUIREMENT = re.compile(r"([^\s<>=]+?)(?:\s*(<=|>=|==|[<>=])\s*([^\s<>=]+))?")
MAX_RAW = 96 << 20
MAX_XML = 320 << 20


def need(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return sha256(raw).hexdigest()


def json_bytes(data):
    return (json.dumps(data, indent=2, sort_keys=True) + "\n").encode()


def bounded(stream, limit):
    data = stream.read(limit + 1)
    need(len(data) <= limit, f"input exceeds {limit} bytes")
    return data


def local_read(path, limit=MAX_RAW):
    need(path.resolve(strict=True) == path and path.is_file(), f"expected a regular, unlinked file: {path}")
    with path.open("rb") as stream:
        return bounded(stream, limit)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError(f"unexpected redirect from {req.full_url}")


def read_at(root, relative, limit=MAX_RAW):
    parts = PurePosixPath(relative)
    need(re.fullmatch(r"repodata/[A-Za-z0-9_.+-]+", relative) and len(parts.parts) == 2,
         f"unexpected repodata location: {relative}")
    if isinstance(root, Path):
        return local_read(root / relative, limit)
    url = root + relative
    need(urlsplit(url).netloc == urlsplit(HOST).netloc and url.startswith(HOST), "unexpected repository host")
    with build_opener(ProxyHandler({}), NoRedirect()).open(url, timeout=45) as response:
        return bounded(response, limit)


def verify_checksum(element, data):
    kind = element.get("type", "")
    need(kind in ("sha", "sha1", "sha256", "sha384", "sha512", "md5"), "unknown repodata checksum")
    need(new_hash("sha1" if kind == "sha" else kind, data).hexdigest() == element.text.strip(),
         "repodata checksum mismatch")


def xml_bytes(record, data):
    loc = record.find(RNS + "location").get("href")
    verify_checksum(record.find(RNS + "checksum"), data)
    opensize = record.findtext(RNS + "open-size")
    if opensize:
        need(0 <= int(opensize) <= MAX_XML, "repodata uncompressed size exceeds limit")
    suffix = PurePosixPath(loc).suffix
    decompress = {".gz": gzip.open, ".bz2": bz2.BZ2File, ".xz": lzma.LZMAFile}
    if suffix == ".xml":
        raw = data
    elif suffix in decompress:
        with decompress[suffix](io.BytesIO(data)) as stream:
            raw = bounded(stream, MAX_XML)
    elif suffix == ".zst":
        need(opensize, "repodata zstd open-size is missing")
        raw = subprocess.run(["zstd", "-dqc"], input=data, capture_output=True,
                             timeout=120, check=True).stdout
    else:
        raise ValueError(f"unsupported repodata encoding: {loc}")
    need(len(raw) <= MAX_XML and (not opensize or len(raw) == int(opensize)), "repodata open-size mismatch")
    check = record.find(RNS + "open-checksum")
    if check is not None:
        verify_checksum(check, raw)
    need(not re.search(rb"<!\s*(?:DOCTYPE|ENTITY)\b", raw, re.I), "unexpected XML DTD")
    return raw


def metadata(root, index, kind):
    node = index.find(f"{RNS}data[@type='{kind}']")
    need(node is not None, f"no {kind} XML in repomd.xml")
    href = node.find(RNS + "location").get("href")
    raw = read_at(root, href)
    return xml_bytes(node, raw), {"path": href, "sha256": digest(raw)}


def elements(raw, namespace, label):
    parsed = ET.iterparse(io.BytesIO(raw), events=("start", "end"))
    _, top = next(parsed)
    need(top.tag == namespace + label, f"expected {label} XML")
    depth = 1
    count = 0
    for event, node in parsed:
        if event == "start":
            depth += 1
        else:
            if depth == 2:
                need(node.tag == namespace + "package", f"unexpected {label} child")
                count += 1
                yield node
                top.remove(node)
            depth -= 1
    if top.get("packages") is not None:
        need(int(top.get("packages")) == count, f"{label} package count mismatch")


def evr(attributes):
    version = attributes.get("ver")
    epoch = attributes.get("epoch", "")
    release = attributes.get("rel", "")
    return ((epoch + ":") if epoch and epoch != "0" else "") + version + (("-" + release) if release else "")


def index_packages(primary, filelists, capabilities):
    index = defaultdict(set)
    files = {name for name in capabilities if name.startswith("/")}
    for pkg in elements(primary, CNS, "metadata"):
        name = pkg.findtext(CNS + "name")
        arch = pkg.findtext(CNS + "arch")
        version = evr(pkg.find(CNS + "version").attrib)
        need(name and arch and version, "incomplete primary package identity")
        if arch in ("src", "nosrc"):
            continue
        key = (name, version, arch)
        location = pkg.find(CNS + "location").get("href")
        if name in capabilities:
            index[name].add((*key, "EQ", version, location))
        for entry in pkg.findall(f"{CNS}format/{RPMNS}provides/{RPMNS}entry"):
            cap = entry.get("name")
            if cap in capabilities:
                version = evr(entry.attrib) if entry.get("ver") else ""
                flags = entry.get("flags", "")
                need((not flags and not version) or (flags in SENSE and version), f"invalid provide flags for {cap}")
                index[cap].add((*key, flags, version, location))
    if filelists is not None:
        for pkg in elements(filelists, FNS, "filelists"):
            arch = pkg.get("arch")
            if arch in ("src", "nosrc"):
                continue
            key = (pkg.get("name"), evr(pkg.find(FNS + "version").attrib), arch)
            for entry in pkg.findall(FNS + "file"):
                if entry.text in files and entry.get("type") != "ghost":
                    index[entry.text].add((*key, "", "", "filelists"))
    return index


class RPMVersion:
    def __init__(self):
        lib = find_library("rpmio")
        need(lib, "librpmio is required for RPM version ranges")
        self.library = ctypes.CDLL(lib)
        self.parse = self.library.rpmverParse
        self.parse.argtypes = [ctypes.c_char_p]
        self.parse.restype = ctypes.c_void_p
        self.free = self.library.rpmverFree
        self.free.argtypes = [ctypes.c_void_p]
        self.free.restype = None
        self.overlap = self.library.rpmverOverlap
        self.overlap.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_void_p, ctypes.c_uint]
        self.overlap.restype = ctypes.c_int

    def matches(self, want_flag, want_evr, have_flag, have_evr):
        if not want_flag:
            return True
        if not have_flag:
            return None
        a, b = self.parse(want_evr.encode()), self.parse(have_evr.encode())
        try:
            need(a and b, "invalid RPM dependency version")
            return bool(self.overlap(a, SENSE[want_flag], b, SENSE[have_flag]))
        finally:
            self.free(a)
            self.free(b)


def requirement(text):
    match = REQUIREMENT.fullmatch(text.strip())
    if not match or match[1].startswith("("):
        return None  # A rich expression needs the solver rather than a provider lookup.
    return (match[1], OPERATORS.get(match[2], ""), match[3] or "")


def diagnostics(raw):
    records, manual = [], []
    marker = re.compile(r"\b(?:nothing provides|missing dependency:|no providers? for|have choice for)\s+", re.I)
    unresolved = re.compile(r"\bunresolvable:\s+(.+)", re.I)
    noteworthy = re.compile(r"\b(?:nothing provides|missing dependenc(?:y|ies)|unresolvable|have choice for|"
                            r"no providers?|no package found|conflicts? with)\b", re.I)
    for number, line in enumerate(raw.decode(errors="replace").splitlines(), 1):
        hits = list(marker.finditer(line))
        if hits:
            for i, hit in enumerate(hits):
                tail = line[hit.end():hits[i + 1].start() if i + 1 < len(hits) else len(line)]
                tail = re.split(r":\s+", tail, 1)[0] if hit[0].lower().startswith("have choice") else tail
                cap = re.split(r"\s+(?:is\s+)?(?:needed|required) by\s+", tail, 1)[0].strip(" ,;")
                records.append((number, cap, line.strip()))
        elif (hit := unresolved.search(line)) and requirement(hit[1]):
            records.append((number, hit[1].strip(), line.strip()))
        elif noteworthy.search(line):
            manual.append((number, line.strip()))
    return records, manual


def requested():
    raw = local_read(RUN / "summary.json", 1 << 20)
    need(digest(raw) == GBS_SHA, "14 December rerun summary SHA-256 mismatch")
    report = json.loads(raw)
    need(TARGETS["sha256"] == CONF_SHA == report["buildconf_sha256"]["Clang"], "build.conf inventory SHA-256 mismatch")
    wanted = {arch: defaultdict(list, {cap: tags[:] for cap, tags in TARGETS[arch].items()}) for arch in ARCHES}
    for text in ("shared-mime-info", "dbus"):
        for arch in ARCHES:
            wanted[arch][text].append("PM capability check")
    logs, open_issues = {}, []
    for label in ("product-lib", "org.tizen.tv-viewer"):
        for lane in ("GCC", "Clang"):
            path = RUN / "runs" / label / lane / "gbs.log"
            name = f"{label}/{lane}"
            try:
                entry, = (row for row in report["lanes"] if (row["package"], row["lane"]) == (label, lane))
                first = entry["first_error"]
                need(entry["status"] == "fail" and first["log"] == str(path), "failure log differs from pinned receipt")
                blob = local_read(path, 24 << 20)
                need(first["line"].encode() in blob, "expected dependency diagnostic is absent")
                parsed, manual = diagnostics(blob)
                for number, text, _ in parsed:
                    wanted["armv7l"][text].append(f"{name}:{number}")
                open_issues.extend(f"{name}:{n} {line}" for n, line in manual)
                logs[name] = {"path": str(path), "sha256": digest(blob), "requirements": parsed, "manual": manual}
            except (OSError, ValueError, KeyError) as exc:
                logs[name] = {"path": str(path), "error": str(exc)}
                open_issues.append(f"{name} log incomplete")
    return wanted, logs, open_issues, report["repomd_sha256"]


def mirror_roots():
    if not MIRROR.is_dir() or MIRROR.resolve(strict=True) != MIRROR:
        return {arch: [] for arch in ARCHES}
    discovered = []
    for parent, dirs, files in os.walk(MIRROR, followlinks=False):
        dirs[:] = [name for name in dirs if name not in ("base", "images", "builddata", "src", "source")]
        if Path(parent).name == "repodata" and "repomd.xml" in files:
            discovered.append(Path(parent).parent)
    groups = {}
    for arch in ARCHES:
        standard = MIRROR / "repos/product" / arch / "packages"
        exact = [path for path in discovered if arch in path.relative_to(MIRROR).parts]
        flat = [path for path in discovered if not set(ARCHES).intersection(path.relative_to(MIRROR).parts)]
        groups[arch] = [standard] if standard in exact else sorted(exact or flat)
    return groups


def repository(root, wanted, rpm=None, *, repomd=None):
    checksums = {}
    index_bytes = repomd if repomd is not None else read_at(root, "repodata/repomd.xml", 2 << 20)
    need(not re.search(rb"<!\s*(?:DOCTYPE|ENTITY)\b", index_bytes, re.I), "unexpected repomd DTD")
    index = ET.fromstring(index_bytes)
    need(index.tag == RNS + "repomd", "expected repomd XML")
    primary, checksums["primary"] = metadata(root, index, "primary")
    parsed = {item: requirement(item) for item in wanted}
    caps = {value[0] for value in parsed.values() if value}
    filelists, file_error = None, None
    if any(cap.startswith("/") for cap in caps):
        try:
            filelists, checksums["filelists"] = metadata(root, index, "filelists")
        except (OSError, ValueError, AttributeError, ET.ParseError, subprocess.SubprocessError) as exc:
            file_error = str(exc)
    providers = index_packages(primary, filelists, caps)
    needs = {}
    for text, dep in parsed.items():
        if dep is None:
            needs[text] = {"status": "manual_expression", "providers": []}
            continue
        name, flag, ver = dep
        matches = []
        for pkg, package_evr, arch, provided_flag, provided_evr, path in sorted(providers[name]):
            match = rpm.matches(flag, ver, provided_flag, provided_evr) if flag else True
            matches.append([pkg, package_evr, arch, provided_flag, provided_evr, match, path])
        needs[text] = {"status": "filelists_unavailable" if name.startswith("/") and file_error else "checked",
                       "providers": matches}
    return {"status": "checked", "source": str(root), "repomd_sha256": digest(index_bytes),
            "metadata": checksums, "filelists_error": file_error, "requirements": needs}


def provider_coverage(status, providers, arch, capability):
    if status != "checked":
        return None
    eligible = {arch, "noarch"}
    if arch == "armv7l" and capability.startswith(
            ("clang-accel-x86_64-", "qemu-accel-x86_64-", "qemu-linux-user-x86_64-")):
        # Tizen publishes packages named for the x86_64 host as armv7l RPMs too.
        eligible.add("x86_64")
    matches = [row[5] for row in providers if row[2] in eligible]
    return True if True in matches else None if None in matches else False


def collect():
    wanted, logs, issues, original = requested()
    rpm = RPMVersion()
    mirrors = mirror_roots()
    repos = {}
    for arch in ARCHES:
        for label in (*REPOS, "regular-product-mirror"):
            key = f"{label}/{arch}"
            if label in REPOS:
                base, kind = REPOS[label]
                candidates = [base + f"repos/{kind}/{arch}/packages/"]
            else:
                candidates = mirrors[arch]
            if len(candidates) != 1:
                repos[key] = {"status": "unavailable", "error": "no unique retained repodata root",
                              "candidates": list(map(str, candidates))}
                continue
            try:
                entry = repository(candidates[0], wanted[arch], rpm)
                source = {"llvm-base": "base", "lite-product": "product"}.get(label)
                if source:
                    entry["matches_gbs_repomd"] = entry["repomd_sha256"] == original[f"{source}/{arch}"]
                repos[key] = entry
            except (OSError, ValueError, KeyError, AttributeError, ET.ParseError, subprocess.SubprocessError) as exc:
                repos[key] = {"status": "unavailable", "source": str(candidates[0]), "error": str(exc)}
    return {"schema": SCHEMA, "buildconf_sha256": CONF_SHA, "gbs_summary_sha256": GBS_SHA,
            "utc": datetime.now(timezone.utc).isoformat(), "logs": logs, "log_issues": issues,
            "queries": wanted, "repos": repos}


def packet(work, first):
    raw = local_read(work / "coverage.json", 8 << 20)
    encoded = base64.b64encode(zlib.compress(raw, 9)).decode()
    chunks = [encoded[i:i + 180] for i in range(0, len(encoded), 180)]
    need(1 <= first <= len(chunks), "invalid packet part")
    print(f"PACKET coverage.json encoding=zlib+base64 sha256={digest(raw)} parts={len(chunks)}")
    for i in range(first, min(len(chunks) + 1, first + 180)):
        print(f"PART {i:04d}/{len(chunks):04d} {chunks[i - 1]}")
    if first + 180 <= len(chunks):
        print(f"PACKET_NEXT_PART {first + 180}")


def main():
    need(WORK.resolve(strict=True) == WORK and WORK.is_dir(), "invalid audit workspace")
    mode = input("Lite repository coverage [audit/export] (audit): ").strip() or "audit"
    if mode == "export":
        name = input("Coverage workdir basename: ").strip()
        need(re.fullmatch(r"lite-repo-coverage-[A-Za-z0-9_-]+", name), "invalid coverage workdir")
        packet(WORK / name, int(input("First packet part (1): ").strip() or "1"))
        return
    need(mode == "audit", "unknown mode")
    result = collect()
    work = Path(tempfile.mkdtemp(prefix="lite-repo-coverage-", dir=WORK))
    (work / "coverage.json").write_bytes(json_bytes(result))
    for key, data in result["repos"].items():
        print(f"LITE_REPO {key} {data['status']} {data.get('repomd_sha256', data.get('error', ''))}")
    print(f"LITE_REPO_COVERAGE {work}")
    packet(work, 1)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, AttributeError, EOFError, ET.ParseError) as exc:
        print(f"LITE_REPO_STOP {exc}", flush=True)
        raise SystemExit(2)
