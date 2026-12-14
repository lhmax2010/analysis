"""Local two-lane Lite GBS verification from QB rosters and P4 head snapshots."""

import base64
from collections import Counter
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import io
import json
import marshal
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import tarfile
import tempfile
import time
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, ProxyHandler, build_opener
import xml.etree.ElementTree as ET
import zlib


WORKSPACE = Path("/home1/chengkai/vd-tree/workspace/temp")
INPUT_DIR = WORKSPACE / "lite-t0-20261211T133106Z"
GCC_CONF = WORKSPACE / "lite-t0b-20261211T134805Z/lite_gcc.conf"
GCC_SHA = "878e6918fe497e0575479ebca509fad16b5a7949fd45d51f97dc7657dcbe458b"
CLANG_SHA = "7513de109ccc82f96ccf984c09b0cecdbee192ae1610236a1950b6ae2d5cee65"
ARM_LIST_SHA = "1f0bc9e300ea2d95a47afd69daa0b8db77ac24c26cf4acc002b9f51cf5a0fa21"
HOST = "repos.vd.sec.samsung.net"
BASE = f"http://{HOST}/obs220/tizen-rsa/tizen-10.0-base-dev-llvm/standard/tizen-10.0-base-dev-llvm-standard_20261113.1/"
PRODUCT = f"http://{HOST}/priv/168.219.236.37:81/PRV/builds/b485/19619485/artifacts/tizen_20261211.19619485/"
FALLBACK = (f"http://{HOST}/products/tv/development/PRECEDENCE/26_Tizen_Lite/KantSU2e/"
            "TIZEN-26-Tizen-Lite-KantSU2e-RELEASE_20261117.2/")
ARCHES = ("armv7l", "x86_64")
DIAGNOSTICS = "//TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/COMMON/Profile/platform/core/dotnet/diagnostics"
ASSETS = {}  # Replaced by the workstation renderer.
MAIN_EXE = "usr/apps/org.tizen.tv-viewer/bin/tv-viewer"
SCOPE = re.compile(r"(//[^\s@#*\\]+?)/\.\.\.@([1-9][0-9]*)")
ERROR = re.compile(r"(?:\bfatal error:|\berror:|^ERROR\b|CMake Error|nothing provides|unresolvable|"
                   r"have choice for|permission denied|not found:|\*\*\*.*\bError [0-9]+)", re.I)
PROBE = """printf 'LITE_GBS_PROBE phase=PHASE optflags=%%s\\n' '%{?optflags}'
printf 'LITE_GBS_PROBE phase=PHASE toolchain=%%s\\n' '%{?_toolchain}%{!?_toolchain:<undefined>}'
printf 'LITE_GBS_PROBE phase=PHASE CC=%%s\\n' "${CC-<unset>}"
printf 'LITE_GBS_PROBE phase=PHASE CXX=%%s\\n' "${CXX-<unset>}"
printf 'LITE_GBS_PROBE phase=PHASE rpm_CC=%%s\\n' '%{?__cc}'
printf 'LITE_GBS_PROBE phase=PHASE rpm_CXX=%%s\\n' '%{?__cxx}'
"""


def need(ok, explanation):
    if not ok:
        raise ValueError(explanation)


OPERATION_ERRORS = (OSError, ValueError, KeyError, SyntaxError, subprocess.SubprocessError, tarfile.TarError)


class OperationError(ValueError):
    pass


