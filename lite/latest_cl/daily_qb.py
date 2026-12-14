"""Snapshot an unpinned Lite base and compare two QB-resolved source lists."""

import argparse
import base64
from contextlib import contextmanager
import csv
from datetime import date, datetime, timedelta, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import sys
import xml.etree.ElementTree as ET
import zlib


NATIVE_ROOT = Path("/home1/chengkai/vd-tree/manifest/lite")
LIMIT = 32 << 20
SCHEMA = "lite-latest-cl-v1"
UTC_STAMP = re.compile(r"[0-9]{8}T[0-9]{6}\.[0-9]{6}Z")
SHELF_REV = re.compile(r"(//[^\s@#*\\\x00-\x1f\x7f]+/\.\.\.)@([1-9][0-9]*)")
BASE_NAME = "base-manifest.txt"
DIFF_NAME = "base-diff.tsv"
PAIR_NAME = "qb-pair.tsv"
REPORT_NAME = "receipt.json"
EXPORTS = {BASE_NAME, DIFF_NAME, PAIR_NAME, REPORT_NAME}
DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def json_bytes(data):
    return (json.dumps(data, indent=2, sort_keys=True) + "\n").encode()


def table(fields, rows):
    output = io.StringIO(newline="")
    writer = csv.writer(output, delimiter="\t", lineterminator="\n")
    writer.writerow(fields)
    writer.writerows(rows)
    return output.getvalue().encode()


def bounded_read(fd, label):
    with os.fdopen(fd, "rb") as stream:
        need(stat.S_ISREG(os.fstat(stream.fileno()).st_mode), f"not a regular file: {label}")
        blob = stream.read(LIMIT + 1)
    need(len(blob) <= LIMIT, f"file exceeds {LIMIT} bytes: {label}")
    return blob


def qb_read(path):
    # An input symlink is allowed. Nonblocking open avoids hanging on a FIFO.
    return bounded_read(os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_CLOEXEC), path)


def valid_scope(scope):
    return (scope.startswith("//") and scope.endswith("/...")
            and re.fullmatch(r"//[^\s@#*\\\x00-\x1f\x7f]+/\.\.\.", scope) is not None
            and all(p not in ("", ".", "..", "...") for p in scope[2:-4].split("/")))


def package_index(blob):
    """Accept an XML container or a sequence of top-level package elements."""
    text = blob.decode("utf-8-sig")
    need(not re.search(r"<!\s*(?:DOCTYPE|ENTITY)\b", text, re.I), "DTD/entity declarations are not accepted")
    try:
        root = ET.fromstring(text)
    except ET.ParseError:
        body = re.sub(r"\A\s*<\?xml\s+[^?]*\?>", "", text, count=1)
        root = ET.fromstring("<qb-package-list>" + body + "</qb-package-list>")

    def local(node):
        return node.tag.rsplit("}", 1)[-1]

    is_package = local(root) == "package"
    nodes = [root] if is_package else list(root)
    need(nodes and (is_package or not (root.text or "").strip()), "QB input has no package records or unexpected text")
    rows = {}
    for number, node in enumerate(nodes, 1):
        need(local(node) == "package" and not len(node) and not (node.text or "").strip()
             and not (node.tail or "").strip(), f"invalid package element #{number}")
        revision = node.get("revision", "")
        match = SHELF_REV.fullmatch(revision)
        need(match and valid_scope(match[1]), f"invalid depot revision in package #{number}: {revision!r}")
        rows.setdefault(match[1], set()).add(match[2])
    counts = {
        "input_lines": len(blob.splitlines()),
        "package_elements": len(nodes),
        "unique_paths": len(rows),
        "deduplicated_package_rows": len(nodes) - len(rows),
        "paths_with_conflicting_cls": sum(len(values) > 1 for values in rows.values()),
    }
    return rows, counts


