"""Read Native GBS and latest-CL receipts on the workstation."""

import argparse
import base64
from datetime import datetime
from hashlib import sha256
from html import escape
import json
import math
import os
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile
import zlib


HERE = Path(__file__).resolve().parent
LITE = HERE.parent
sys.path.insert(0, str(LITE))
from gbs_verify import native_gbs as gbs
from latest_cl import daily_qb
from repo_audit.native_coverage import provider_coverage

LIMIT = 32 << 20
FIRST = "20261212T102359.603158Z"
FIRST_SHA = "2fad7003ad5b211d6e6991126c6c29b39af5622af974e31f954564dc8fd9814b"
FIRST_COUNT = 2242
PACKAGES = {"product-lib": "armv7l", "org.tizen.tv-viewer": "armv7l",
            "coreclr-unpatched": "armv7l", "coreclr-patched": "armv7l", "x86_64-package": "x86_64"}
LANES = ("GCC", "Clang")
VIEWER_BYTES = ("arm_bytes", "thumb_bytes", "mapping_data_bytes", "unmapped_bytes", "ambiguous_bytes")


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def digest(data):
    return sha256(data).hexdigest()


def sha_ok(value):
    return isinstance(value, str) and bool(re.fullmatch(r"[0-9a-f]{64}", value))


def nonnegative(value):
    return type(value) is int and value >= 0


def read_bytes(path):
    with path.open("rb") as stream:
        data = stream.read(LIMIT + 1)
    need(len(data) <= LIMIT, f"oversized input: {path}")
    return data


def unpack_if_packet(blob, expected_sha=None):
    """Accept a raw file or a complete, hashed operator terminal transcript."""
    text = blob.decode("utf-8-sig")
    lines = text.splitlines()
    part = re.compile(r"PART (\d+)/(\d+) ([A-Za-z0-9+/=]+)")
    header = re.compile(r"(?:GBS_PACKET|PACKET \S+).*?\bsha256=([a-f0-9]{64}) parts=(\d+)(?:\s.*)?")
    parts = {}
    totals = set()
    hashes = set()
    for line in lines:
        line = line.strip()
        matched = header.fullmatch(line)
        if matched:
            hashes.add(matched[1])
            totals.add(int(matched[2]))
        elif (matched := part.fullmatch(line)):
            index, total = int(matched[1]), int(matched[2])
            totals.add(total)
            need(index not in parts or parts[index] == matched[3], f"conflicting packet part {index}")
            parts[index] = matched[3]
        elif line.startswith(("PART ", "PACKET ", "GBS_PACKET ")):
            raise ValueError("invalid Native packet line")
    if expected_sha is not None:
        need(sha_ok(expected_sha), "invalid supplied SHA-256")
        hashes.add(expected_sha)
    if parts or totals:
        need(parts and len(totals) == 1 and len(hashes) == 1, "a complete packet and one SHA-256 are required")
        total = totals.pop()
        need(total == len(parts) and min(parts) == 1 and max(parts) == total, "missing Native packet parts")
        compressed = base64.b64decode("".join(parts[i] for i in range(1, total + 1)), validate=True)
        decoder = zlib.decompressobj()
        blob = decoder.decompress(compressed, LIMIT + 1)
        need(len(blob) <= LIMIT and decoder.eof and not decoder.unused_data, "invalid or oversized zlib payload")
    need(not hashes or hashes == {digest(blob)}, "input SHA-256 mismatch")
    return blob


def load_json(path, expected_sha=None):
    data = unpack_if_packet(read_bytes(path), expected_sha)
    obj = json.loads(data)
    need(isinstance(obj, dict), f"expected a JSON object in {path}")
    return obj, digest(data)