@contextmanager
def operation(label):
    try:
        yield
    except OperationError:
        raise
    except OPERATION_ERRORS as exc:
        raise OperationError(f"{label}: {exc}") from exc


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def file_sha(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def json_blob(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def resource(name):
    return zlib.decompress(base64.b64decode(ASSETS[name], validate=True))


def roster(blob):
    text = blob.decode("utf-8-sig")
    need(not re.search(r"<!\s*(?:DOCTYPE|ENTITY)\b", text, re.I), "unexpected QB XML DTD")
    try:
        root = ET.fromstring(text)
    except ET.ParseError:
        text = re.sub(r"\A\s*<\?xml\s+[^?]*\?>", "", text, count=1)
        root = ET.fromstring("<qb>" + text + "</qb>")
    nodes = [root] if root.tag.rsplit("}", 1)[-1] == "package" else list(root)
    result = {}
    for node in nodes:
        m = SCOPE.fullmatch(node.get("revision", ""))
        need(node.tag.rsplit("}", 1)[-1] == "package" and m and
             all(p not in ("", ".", "..", "...") for p in m[1][2:].split("/")), "invalid QB package scope")
        need(m[1] not in result or result[m[1]] == m[2], "ambiguous CL in QB roster")
        result[m[1]] = m[2]
    need(result, "empty QB roster")
    return result


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError(f"unexpected repository redirect for {req.full_url}")


def fetch(url):
    with build_opener(ProxyHandler({}), NoRedirect()).open(url, timeout=45) as response:
        data = response.read((4 << 20) + 1)
    need(len(data) <= 4 << 20, f"repomd exceeds size limit: {url}")
    need(ET.fromstring(data).tag.rsplit("}", 1)[-1] == "repomd", f"invalid repomd: {url}")
    return data


def repository_inputs(work):
    def leaves(root, name):
        return {f"{name}/{arch}": root + f"repos/{name}/{arch}/packages/" for arch in ARCHES}

    def probes(urls):
        return {key: fetch(url + "repodata/repomd.xml") for key, url in urls.items()}

    base = leaves(BASE, "base")
    blobs = probes(base)
    product = leaves(PRODUCT, "product")
    try:
        product_blobs = probes(product)
        chosen = PRODUCT
    except HTTPError as exc:
        if exc.code not in (404, 410):
            raise
        product = leaves(FALLBACK, "product")
        product_blobs = probes(product)
        chosen = FALLBACK
    urls = base | product
    blobs.update(product_blobs)
    for key, data in blobs.items():
        (work / ("repomd-" + key.replace("/", "-") + ".xml")).write_bytes(data)
    return chosen, urls, {key: digest(data) for key, data in blobs.items()}


def p4_files(scope, pattern="..."):
    result = subprocess.run(["p4", "-G", "files", "-e", f"{scope}/{pattern}"],
                            cwd=WORKSPACE, capture_output=True, timeout=120)
    reader = io.BytesIO(result.stdout)
    states = []
    while reader.tell() < len(result.stdout):
        states.append(marshal.load(reader))
    errors = [r[b"data"].decode(errors="replace").strip() for r in states if r.get(b"code") == b"error"]
    if errors and all("no such file" in error.lower() for error in errors) and not result.stderr.strip():
        return []
    need(not result.returncode and not errors and not result.stderr.strip(),
         f"P4 inventory failed: {scope}: {errors or result.stderr.decode(errors='replace').strip()}")
    rows = []
    for raw in states:
        need(raw.get(b"code") == b"stat", "unexpected P4 files record")
        row = {key: raw[key.encode()].decode() for key in ("depotFile", "rev", "change", "type")}
        need(row["depotFile"].startswith(scope + "/") and all(row[key].isdigit() for key in ("rev", "change")),
             "P4 HEAD record outside requested scope or missing immutable revision")
        rows.append(row)
    return sorted(rows, key=lambda row: row["depotFile"])


def relative_depot(path):
    decoded = re.sub(r"%(23|40|2A|25)", lambda m: chr(int(m[1], 16)), path)
    parts = decoded.split("/")
    need(all(p not in ("", ".", "..", ".git") for p in parts) and "\0" not in decoded, "unsafe P4 filename")
    return Path(*parts)


def staged_file_sha(path, file_type):
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC
    with os.fdopen(os.open(path, flags), "rb") as source:
        info = os.fstat(source.fileno())
        need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_uid == os.geteuid(),
             f"expected a private, owner-held regular P4 copy: {path}")
        mode = stat.S_IMODE(info.st_mode) | stat.S_IWUSR
        if "x" in file_type.partition("+")[2] or file_type.startswith("x"):
            mode |= 0o111
        if mode != stat.S_IMODE(info.st_mode):
            os.fchmod(source.fileno(), mode)
        return hashlib.file_digest(source, "sha256").hexdigest()


def print_head(scope, dest):
    dest.mkdir()
    with operation(f"list P4 head files for {scope}"):
        rows = p4_files(scope)
        need(rows, f"no files at P4 head: {scope}")
    links = []
    for row in rows:
        path = dest / relative_depot(row["depotFile"][len(scope) + 1:])
        path.parent.mkdir(parents=True, exist_ok=True)
        need(not path.exists() and not path.is_symlink(), f"duplicate P4 destination: {path}")
        file_rev = row["depotFile"] + "#" + row["rev"]
        with operation(f"p4 print {file_rev}"):
            result = subprocess.run(["p4", "print", "-q", "-o", str(path), file_rev],
                                    cwd=WORKSPACE, capture_output=True, timeout=600)
            need(not result.returncode and not result.stderr.strip(),
                 result.stderr.decode(errors="replace").strip() or f"exit status {result.returncode}")
        if row["type"].split("+")[0] == "symlink":
            target = os.readlink(path) if path.is_symlink() else path.read_text().rstrip("\n")
            need(target and not os.path.isabs(target) and (path.parent / target).resolve().is_relative_to(dest),
                 f"symlink escapes staged source: {path}")
            path.unlink()
            links.append((path, target))
            row["sha256"] = digest(os.fsencode(target))
        else:
            with operation(f"make staged P4 copy owner-writable and hash it ({path})"):
                row["sha256"] = staged_file_sha(path, row["type"])
    for path, target in links:
        path.symlink_to(target)
        need(path.resolve().is_relative_to(dest), f"symlink escapes staged source: {path}")
    return rows


def preferred(index, names):
    by_leaf = {name: [p for p in index if p.rsplit("/", 1)[-1] == name] for name in names}
    return [by_leaf[name][0] for name in names if len(by_leaf[name]) == 1]


def spec_file(root, expected):
    files = sorted((root / "packaging").glob("*.spec"))
    matches = [p for p in files if p.stem in expected]
    need(len(matches) == 1 or not matches and len(files) == 1, f"ambiguous or missing packaging spec in {root}")
    spec = (matches or files)[0]
    need(not spec.is_symlink(), "packaging spec must be a regular file")
    return spec


def materialize_source0(root, spec):
    """Recover a tracked Source0 tree when the depot stores a tarball."""
    text = spec.read_text()
    fields = {key.lower(): value for key, value in
              re.findall(r"(?mi)^(Name|Version|Source0?)\s*:\s*(\S+)\s*$", text)}
    declared = fields.get("source0", fields.get("source", ""))
    for key in ("name", "version"):
        declared = declared.replace("%{" + key + "}", fields.get(key, ""))
    filename = declared.rsplit("/", 1)[-1]
    candidates = [directory / filename for directory in (root, spec.parent)
                  if filename and (directory / filename).is_file()]
    if not candidates:
        return {"kind": "tracked_source_tree"}
    need(len(candidates) == 1 and not candidates[0].is_symlink(), "ambiguous or linked Source0 archive")
    archive = candidates[0]
    expected = re.sub(r"\.(?:tar\.(?:gz|bz2|xz)|tgz|tar)$", "", filename)
    need(expected != filename, f"unsupported tracked Source0 format: {filename}")
    with tempfile.TemporaryDirectory(prefix="source0-", dir=root.parent) as tmp:
        tmp = Path(tmp)
        with tarfile.open(archive) as bundle:
            members = bundle.getmembers()
            need(all(".git" not in PurePosixPath(member.name).parts for member in members), "unexpected .git in Source0")
            bundle.extractall(tmp, members=members, filter="data")
        entries = list(tmp.iterdir())
        need(len(entries) == 1 and entries[0].name == expected and entries[0].is_dir()
             and not entries[0].is_symlink(), f"unexpected Source0 archive root: {filename}")
        source_root = entries[0]
        parts = sorted(source_root.iterdir())
        need(all(not (root / item.name).exists() and not (root / item.name).is_symlink()
                 for item in parts if item.name != "packaging"), f"Source0 overlaps tracked source: {filename}")
        need(not (source_root / ".git").exists(), "unexpected .git in Source0")
        receipt = {"kind": "tracked_source0_repacked_by_gbs", "source0": filename, "source0_sha256": file_sha(archive)}
        for item in parts:
            if item.name != "packaging":
                shutil.move(str(item), root / item.name)
        archive.unlink()  # This is the staged copy inside the fresh audit workdir.
    return receipt


def instrument(spec):
    text = spec.read_text()
    for phase in ("prep", "build"):
        regex = rf"(?m)^(%{phase}[ \t]*(?:#[^\n]*)?\r?\n)"
        text, count = re.subn(regex, lambda m: m[0] + PROBE.replace("PHASE", phase), text)
        need(count == 1, f"expected a unique %{phase} section in {spec.name}")
    spec.write_text(text)


def make_git(source, environment):
    common = ["git", "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false",
              "-c", "user.name=Local GBS audit", "-c", "user.email=local-gbs@localhost"]
    for args in (["init", "--quiet"], ["add", "--force", "--", "."], ["commit", "--quiet", "-m", "GBS test input"]):
        subprocess.run(common + args, cwd=source, check=True, stdout=subprocess.DEVNULL, timeout=600, env=environment)
    return subprocess.check_output(common + ["rev-parse", "HEAD"], cwd=source, text=True, env=environment).strip()


def choose_sources(arm, x86):
    library = preferred(arm, ("libmm-common", "libpng", "libffi", "zlib", "libxml2"))
    viewer = preferred(arm, ("tv-viewer-app", "org.tizen.tv-viewer"))
    native = preferred(x86, ("gcc-warning-build-env", "pkg-config", "python-accel-x86_64-armv7l",
                             "clang-accel-x86_64-armv7l"))
    native += sorted(x86.keys() - set(native))
    return {"product-lib": library, "org.tizen.tv-viewer": viewer,
            "coreclr-diagnostics": [DIAGNOSTICS] if DIAGNOSTICS in arm else [], "x86_64-package": native}


def stage(work, label, scopes, env):
    names = {"org.tizen.tv-viewer": ("org.tizen.tv-viewer", "tv-viewer-app"),
             "coreclr-diagnostics": ("coreclr-diagnostics",)}
    candidates = work / "p4" / label
    candidates.mkdir(parents=True)
    for number, scope in enumerate(scopes, 1):
        with operation(f"look up packaging spec at P4 head for {scope}"):
            specs = p4_files(scope, "packaging/*.spec")
        if not specs:
            continue
        source = candidates / str(number)
        records = print_head(scope, source)
        with operation(f"select and read staged packaging spec in {source}"):
            spec = spec_file(source, names.get(label, (scope.rsplit("/", 1)[-1],)))
            spec_text = spec.read_text()
        if label == "product-lib" and not re.search(r"%(?:\{\??optflags\}|optflags\b|cmake\b|configure\b|meson\b)", spec_text):
            continue
        if label == "coreclr-diagnostics":
            need(re.search(r"(?mi)^Version:\s*8\.0\.547301\s*$", spec_text), "coreclr P4 head is not 8.0.547301")
        with operation(f"materialize Source0 for {spec}"):
            src0 = materialize_source0(source, spec)
        if label == "org.tizen.tv-viewer":
            need(re.search(r"\bcmake\b|%cmake", spec_text, re.I) or next(source.rglob("CMakeLists.txt"), None),
                 "expected tv-viewer CMake sources")
        relative = spec.relative_to(source)
        with operation(f"instrument staged spec {spec}"):
            instrument(spec)
        with operation(f"create local staged Git snapshot in {source}"):
            commit = make_git(source, env)
        result = {"scope": scope, "spec": str(relative), "p4_head_files": len(records),
                  "p4_head_max_cl": max(int(r["change"]) for r in records), "local_commit": commit, **src0}
        ledger = candidates / f"{number}-head.json"
        with operation(f"write and hash staged P4 inventory {ledger}"):
            ledger.write_bytes(json_blob(records))
            result["p4_head_receipt_sha256"] = file_sha(ledger)
        return source, result
    raise ValueError(f"no qualifying P4 head project for {label} in the Lite roster")


def artifact_logs(root):
    logs = sorted((root / "local/repos").glob("**/logs/**/*log*"))
    logs += sorted((root / "local/BUILD-ROOTS").glob("*/.build.log"))
    return [p for p in logs if p.is_file()]


def extract_build_evidence(logs):
    values = {}
    first = None
    cmake = {}
    coreclr_warning = False
    for log in logs:
        with log.open(errors="replace") as stream:
            for raw in stream:
                line = re.sub(r"^\[\s*\d+(?:\.\d+)?s\]\s*", "", raw.strip())
                if first is None and ERROR.search(line):
                    first = {"line": line[:500], "log": str(log)}
                if "SOSEHInfo" in line and "nontrivial-memcall" in line:
                    coreclr_warning = True
                match = re.fullmatch(r"LITE_GBS_PROBE phase=(prep|build) (.+)", line)
                if match:
                    key, _, value = match[2].partition("=")
                    values.setdefault(match[1], {})[key] = value
                cache = re.fullmatch(r"(CMAKE_(?:C|CXX)_COMPILER):[^=]+=(.+)", line)
                if cache:
                    cmake[cache[1]] = cache[2]
    for phase in values.values():
        if "optflags" in phase:
            phase["mthumb_count"] = phase["optflags"].split().count("-mthumb")
    return first, values, cmake, coreclr_warning


def rpm_artifacts(root):
    return sorted(set((root / "local/repos").glob("**/RPMS/**/*.rpm")) |
                  set((root / "local/repos").glob("**/SRPMS/**/*.rpm")))


def rpm_members(rpm):
    return subprocess.check_output(["rpm", "-qpl", str(rpm)], text=True, timeout=120).splitlines()


def member_name(name):
    return name.removeprefix("./").lstrip("/")


def cpio_member(archive, requested, dest):
    with archive.open("rb") as stream:
        while True:
            header = stream.read(110)
            need(len(header) == 110 and header[:6] in (b"070701", b"070702"), "invalid RPM cpio header")
            fields = [int(header[pos:pos + 8], 16) for pos in range(6, 110, 8)]
            size, namesize = fields[6], fields[11]
            need(1 <= namesize <= 65536, "invalid RPM cpio pathname")
            name = stream.read(namesize)
            need(len(name) == namesize and name.endswith(b"\0"), "invalid RPM cpio member name")
            name = member_name(os.fsdecode(name[:-1]))
            stream.seek((-110 - namesize) % 4, os.SEEK_CUR)
            if name == "TRAILER!!!":
                return False
            if name != requested:
                stream.seek(size + (-size) % 4, os.SEEK_CUR)
                continue
            if not stat.S_ISREG(fields[1]) or not size:
                return False
            with dest.open("xb") as out:
                remaining = size
                while remaining:
                    block = stream.read(min(remaining, 1 << 20))
                    need(block, "short RPM cpio payload")
                    out.write(block)
                    remaining -= len(block)
            return True


def unpack_one(rpm, name, dest):
    with tempfile.NamedTemporaryFile(dir=dest.parent) as scratch:
        subprocess.run(["rpm2cpio", str(rpm)], stdout=scratch, check=True, timeout=300)
        return cpio_member(Path(scratch.name), name, dest)


def readelf(path, flags):
    return subprocess.check_output(["readelf", flags, str(path)], text=True, stderr=subprocess.DEVNULL, timeout=60)


def build_id(path):
    match = re.search(r"Build ID:\s*([0-9a-f]+)", readelf(path, "-nW"))
    return match[1] if match else None


def classify_sections(sections, symbols):
    # Cover executable PROGBITS sections. Count labels by span to avoid
    # treating a high number of small Thumb veneers as a Thumb binary.
    executable = {}
    for line in sections.splitlines():
        match = re.match(r"\s*\[\s*(\d+)\]\s+\S+\s+PROGBITS\s+([0-9a-fA-F]+)\s+"
                         r"[0-9a-fA-F]+\s+([0-9a-fA-F]+)\s+[0-9a-fA-F]+\s+([A-Z]+)", line)
        if match and "X" in match[4] and int(match[3], 16):
            executable[match[1]] = (int(match[2], 16), int(match[3], 16))
    mappings = {index: {} for index in executable}
    for line in symbols.splitlines():
        match = re.match(r"\s*\d+:\s+([0-9a-fA-F]+)\s+\d+\s+\S+\s+\S+\s+\S+\s+(\d+)\s+\$([atd])(?:\.\S+)?\s*$", line)
        if not match or match[2] not in executable:
            continue
        address = int(match[1], 16)
        begin, size = executable[match[2]]
        if begin <= address < begin + size:
            mappings[match[2]].setdefault(address, set()).add(match[3])
    counts = Counter()
    for index, (begin, size) in executable.items():
        markers = sorted(mappings[index].items())
        stop = begin + size
        counts["unmapped"] += (markers[0][0] if markers else stop) - begin
        for (start, modes), (end, _) in zip(markers, markers[1:] + [(stop, ())]):
            counts[next(iter(modes)) if len(modes) == 1 else "ambiguous"] += end - start
    total = counts["a"] + counts["t"]
    if not total:
        return None
    return {"status": "mapped", "instruction_mode": "mixed" if counts["a"] and counts["t"] else
            "ARM" if counts["a"] else "Thumb", "arm_bytes": counts["a"], "thumb_bytes": counts["t"],
            "mapping_data_bytes": counts["d"], "unmapped_bytes": counts["unmapped"],
            "ambiguous_bytes": counts["ambiguous"], "arm_share_of_mapped_instructions": round(counts["a"] / total, 6)}


def viewer_isa(rpms, out, root):
    members = {}
    for rpm in rpms:
        if not rpm.name.endswith((".src.rpm", ".nosrc.rpm")):
            members[rpm] = [member_name(path) for path in rpm_members(rpm)]
    hits = [(rpm, name) for rpm, names in members.items() for name in names
            if name == MAIN_EXE or name.endswith("/org.tizen.tv-viewer/bin/tv-viewer")]
    need(len(hits) == 1, f"expected one installed tv-viewer main binary, found {len(hits)}")
    rpm, installed = hits[0]
    elf = out / "tv-viewer.elf"
    need(unpack_one(rpm, installed, elf), "main binary is missing from the RPM cpio payload")
    need(re.search(r"Machine:\s+ARM\s*$", readelf(elf, "-hW"), re.M), "expected a 32-bit ARM ELF")
    original_id = build_id(elf)
    mapped = classify_sections(readelf(elf, "-SW"), readelf(elf, "-Ws"))
    basis = "installed ELF"
    checked = out / "tv-viewer-symbols"
    checked.mkdir()
    if mapped is None and original_id:
        candidates = [p for p in (root / "local/BUILD-ROOTS").glob("*/home/*/rpmbuild/BUILD/**/tv-viewer")
                      if p.is_file() and not p.is_symlink()]
        for package, names in members.items():
            for name in names:
                if not re.search(r"/tv-viewer(?:-[^/]+)?\.debug$", name):
                    continue
                debug = checked / f"{len(candidates)}.debug"
                if unpack_one(package, name, debug):
                    candidates.append(debug)
        for candidate in candidates:
            try:
                if build_id(candidate) != original_id:
                    continue
                # Debug-only ELFs can mark code sections NOBITS. The linked
                # section addresses and sizes come from the installed ELF.
                # Use the candidate's sections when it is a full unstripped ELF.
                mapped = classify_sections(readelf(candidate, "-SW"), readelf(candidate, "-Ws"))
                if mapped is None:
                    sec = readelf(candidate, "-SW")
                    sec = re.sub(r"(\]\s+\S+\s+)NOBITS(\s+\S+\s+\S+\s+\S+\s+\S+\s+[A-Z]*X[A-Z]*)",
                                 r"\1PROGBITS\2", sec)
                    mapped = classify_sections(sec, readelf(candidate, "-Ws"))
                if mapped:
                    basis = str(candidate)
                    break
            except subprocess.SubprocessError:
                continue
    identity = {"installed_path": "/" + installed, "rpm": rpm.name, "build_id": original_id, "sha256": file_sha(elf)}
    return dict(identity, **mapped, mapping_source=basis) if mapped else dict(
        identity, status="unavailable", reason="no ARM/Thumb mapping symbols with matching build ID")


def exec_metadata(worktree, config, buildconf, root, arch, spec, log, env):
    argv = ["gbs", "-c", str(config), "build", "-A", arch, "-B", str(root), "-D", str(buildconf),
            "--threads", "1", "--spec", Path(spec).name, "--fallback-to-native"]
    started = time.monotonic()
    with log.open("xb") as output:
        output.write((json.dumps(argv) + "\n").encode())
        output.flush()
        exit_code = subprocess.run(argv, cwd=worktree, env=env, stdout=output, stderr=subprocess.STDOUT).returncode
    return exit_code, round(time.monotonic() - started, 3)


def config_text(arch, urls):
    return ("[general]\nprofile = profile.lite\n"
            "[profile.lite]\nrepos = repo.product, repo.base\n"
            "[repo.product]\nurl = " + urls[f"product/{arch}"] + "\n"
            "[repo.base]\nurl = " + urls[f"base/{arch}"] + "\n")


def build_one(work, variant, lane, arch, source, src, config, env):
    here = work / "runs" / variant / lane
    local = here / "package"
    root = here / "GBS-ROOT"
    conf = work / f"{lane}.conf"
    log = here / "gbs.log"
    job_env = env.copy()
    with operation(f"prepare local GBS lane in {here}"):
        here.mkdir(parents=True)
        shutil.copytree(source, local, symlinks=True)
        for key, subdir in (("TMPDIR", "tmp"), ("XDG_CACHE_HOME", "cache"), ("NUGET_PACKAGES", "nuget"),
                            ("DOTNET_CLI_HOME", "dotnet")):
            directory = here / subdir
            directory.mkdir()
            job_env[key] = str(directory)
    print(f"GBS_START {variant} {lane} {arch} {src['scope']} log={log}", flush=True)
    with operation(f"run GBS build ({log})"):
        code, seconds = exec_metadata(local, config, conf, root, arch, src["spec"], log, job_env)
    with operation(f"read GBS build evidence in {root}"):
        paths = rpm_artifacts(root)
        first, probes, cmake, diagnostic = extract_build_evidence([*artifact_logs(root), log])
        for cache in (root / "local/BUILD-ROOTS").glob("*/home/*/rpmbuild/BUILD/**/CMakeCache.txt"):
            for line in cache.read_text(errors="replace").splitlines():
                match = re.match(r"(CMAKE_(?:C|CXX)_COMPILER):[^=]+=(.+)", line)
                if match:
                    cmake.setdefault(match[1], match[2])
        rpms = [{"file": p.name, "bytes": p.stat().st_size} for p in paths]
    has_binary = any(not p.name.endswith((".src.rpm", ".nosrc.rpm")) for p in paths)
    row = {"package": variant, "lane": lane, "arch": arch, "scope": src["scope"],
           "status": "pass" if code == 0 and has_binary else "fail", "exit_code": code, "build_seconds": seconds,
           "first_error": first, "in_root": probes, "cmake_compilers": cmake, "sos_memcall_diagnostic": diagnostic,
           "log": str(log), "rpms": rpms}
    if code == 0 and not has_binary and first is None:
        row["first_error"] = {"line": "GBS returned success without a binary RPM", "log": str(log)}
    if code != 0 and first is None:
        row["first_error"] = {"line": f"GBS exited {code} without a recognized diagnostic", "log": str(log)}
    if variant == "org.tizen.tv-viewer" and has_binary:
        try:
            row["viewer_isa"] = viewer_isa(paths, here, root)
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            row["viewer_isa"] = {"status": "unavailable", "reason": str(exc)[:300]}
    return row


def summary_packet(work, report):
    data = json_blob(report)
    (work / "summary.json").write_bytes(data)
    encoded = base64.b64encode(zlib.compress(data, 9)).decode()
    chunks = [encoded[i:i + 160] for i in range(0, len(encoded), 160)]
    (work / "summary.zlib-base64.txt").write_text("\n".join(chunks) + "\n")
    print(f"GBS_PACKET sha256={digest(data)} parts={len(chunks)} summary={work}/summary.json")
    if len(chunks) <= 240:
        for number, chunk in enumerate(chunks, 1):
            print(f"PART {number:04d}/{len(chunks):04d} {chunk}")
    else:
        print("GBS_PACKET_RETAINED", work / "summary.zlib-base64.txt")


def source_rosters():
    prefix = "hq_alt_19619485__full_package_tizen_20261211.19619485_"
    arm_path = INPUT_DIR / (prefix + "armv7l.xml")
    if not arm_path.is_file():
        matches = [path for path in INPUT_DIR.glob("hq_alt_19619485__*armv7l.xml")
                   if path.is_file() and file_sha(path) == ARM_LIST_SHA]
        need(len(matches) == 1, "expected one hash-matched GCC armv7l full list in the retained QB directory")
        arm_path = matches[0]
    x86_path = INPUT_DIR / (prefix + "x86_64.xml")
    arm, x86 = arm_path.read_bytes(), x86_path.read_bytes()
    need(digest(arm) == ARM_LIST_SHA, "armv7l QB full list differs from the PM-pinned 19619485 input")
    need(len(x86) == 5377, "unexpected byte count for the x86_64 QB full list")
    indexes = roster(arm), roster(x86)
    return indexes, {arch: {"path": str(path), "sha256": digest(blob), "paths": len(index), "bytes": len(blob)}
                     for arch, path, blob, index in zip(ARCHES, (arm_path, x86_path), (arm, x86), indexes)}


def prepare_patched(work, source, patch_bytes, env):
    fixed = work / "coreclr-patched"
    patch_path = work / "fix-clang22-disasm-nontrivial-memcall.patch"
    with operation(f"copy staged source for the SOS patch in {fixed}"):
        shutil.copytree(source, fixed, symlinks=True)
    with operation(f"write staged SOS patch {patch_path}"):
        with patch_path.open("xb") as file:
            file.write(patch_bytes)
    for label, args in (("check staged SOS patch", ["--check"]), ("apply staged SOS patch", [])):
        with operation(f"{label} {patch_path}"):
            result = subprocess.run(["git", "apply", *args, "-p1", str(patch_path)], cwd=fixed,
                                    env=env, timeout=60, capture_output=True, text=True)
            need(result.returncode == 0, result.stderr.strip() or f"git apply exited {result.returncode}")
    with operation(f"commit local SOS-patched GBS input in {fixed}"):
        commit = make_git(fixed, env)
    return fixed, commit


def evaluate_matrix(rows):
    issues = []
    for row in rows:
        label = row["package"] + "/" + row["lane"]
        if row["status"] == "blocked":
            issues.append(label + " blocked")
            continue
        if row["package"] == "coreclr-unpatched":
            if row["lane"] == "Clang" and (row["status"] != "fail" or not row["sos_memcall_diagnostic"]):
                issues.append(label + " did not reproduce the expected diagnostic")
            if row["lane"] == "GCC" and row["status"] == "fail" and not row["sos_memcall_diagnostic"]:
                issues.append(label + " failed with a different diagnostic")
        elif row["status"] != "pass":
            issues.append(label + " failed")
        if row["status"] == "pass":
            probe = row["in_root"].get("build", {})
            if not probe.get("optflags") or not all(field in probe for field in ("toolchain", "CC", "CXX")):
                issues.append(label + " is missing build-root evidence")
        if row["package"] == "org.tizen.tv-viewer" and row["status"] == "pass":
            if row.get("viewer_isa", {}).get("status") != "mapped":
                issues.append(label + " lacks linked ARM/Thumb coverage")
    return issues


def audit(work, gcc, clang, patch_bytes, indexes, roster_receipt):
    (work / "GCC.conf").write_bytes(gcc)
    (work / "Clang.conf").write_bytes(clang)
    report = {"base_repo": BASE, "buildconf_sha256": {"GCC": digest(gcc), "Clang": digest(clang)},
              "patch_sha256": digest(patch_bytes), "qb_rosters": roster_receipt, "lanes": [],
              "inputs": {}, "concurrent_gbs_jobs": 1}
    env = os.environ.copy()
    for key in ("CC", "CXX", "CFLAGS", "CXXFLAGS", "CPPFLAGS", "LDFLAGS", "MAKEFLAGS"):
        env.pop(key, None)
    for key in ("no_proxy", "NO_PROXY"):
        env[key] = ",".join(part for part in (env.get(key), HOST) if part)
    env.update(LC_ALL="C", CCACHE_DISABLE="1")
    try:
        selected, urls, repomd = repository_inputs(work)
        report.update(product_repo=selected, repository_urls=urls, repomd_sha256=repomd)
        for arch in ARCHES:
            (work / f"gbs-{arch}.conf").write_text(config_text(arch, urls))
        staging = choose_sources(*indexes)
        for label, scopes in staging.items():
            arch = "x86_64" if label == "x86_64-package" else "armv7l"
            variants = ["coreclr-unpatched", "coreclr-patched"] if label == "coreclr-diagnostics" else [label]
            try:
                with operation(f"stage P4 sources for {label}"):
                    source, source_metadata = stage(work, label, scopes, env)
                    report["inputs"][label] = dict(source_metadata, qb_published_cl=indexes[ARCHES.index(arch)][source_metadata["scope"]])
                jobs = {variants[0]: (source, source_metadata)}
                if label == "coreclr-diagnostics":
                    try:
                        fixed, fixed_commit = prepare_patched(work, source, patch_bytes, env)
                        jobs[variants[1]] = (fixed, dict(source_metadata, local_commit=fixed_commit))
                        report["inputs"]["coreclr-patched"] = {"local_commit": fixed_commit}
                    except OperationError as exc:
                        jobs[variants[1]] = str(exc)
            except OperationError as exc:
                jobs = dict.fromkeys(variants, str(exc))
            for variant in variants:
                for lane in ("GCC", "Clang"):
                    job = jobs[variant]
                    if isinstance(job, str):
                        row = {"package": variant, "lane": lane, "arch": arch, "status": "blocked", "reason": job[:750]}
                    else:
                        source, src = job
                        try:
                            with operation(f"collect GBS result for {variant}/{lane}"):
                                row = build_one(work, variant, lane, arch, source, src, work / f"gbs-{arch}.conf", env)
                        except OperationError as exc:
                            row = {"package": variant, "lane": lane, "arch": arch, "status": "blocked",
                                   "scope": src["scope"], "reason": str(exc)[:750]}
                    report["lanes"].append(row)
                    print(f"GBS_RESULT {variant} {lane} {row['status']} {row.get('build_seconds', '')}", flush=True)
        final = {key: digest(fetch(url + "repodata/repomd.xml")) for key, url in urls.items()}
        report["repository_metadata_unchanged"] = final == repomd
        report["final_repomd_sha256"] = final
    except (OSError, ValueError, KeyError, SyntaxError, subprocess.SubprocessError) as exc:
        report["audit_error"] = str(exc)
    report["verification_issues"] = evaluate_matrix(report["lanes"])
    summary_packet(work, report)
    if "audit_error" in report or not report.get("repository_metadata_unchanged"):
        return 2
    return 3 if report["verification_issues"] else 0


def export_summary():
    run = input("GBS audit directory basename: ").strip()
    need(re.fullmatch(r"lite-gbs-verify-[A-Za-z0-9._-]+", run), "invalid GBS audit basename")
    work = WORKSPACE / run
    need(work.resolve(strict=True) == work and work.is_dir(), "invalid GBS audit directory")
    path = work / "summary.zlib-base64.txt"
    need(path.is_file() and not path.is_symlink(), "summary packet does not exist")
    lines = path.read_text().splitlines()
    part = int(input("Numbered packet part: ").strip())
    need(1 <= part <= len(lines), "packet part out of range")
    print(f"PART {part:04d}/{len(lines):04d} {lines[part - 1]}")
    return 0


def main():
    need(WORKSPACE.resolve(strict=True) == WORKSPACE and WORKSPACE.is_dir(), "invalid Native workspace")
    action = input("Lite local GBS [build / export] (build): ").strip() or "build"
    if action == "export":
        return export_summary()
    need(action == "build", "unknown action")
    need(input("Confirm operator has completed p4 login [yes]: ").strip() == "yes", "P4 confirmation required")
    for program in ("p4", "gbs", "git", "rpm", "rpm2cpio", "readelf"):
        need(shutil.which(program), f"required command missing: {program}")
    gcc, clang, patch_bytes = GCC_CONF.read_bytes(), resource("clang"), resource("disasm_patch")
    need(digest(gcc) == GCC_SHA and digest(clang) == CLANG_SHA, "pinned build.conf SHA-256 mismatch")
    need(b"-D_FILE_OFFSET_BITS=64" not in clang, "candidate violates the PM flag decision")
    need(digest(patch_bytes) == ASSETS["disasm_sha256"], "embedded SOS patch SHA-256 mismatch")
    indexes, roster_receipt = source_rosters()
    subprocess.run(["p4", "login", "-s"], cwd=WORKSPACE, timeout=30, check=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    work = Path(tempfile.mkdtemp(dir=WORKSPACE, prefix=f"lite-gbs-verify-{timestamp}-"))
    print(f"GBS_WORKDIR {work}", flush=True)
    return audit(work, gcc, clang, patch_bytes, indexes, roster_receipt)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (EOFError, OSError, ValueError, KeyError, SyntaxError, subprocess.SubprocessError) as exc:
        print(f"LITE_GBS_STOP {exc}", flush=True)
        raise SystemExit(2)