def input_index(path):
    raw = qb_read(path)
    index, counts = package_index(raw)
    return index, {"path": str(path.absolute()), "bytes": len(raw), "sha256": sha(raw), **counts}


def base_bytes(index):
    return ("\n".join(sorted(index)) + "\n").encode()


def read_archived_base(blob):
    scopes = blob.decode().splitlines()
    need(scopes and all(valid_scope(p) for p in scopes) and blob == base_bytes(set(scopes)),
         "previous base manifest is not in canonical sorted, unique unpinned form")
    return set(scopes)


def compare(gcc, llvm):
    fields = ("path", "status", "gcc_resolved_cl", "llvm_resolved_cl", "input_cl_conflict")
    counts = dict(gcc_only=0, llvm_only=0, different_cl=0, same_cl=0, conflicting_cl=0, conflicting_input_paths=0)
    rows = []
    for path in sorted(gcc.keys() | llvm.keys()):
        left, right = gcc.get(path, set()), llvm.get(path, set())
        conflict = len(left) > 1 or len(right) > 1
        if conflict:
            counts["conflicting_input_paths"] += 1
        state = ("llvm_only" if not left else "gcc_only" if not right
                 else "different_cl" if left != right else "conflicting_cl" if conflict else "same_cl")
        counts[state] += 1
        if state == "same_cl":
            continue
        key = lambda values: ",".join(sorted(values, key=lambda s: (len(s), s)))
        rows.append((path, state, key(left), key(right), int(conflict)))
    return table(fields, rows), dict(counts, sources_match=not rows)


@contextmanager
def open_output(root, create_lite=False):
    """Walk directory descriptors without following any symlink, even above Lite."""
    need(root.is_absolute() and root.name == "lite" and ".." not in root.parts, "invalid Lite output root")
    directory = os.open("/", DIR_FLAGS)
    try:
        for part in root.parent.parts[1:]:
            child = os.open(part, DIR_FLAGS, dir_fd=directory)
            os.close(directory)
            directory = child
        if create_lite:
            try:
                os.mkdir("lite", 0o700, dir_fd=directory)
            except FileExistsError:
                pass
        child = os.open("lite", DIR_FLAGS, dir_fd=directory)
        os.close(directory)
        directory = child
        yield directory
    finally:
        os.close(directory)


def archived_file(directory, name):
    return bounded_read(os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC,
                                dir_fd=directory), name)


def stamp(now):
    need(now.tzinfo is not None, "the snapshot clock must be timezone-aware")
    return utc(now).strftime("%Y%m%dT%H%M%S.%fZ")


def utc(now):
    return now.astimezone(timezone.utc)


def previous_base(directory, today):
    cutoff = today.strftime("%Y%m%d")
    names = (name for name in os.listdir(directory) if UTC_STAMP.fullmatch(name) and name[:8] < cutoff)
    for name in sorted(names, reverse=True):
        snapshot = os.open(name, DIR_FLAGS, dir_fd=directory)
        try:
            try:
                receipt = json.loads(archived_file(snapshot, REPORT_NAME))
            except FileNotFoundError:
                continue  # A partial run never becomes a reference baseline.
            need(receipt["schema"] == SCHEMA and receipt["snapshot_utc"] == name,
                 f"invalid previous-day receipt: {name}")
            if "base" not in receipt:
                continue  # Pair-only audit.
            blob = archived_file(snapshot, BASE_NAME)
            need(sha(blob) == receipt["base"]["sha256"], f"previous-day base SHA-256 mismatch: {name}")
            prior = read_archived_base(blob)
            need(len(prior) == receipt["base"]["lines"], f"previous-day base line count mismatch: {name}")
            prior_day = datetime.strptime(name[:8], "%Y%m%d").date()
            return prior_day, name, prior
        finally:
            os.close(snapshot)
    return today - timedelta(days=1), None, None