def gbs_review(report):
    rows, issues = {}, []
    expect = {(package, lane) for package in PACKAGES for lane in LANES}
    if report.get("audit_error"):
        issues.append("Native audit error: " + str(report["audit_error"]))
    bundle = report.get("base_repo"), report.get("product_repo")
    current = bundle == (gbs.BASE, gbs.PRODUCT)
    if not current and bundle not in ((gbs.LEGACY_BASE, gbs.LEGACY_PRODUCT), (gbs.LEGACY_BASE, gbs.LEGACY_FALLBACK)):
        issues.append("Base or Product identity is missing or differs from the reviewed inputs.")
    if report.get("buildconf_sha256") != {"GCC": gbs.GCC_SHA, "Clang": gbs.CLANG_SHA}:
        issues.append("GCC or Clang build.conf SHA-256 differs from the reviewed configuration.")
    patch = LITE / "coreclr-diagnostics/fix-clang22-disasm-nontrivial-memcall.patch"
    if report.get("patch_sha256") != digest(patch.read_bytes()):
        issues.append("The SOS patch SHA-256 differs from the reviewed patch.")
    repositories = report.get("repomd_sha256", {})
    expected_repos = {f"{kind}/{arch}" for kind in ("base", "product") for arch in gbs.ARCHES}
    if (not isinstance(repositories, dict) or repositories.keys() != expected_repos
            or not all(sha_ok(value) for value in repositories.values())
            or repositories != report.get("final_repomd_sha256")
            or report.get("repository_metadata_unchanged") is not True):
        issues.append("Start and end repository metadata hashes do not establish a stable repository set.")
    if current:
        preflight = report.get("product_preflight", {})
        capabilities = preflight.get("requirements", {})
        if (report.get("gcc_buildconf_rev") != gbs.GCC_REV
                or report.get("case_reference_sha256") != gbs.CASE_RECEIPT_SHA
                or not isinstance(repositories, dict)
                or not sha_ok(preflight.get("repomd_sha256"))
                or preflight["repomd_sha256"] != repositories.get("product/armv7l")
                or not all(provider_coverage(capabilities.get(name, {}).get("status"),
                                             capabilities.get(name, {}).get("providers", []), "armv7l", name) is True
                           for name in gbs.PRODUCT_CAPABILITIES)):
            issues.append("QB 19641821 Product preflight, GCC revision or case pin is missing or differs.")
    native = report.get("verification_issues", [])
    need(isinstance(native, list) and all(isinstance(item, str) for item in native), "invalid Native issues list")
    issues.extend("Native check: " + item for item in native)
    entries = report.get("lanes", [])
    need(isinstance(entries, list) and all(isinstance(row, dict) for row in entries), "invalid lane rows")
    for row in entries:
        key = row.get("package"), row.get("lane")
        if key not in expect or key in rows:
            issues.append(f"Unexpected or duplicate matrix row {key!r}.")
            continue
        rows[key] = row
    for package in PACKAGES:
        pair = [rows.get((package, lane), {}) for lane in LANES]
        if all(row.get("status") in ("pass", "fail") for row in pair):
            if not pair[0].get("scope") or pair[0]["scope"] != pair[1].get("scope"):
                issues.append(package + " lanes do not identify the same P4 scope.")
        for lane in LANES:
            label = f"{package}/{lane}"
            row = rows.get((package, lane))
            if row is None:
                issues.append(label + " is missing.")
                continue
            if row.get("arch") != PACKAGES[package]:
                issues.append(label + " has the wrong architecture.")
            status = row.get("status")
            if status not in ("pass", "fail"):
                issues.append(label + " did not finish.")
                continue
            seconds = row.get("build_seconds")
            if type(seconds) not in (float, int) or not math.isfinite(seconds) or seconds < 0:
                issues.append(label + " lacks a valid elapsed time.")
            artifacts = row.get("rpms", [])
            need(isinstance(artifacts, list) and all(isinstance(rpm, dict) for rpm in artifacts), "invalid RPM rows")
            if any(not nonnegative(rpm.get("bytes")) or not isinstance(rpm.get("file"), str) for rpm in artifacts):
                issues.append(label + " has incomplete RPM sizes.")
            if status == "pass":
                binary = any(isinstance(rpm.get("file"), str) and rpm["file"].endswith(".rpm")
                             and not rpm["file"].endswith((".src.rpm", ".nosrc.rpm"))
                             and nonnegative(rpm.get("bytes")) and rpm["bytes"] > 0 for rpm in artifacts)
                if not binary or row.get("exit_code") != 0:
                    issues.append(label + " lacks a successful exit or a binary RPM.")
            else:
                error = row.get("first_error")
                if not isinstance(error, dict) or not error.get("line"):
                    issues.append(label + " lacks a first error line.")
            warning = row.get("sos_memcall_diagnostic") is True
            if package == "coreclr-unpatched":
                if lane == "Clang" and not (status == "fail" and warning):
                    issues.append(label + " did not reproduce the SOS diagnostic.")
                if lane == "GCC" and status == "fail" and not warning:
                    issues.append(label + " failed with a different diagnostic.")
            elif status != "pass":
                issues.append(label + " failed.")
            if package == "coreclr-patched" and warning:
                issues.append(label + " still reports the SOS diagnostic.")
            if status == "pass" or (package, lane) == ("coreclr-unpatched", "Clang"):
                probe = row.get("in_root", {}).get("build", {})
                flags = probe.get("optflags", "")
                expected_thumb = int(PACKAGES[package] == "armv7l")
                if (not isinstance(flags, str) or not flags.strip() or "%{" in flags
                        or not all(isinstance(probe.get(k), str) and probe[k].strip()
                                   for k in ("toolchain", "CC", "CXX", "rpm_CC", "rpm_CXX"))):
                    issues.append(label + " lacks complete build-root Optflags and compiler evidence.")
                elif flags.split().count("-mthumb") != expected_thumb or probe.get("mthumb_count") != expected_thumb:
                    issues.append(label + f" has an unexpected -mthumb count (expected {expected_thumb}).")
                if lane == "Clang" and probe.get("toolchain") != "clang":
                    issues.append(label + " does not identify the Clang build-root toolchain.")
                if lane == "GCC" and probe.get("toolchain") not in ("gcc", "<undefined>"):
                    issues.append(label + " has an unexpected build-root toolchain for the GCC configuration.")
            if package == "org.tizen.tv-viewer" and status == "pass":
                isa = row.get("viewer_isa", {})
                if (isa.get("status") != "mapped" or not all(nonnegative(isa.get(k)) for k in VIEWER_BYTES)
                        or not (isa["arm_bytes"] + isa["thumb_bytes"]) or not isa.get("mapping_source")):
                    issues.append(label + " lacks linked ARM/Thumb byte coverage.")
    return rows, list(dict.fromkeys(issues))


