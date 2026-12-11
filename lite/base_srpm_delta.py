"""Compare complete, already staged Base SRPM directories without contacting OBS."""

import argparse
from collections import defaultdict
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile


FIELDS = ("name", "epoch", "version", "release", "arch", "payload_algorithm", "payload_digest")
QF = "%{NAME}\t%{EPOCHNUM}\t%{VERSION}\t%{RELEASE}\t%{ARCH}\t%{PAYLOADDIGESTALGO}\t%{PAYLOADDIGEST}\n"


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def inventory(directory, expected):
    rows = defaultdict(dict)
    files = sorted(list(directory.rglob("*.src.rpm")) + list(directory.rglob("*.nosrc.rpm")))
    if not files:
        raise ValueError(f"empty SRPM input: {directory}")
    for path in files:
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"not a regular SRPM: {path}")
        relative = str(path.relative_to(directory))
        digest = sha(path)
        if expected.get(relative) != digest:
            raise ValueError(f"source RPM SHA-256 mismatch: {path}")
        out = subprocess.run(["rpm", "-qp", "--qf", QF, str(path.resolve())], capture_output=True,
                             text=True, check=True, timeout=30).stdout.rstrip("\n").split("\t")
        if len(out) != len(FIELDS) or not re.fullmatch(r"[A-Za-z0-9_.+\-]+", out[0]) or not out[1].isdecimal():
            raise ValueError(f"invalid SRPM header: {path}")
        row = dict(zip(FIELDS, out), filename=relative, file_sha256=digest)
        # RPM may report the source build architecture in %{ARCH}; the repository
        # identity is the name, epoch, version, release and src/nosrc filename kind.
        row["kind"] = "nosrc" if path.name.endswith(".nosrc.rpm") else "src"
        if path.name != f"{row['name']}-{row['version']}-{row['release']}.{row['kind']}.rpm":
            raise ValueError(f"SRPM filename does not match header: {path}")
        key = tuple(row[k] for k in ("epoch", "version", "release", "kind"))
        previous = rows[row["name"]].get(key)
        if previous:
            if previous["file_sha256"] != row["file_sha256"]:
                raise ValueError(f"ambiguous different SRPMs for {row['name']} {key}")
            continue
        rows[row["name"]][key] = row
    return rows


def diff(gcc, llvm):
    result = []
    for name in sorted(gcc.keys() | llvm.keys()):
        a, b = gcc.get(name, {}), llvm.get(name, {})
        if not b:
            status = "gcc_only"
        elif not a:
            status = "llvm_only_review"
        elif a.keys() != b.keys():
            if any(len(x) > 1 for x in (a, b)):
                status = "multiple_evr_review"
            else:
                ga, lb = next(iter(a)), next(iter(b))
                if ga[:2] != lb[:2]:
                    status = "upstream_version_or_epoch_differs"
                elif ga[2] != lb[2]:
                    status = "release_only_evr"
                else:
                    status = "source_kind_differs"
        else:
            states = set()
            for key in a:
                g, l = a[key], b[key]
                pair = lambda x: (x["payload_algorithm"], x["payload_digest"])
                if g["file_sha256"] == l["file_sha256"]:
                    states.add("identical")
                elif (g["payload_algorithm"] == l["payload_algorithm"] and g["payload_algorithm"].isdecimal()
                      and re.fullmatch(r"[a-fA-F0-9]{32,}", g["payload_digest"])
                      and re.fullmatch(r"[a-fA-F0-9]{32,}", l["payload_digest"])):
                    states.add("same_evr_different_payload" if pair(g) != pair(l)
                               else "same_evr_same_payload_different_rpm_review")
                else:
                    states.add("same_evr_payload_unverified")
            status = next((s for s in ("same_evr_different_payload", "same_evr_payload_unverified",
                                       "same_evr_same_payload_different_rpm_review") if s in states), "identical")
        result.append({"source_package": name, "status": status,
                       "gcc": [a[key] for key in sorted(a)], "llvm": [b[key] for key in sorted(b)]})
    return result


def verify_index(directory, index, digest):
    data = index.read_bytes()
    if not re.fullmatch(r"[0-9a-f]{64}", digest) or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"source-index SHA-256 mismatch: {index}")
    records = csv.DictReader(data.decode().splitlines(), delimiter="\t")
    if records.fieldnames != ["path", "sha256"]:
        raise ValueError(f"expected path and sha256 columns in {index}")
    listed = {}
    for row in records:
        name, value = row.get("path"), row.get("sha256")
        if (None in row or not name or not value or not re.fullmatch(r"[a-f0-9]{64}", value)
                or not re.fullmatch(r"(?:[A-Za-z0-9_.+\-]+/)*[A-Za-z0-9_.+\-]+\.(?:no)?src\.rpm", name)
                or any(part in (".", "..") for part in name.split("/")) or name in listed):
            raise ValueError(f"invalid or duplicate source-index record at {index}:{records.line_num}")
        listed[name] = value
    if not listed:
        raise ValueError(f"empty source index: {index}")
    present = {str(path.relative_to(directory)) for path in directory.rglob("*.rpm")
               if path.name.endswith((".src.rpm", ".nosrc.rpm"))}
    if present != listed.keys():
        raise ValueError(f"source index and local file set differ at {directory}: "
                         f"{len(listed.keys() - present)} missing, {len(present - listed.keys())} extra")
    return listed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gcc_dir", type=Path)
    parser.add_argument("llvm_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--gcc-count", required=True, type=int,
                        help="distinct source-package count from the pinned GCC source index")
    parser.add_argument("--llvm-count", required=True, type=int,
                        help="distinct source-package count from the pinned LLVM source index")
    for feed in ("gcc", "llvm"):
        parser.add_argument(f"--{feed}-index", required=True, type=Path)
        parser.add_argument(f"--{feed}-index-sha256", required=True)
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    output = args.output_dir.resolve()
    if output == here or not output.is_relative_to(here) or output.exists():
        parser.error("output must be a new subdirectory inside lite/")
    for directory in (args.gcc_dir, args.llvm_dir):
        if not directory.is_dir():
            parser.error(f"not a directory: {directory}")
    artifact_lists = [verify_index(args.gcc_dir, args.gcc_index, args.gcc_index_sha256),
                      verify_index(args.llvm_dir, args.llvm_index, args.llvm_index_sha256)]
    gcc, llvm = (inventory(directory, listing) for directory, listing
                 in zip((args.gcc_dir, args.llvm_dir), artifact_lists))
    if len(gcc) != args.gcc_count or len(llvm) != args.llvm_count:
        parser.error(f"source counts differ from pinned feed: GCC={len(gcc)} LLVM={len(llvm)}")
    rows = diff(gcc, llvm)
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".srpm-delta-") as scratch:
        stage = Path(scratch) / "delta"
        stage.mkdir()
        (stage / "srpm-delta.json").write_text(json.dumps(rows, indent=2, sort_keys=True) + "\n")
        with (stage / "srpm-delta.tsv").open("x", newline="") as stream:
            writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
            writer.writerow(("source_package", "status", "gcc_srpms", "llvm_srpms"))
            for row in rows:
                writer.writerow((row["source_package"], row["status"],
                                 ",".join(d["filename"] for d in row["gcc"]),
                                 ",".join(d["filename"] for d in row["llvm"])))
        stage.rename(output)


if __name__ == "__main__":
    main()