def base_diff(directory, today, current):
    ref_day, reference, prior = previous_base(directory, today)
    added = sorted(current - prior) if prior is not None else []
    removed = sorted(prior - current) if prior is not None else []
    info = {"previous_utc_day": ref_day.isoformat(), "previous_snapshot_utc": reference,
            "status": "compared" if prior is not None else "no_previous_day_baseline",
            "added": len(added) if prior is not None else None,
            "removed": len(removed) if prior is not None else None}
    return table(("change", "path"), [("added", p) for p in added] + [("removed", p) for p in removed]), info


def create_snapshot(root, name, files):
    # No rename, no truncate and no deletion. Reserve once and publish the receipt last.
    os.mkdir(name, 0o700, dir_fd=root)
    directory = os.open(name, DIR_FLAGS, dir_fd=root)
    try:
        for filename, blob in files.items():
            fd = os.open(filename, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC,
                         0o600, dir_fd=directory)
            with os.fdopen(fd, "wb") as stream:
                stream.write(blob)
                stream.flush()
                os.fsync(stream.fileno())
        os.fsync(directory)
    except OSError as exc:
        raise OSError(f"incomplete snapshot {name}: {exc}") from exc
    finally:
        os.close(directory)


def run(root, now, gcc_path, llvm_path=None, make_base=True, pair_day=None, gcc_x86_path=None):
    today = utc(now).date()
    name = stamp(now)
    need(make_base or llvm_path is not None, "nothing requested")
    need(make_base or gcc_x86_path is None, "x86_64 input requires a base snapshot")
    gcc, gcc_meta = input_index(gcc_path)
    files = {}
    receipt = {"schema": SCHEMA, "snapshot_utc": name, "utc_day": today.isoformat(),
               "inputs": {"gcc": gcc_meta}}
    x86 = None
    if gcc_x86_path is not None:
        x86, x86_meta = input_index(gcc_x86_path)
        receipt["inputs"]["gcc_x86_64"] = x86_meta
    if llvm_path is not None:
        llvm, llvm_meta = input_index(llvm_path)
        receipt["inputs"]["llvm"] = llvm_meta
        files[PAIR_NAME], receipt["pair"] = compare(gcc, llvm)
        receipt["pair"]["operator_asserted_qb_utc_day"] = (pair_day or today).isoformat()
        receipt["pair"]["qb_day_verified_from_file"] = False
    with open_output(root, create_lite=True) as directory:
        if make_base:
            current = set(gcc)
            if x86 is not None:
                current.update(x86)
            files[BASE_NAME] = base_bytes(current)
            receipt["base"] = {"lines": len(current), "sha256": sha(files[BASE_NAME])}
            if x86 is not None:
                receipt["base"]["per_arch_unique_paths"] = {"armv7l": len(gcc), "x86_64": len(x86)}
                receipt["base"]["paths_shared_by_both_arches"] = len(gcc.keys() & x86.keys())
            files[DIFF_NAME], receipt["base_diff"] = base_diff(directory, today, current)
        receipt["report_sha256"] = {path: sha(blob) for path, blob in files.items()}
        files[REPORT_NAME] = json_bytes(receipt)
        create_snapshot(directory, name, files)
    return name, files, receipt


def packet(blob, label, part=None):
    payload = base64.b64encode(zlib.compress(blob, 9)).decode()
    chunks = [payload[i:i + 160] for i in range(0, len(payload), 160)]
    need(part is None or 1 <= part <= len(chunks), f"invalid packet part (1–{len(chunks)})")
    print(f"PACKET {label} encoding=zlib+base64 sha256={sha(blob)} parts={len(chunks)}")
    if part is None and len(chunks) > 180:
        print("PACKET_RETAINED use export and select an individual part with this same command")
        return
    for number in ([part] if part is not None else range(1, len(chunks) + 1)):
        print(f"PART {number:04d}/{len(chunks):04d} {chunks[number - 1]}")