def cell(value):
    if value is None or value == "":
        return "—"
    return escape(" ".join(str(value).split())).replace("|", "&#124;").replace("`", "&#96;")


def inline(value):
    return "`" + cell(value) + "`"


def gbs_markdown(report, receipt_sha):
    rows, issues = gbs_review(report)
    output = ["## Local GBS results", "",
              "**HQ handoff blocked.**" if issues else "**Local GBS checks passed. PM review is pending.**",
              "", f"Receipt SHA-256 {inline(receipt_sha)}",
              f"Shared repositories · Base {inline(report.get('base_repo'))} · Product {inline(report.get('product_repo'))}", ""]
    if issues:
        output.extend(["Blockers", "", *("- " + cell(reason) for reason in issues), ""])
    output.extend(["| Package | Lane | Arch | Result | Seconds | RPM sizes (bytes) | First error / reason |",
                   "| --- | --- | --- | --- | ---: | --- | --- |"])
    for package in PACKAGES:
        for lane in LANES:
            row = rows.get((package, lane), {})
            scope = row.get("scope")
            name = str(scope).rsplit("/", 1)[-1] if package in ("product-lib", "x86_64-package") and scope else package
            rpms = "<br>".join(f"{cell(rpm.get('file'))} · {cell(rpm.get('bytes'))}" for rpm in row.get("rpms", []))
            error = row.get("first_error") or {}
            output.append("| " + " | ".join(map(str, (cell(name), lane, PACKAGES[package],
                          cell(row.get("status", "missing")), cell(row.get("build_seconds")), rpms or "—",
                          cell(error.get("line") if isinstance(error, dict) and error.get("line") else row.get("reason"))))) + " |")
    output.extend(["", "### Build-root evidence", ""])
    for (package, lane), row in rows.items():
        for phase in ("prep", "build"):
            probe = row.get("in_root", {}).get(phase)
            if not probe:
                continue
            compilers = (" · ".join(f"{k} {inline(probe.get(k))}" for k in ("toolchain", "CC", "CXX", "rpm_CC", "rpm_CXX")))
            output.append(f"- **{package}/{lane} {phase}** · {compilers} · -mthumb count {cell(probe.get('mthumb_count'))}")
            output.append(f"  · Optflags {inline(probe.get('optflags'))}")
        cmake = row.get("cmake_compilers")
        if cmake:
            output.append(f"- **{package}/{lane} CMake** · " + " · ".join(f"{cell(k)} {inline(v)}" for k, v in cmake.items()))
    output.extend(["", "### Viewer executable coverage", "",
                   "| Lane | Mode | ARM bytes | Thumb bytes | Mapping data | Unmapped | Ambiguous | Mapping source |",
                   "| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |"])
    for lane in LANES:
        isa = rows.get(("org.tizen.tv-viewer", lane), {}).get("viewer_isa", {})
        output.append("| " + " | ".join([lane, cell(isa.get("instruction_mode", isa.get("status"))),
                      *[cell(isa.get(key)) for key in VIEWER_BYTES], cell(isa.get("mapping_source", isa.get("reason")))]) + " |")
    control = rows.get(("coreclr-unpatched", "Clang"), {})
    reproduced = control.get("status") == "fail" and control.get("sos_memcall_diagnostic") is True
    patched = ["%s %s" % (lane, rows.get(("coreclr-patched", lane), {}).get("status", "missing")) for lane in LANES]
    output.extend(["", "### Coreclr patch checks", "",
                   f"- Unpatched Clang SOS diagnostic · {'reproduced' if reproduced else 'unconfirmed'}.",
                   f"- Patched package · {cell(', '.join(patched))}."])
    return "\n".join(output) + "\n", issues


def write_hq(path, section):
    document = path.read_text()
    start = re.search(r"(?m)^## Local GBS results\s*$", document)
    need(start and len(re.findall(r"(?m)^## Local GBS results\s*$", document)) == 1,
         "expected one Local GBS results heading")
    following = re.search(r"(?m)^## (?!#).+", document[start.end():])
    need(following, "expected a following top-level section in the HQ draft")
    tail = start.end() + following.start()
    updated = document[:start.start()] + section.rstrip() + "\n\n" + document[tail:]
    with NamedTemporaryFile(dir=path.parent, prefix=".hq-gbs-", delete=False) as tmp:
        staged = Path(tmp.name)
        tmp.write(updated.encode())
    try:
        staged.chmod(path.stat().st_mode & 0o777)
        os.replace(staged, path)
    finally:
        staged.unlink(missing_ok=True)


def base_review(receipt, current, first, first_arm_qb=False):
    need(receipt.get("schema") == daily_qb.SCHEMA, "unrecognized latest-CL schema")
    stamp = receipt["snapshot_utc"]
    need(isinstance(stamp, str) and daily_qb.UTC_STAMP.fullmatch(stamp)
         and datetime.strptime(stamp, "%Y%m%dT%H%M%S.%fZ") > datetime.strptime(FIRST, "%Y%m%dT%H%M%S.%fZ"),
         "expected a snapshot newer than the first baseline")
    if first_arm_qb:
        need(digest(first) == gbs.ARM_LIST_SHA, "first armv7l QB list SHA-256 mismatch")
        first = daily_qb.base_bytes(daily_qb.package_index(first)[0])
    baseline = receipt["base"]
    old, new = daily_qb.read_archived_base(first), daily_qb.read_archived_base(current)
    need(digest(first) == FIRST_SHA and len(old) == FIRST_COUNT, "first base manifest mismatch")
    need(digest(current) == baseline["sha256"] == receipt["report_sha256"][daily_qb.BASE_NAME]
         and len(new) == baseline["lines"], "current base manifest or line count mismatch")
    counts = baseline["per_arch_unique_paths"]
    arm, x86, shared = counts["armv7l"], counts["x86_64"], baseline["paths_shared_by_both_arches"]
    inputs = receipt["inputs"]
    need(all(nonnegative(v) for v in (arm, x86, shared)) and 0 < min(arm, x86)
         and shared <= min(arm, x86) and arm + x86 - shared == len(new)
         and inputs["gcc"]["unique_paths"] == arm and inputs["gcc_x86_64"]["unique_paths"] == x86,
         "dual-arch counts do not reconcile")
    return {"snapshot_utc": stamp, "first_snapshot_utc": FIRST,
            "armv7l": arm, "x86_64": x86, "shared": shared, "union": len(new),
            "added": sorted(new - old), "removed": sorted(old - new)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    tools = parser.add_subparsers(dest="mode", required=True)
    audit = tools.add_parser("gbs")
    audit.add_argument("receipt", type=Path)
    audit.add_argument("--sha256", help="operator's GBS_PACKET SHA-256 for detached packet parts")
    audit.add_argument("--write-hq", action="store_true")
    base = tools.add_parser("base")
    base.add_argument("receipt", type=Path)
    base.add_argument("current_manifest", type=Path)
    base.add_argument("first_manifest_or_arm_qb", type=Path)
    base.add_argument("--first-arm-qb", action="store_true")
    args = parser.parse_args()
    try:
        if args.mode == "gbs":
            receipt, sha = load_json(args.receipt, args.sha256)
            section, issues = gbs_markdown(receipt, sha)
            if args.write_hq:
                write_hq(HERE / "README.md", section)
            print(section, end="")
            return 3 if issues else 0
        receipt, _ = load_json(args.receipt)
        current = unpack_if_packet(read_bytes(args.current_manifest), receipt["base"]["sha256"])
        first_sha = gbs.ARM_LIST_SHA if args.first_arm_qb else FIRST_SHA
        first = unpack_if_packet(read_bytes(args.first_manifest_or_arm_qb), first_sha)
        print(json.dumps(base_review(receipt, current, first, args.first_arm_qb), indent=2))
        return 0
    except (OSError, KeyError, TypeError, ValueError, zlib.error, SyntaxError) as exc:
        print(f"LITE_RECEIPT_ERROR {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