def export(root, name, filename, part=None):
    need(UTC_STAMP.fullmatch(name) and filename in EXPORTS, "invalid snapshot or report name")
    with open_output(root) as directory:
        snapshot = os.open(name, DIR_FLAGS, dir_fd=directory)
        try:
            raw_receipt = archived_file(snapshot, REPORT_NAME)
            receipt = json.loads(raw_receipt)
            need(receipt["schema"] == SCHEMA and receipt["snapshot_utc"] == name, "invalid archive receipt")
            if filename == REPORT_NAME:
                blob = raw_receipt
            else:
                blob = archived_file(snapshot, filename)
                need(sha(blob) == receipt["report_sha256"][filename], f"archive SHA-256 mismatch: {filename}")
        finally:
            os.close(snapshot)
    packet(blob, f"{name}/{filename}", part)


def announce(root, name, files, receipt):
    print(f"SNAPSHOT {root / name}")
    for lane, meta in receipt["inputs"].items():
        print(f"INPUT {lane} sha256={meta['sha256']} lines={meta['input_lines']} "
              f"packages={meta['package_elements']} unique_paths={meta['unique_paths']} "
              f"deduped={meta['deduplicated_package_rows']} conflicting={meta['paths_with_conflicting_cls']}")
    payload = {}
    if "base" in receipt:
        print(f"BASE output_lines={receipt['base']['lines']} sha256={receipt['base']['sha256']}")
        if "per_arch_unique_paths" in receipt["base"]:
            print("BASE_ARCHES", json.dumps(receipt["base"]["per_arch_unique_paths"], sort_keys=True))
        print("BASE_DIFF", json.dumps(receipt["base_diff"], sort_keys=True))
        payload[DIFF_NAME] = files[DIFF_NAME].decode()
    if "pair" in receipt:
        print("QB_PAIR", json.dumps(receipt["pair"], sort_keys=True))
        payload[PAIR_NAME] = files[PAIR_NAME].decode()
    packet(json_bytes(payload), "change-reports")
    return 3 if "pair" in receipt and not receipt["pair"]["sources_match"] else 0


def absolute_input(value):
    path = Path(value)
    if not path.is_absolute():
        raise ValueError("enter an absolute path to the local QB full package list")
    return path


def interactive():
    modes = ("base", "base-x86", "both", "both-x86", "pair", "export")
    mode = input(f"Lite latest CL [{' / '.join(modes)}] (base): ").strip() or "base"
    need(mode in modes, "unknown mode")
    if mode == "export":
        name = input("UTC snapshot directory name: ").strip()
        filename = input("Report filename: ").strip()
        part = input("Numbered packet part (blank for all if small): ").strip()
        export(NATIVE_ROOT, name, filename, int(part) if part else None)
        return 0
    gcc = absolute_input(input("Absolute GCC Lite QB full package-list path: ").strip())
    x86 = None
    if mode in ("base-x86", "both-x86"):
        x86 = absolute_input(input("Absolute GCC Lite x86_64 QB full package-list path: ").strip())
    llvm, pair_day = None, None
    if mode in ("both", "both-x86", "pair"):
        llvm = absolute_input(input("Absolute LLVM Lite QB full package-list path: ").strip())
        day = input("Confirm the common QB UTC date (YYYY-MM-DD): ").strip()
        need(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", day), "enter the common QB UTC date")
        pair_day = date.fromisoformat(day)
    result = run(NATIVE_ROOT, datetime.now(timezone.utc), gcc, llvm, mode != "pair", pair_day, x86)
    return announce(NATIVE_ROOT, *result)


if __name__ == "__main__":
    try:
        need(sys.version_info[:2] == (3, 12), "use Native /usr/bin/python3 (Python 3.12)")
        parser = argparse.ArgumentParser(description=__doc__)
        parser.parse_args()
        sys.exit(interactive())
    except (EOFError, OSError, ValueError, KeyError, SyntaxError) as exc:
        print(f"LITE_QB_STOP {exc}", file=sys.stderr)
        sys.exit(2)
