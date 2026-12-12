"""Read the pinned Lite rosters and audit S18 shelved revisions against P4 head."""

import base64
from collections import Counter
from datetime import date, datetime, timezone
import io
import json
import marshal
from pathlib import Path
import re
import subprocess
import tempfile
from zoneinfo import ZoneInfo
import zlib

# The paste block inserts the shared shelf_prediction functions and compact S18 input.
S18 = ""  # Generated input anchor.
WORKSPACE = Path("/home1/chengkai/vd-tree/workspace/temp")
ARM = Path("/home1/chengkai/vd-tree/manifest/lite/20261212T102359.603158Z/base-manifest.txt")
X86 = WORKSPACE / "lite-t0-20261211T133106Z/hq_alt_19619485__full_package_tizen_20261211.19619485_x86_64.xml"
FILESPEC = re.compile(r"//[^\s@#*\\\x00-\x1f\x7f]+")
REVISION = re.compile(r"[1-9][0-9]*")


def encoded(data):
    return (json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n").encode()


def batches(items, length=65):
    for offset in range(0, len(items), length):
        yield items[offset:offset + length]


def p4_read(verb, args):
    require(verb in ("describe", "files"), "unexpected P4 verb")
    result = subprocess.run(["p4", "-G", verb, *args], cwd=WORKSPACE, stdin=subprocess.DEVNULL,
                            capture_output=True, timeout=180)
    rows = []
    if result.stderr:
        rows.append({"code": "error", "data": result.stderr.decode(errors="replace").strip()[:600]})
    stream = io.BytesIO(result.stdout)
    while stream.tell() < len(result.stdout):
        entry = marshal.load(stream)
        rows.append({k.decode(): v.decode(errors="replace") if isinstance(v, bytes) else str(v)
                     for k, v in entry.items()})
    if result.returncode and not any(r.get("code") == "error" for r in rows):
        rows.append({"code": "error", "data": f"p4 {verb} exited {result.returncode}"})
    return rows


def shelf_inventory(record):
    if record.get("status") != "pending" or "shelved" not in record:
        raise ValueError("describe does not establish a pending shelf")
    files = []
    for key, path in record.items():
        idx = re.fullmatch(r"depotFile([0-9]+)", key)
        if idx is None:
            continue
        require(FILESPEC.fullmatch(path) and all(p not in ("", ".", "..", "...") for p in path[2:].split("/")),
                "invalid exact shelf file specification")
        action, revision = record.get("action" + idx[1], ""), record.get("rev" + idx[1], "")
        require(action, "missing shelved file action")
        files.append((path, action, revision))
    require(files and len({row[0] for row in files}) == len(files), "empty or duplicate shelf file list")
    return sorted(files)


def file_state(action, base, head, absence_verified):
    if action == "add":
        if head is None:
            return "add_no_visible_head" if absence_verified else "head_unverified"
        return "add_deleted_history" if head["action"] in ("delete", "move/delete") else "head_conflict"
    if action not in ("edit", "delete") or not REVISION.fullmatch(base):
        return "manual_base_check"
    if head is None:
        return "head_unverified"
    if head["action"] in ("delete", "move/delete", "purge", "archive"):
        return "head_conflict"
    if not REVISION.fullmatch(head["rev"]):
        return "head_unverified"
    if int(base) == int(head["rev"]):
        return "at_head"
    return "behind_head" if int(base) < int(head["rev"]) else "base_ahead_of_reported_head"


def summarize_states(states):
    if {"behind_head", "head_conflict"} & states:
        return "needs_rebase_or_conflict_review"
    if states - {"at_head", "add_no_visible_head"}:
        return "manual_review"
    return "at_head_with_adds" if "add_no_visible_head" in states else "at_head"


def audit(queries, lookup=p4_read):
    shelves = {}
    errors = []
    for group in batches(sorted(queries)):
        try:
            results = lookup("describe", ["-S", "-s", *group])
        except (EOFError, OSError, ValueError, subprocess.SubprocessError) as exc:
            errors.append({"verb": "describe", "first": group[0], "last": group[-1], "text": str(exc)[:500]})
            continue
        for row in results:
            if row.get("code") == "error":
                errors.append({"verb": "describe", "text": row.get("data", "")[:500]})
            elif row.get("change") in queries:
                cl = row["change"]
                try:
                    require(cl not in shelves, "duplicate describe result")
                    shelves[cl] = {"files": shelf_inventory(row), "shelved_time": row.get("time")}
                except ValueError as exc:
                    shelves[cl] = {"error": str(exc)}
    heads, visible_absences = {}, set()
    paths = sorted({item[0] for shelf in shelves.values() for item in shelf.get("files", [])})
    for group in batches(paths):
        try:
            results = lookup("files", group)
        except (EOFError, OSError, ValueError, subprocess.SubprocessError) as exc:
            errors.append({"verb": "files", "first": group[0], "last": group[-1], "text": str(exc)[:500]})
            continue
        group_set = set(group)
        seen = set()
        absent = set()
        uncertain = False
        for row in results:
            path = row.get("depotFile")
            if row.get("code") == "error":
                missing = re.fullmatch(r"(//.+) - no such file\(s\)\.", row.get("data", "").strip(), re.I)
                if missing and missing[1] in group_set:
                    absent.add(missing[1])
                else:
                    errors.append({"verb": "files", "text": row.get("data", "")[:500]})
                    uncertain = True
            elif path in group_set:
                if path in seen:
                    heads.pop(path, None)
                    uncertain = True
                else:
                    seen.add(path)
                    rev, change, action = row.get("rev", ""), row.get("change", ""), row.get("action", "")
                    if REVISION.fullmatch(rev) and REVISION.fullmatch(change) and action:
                        heads[path] = {"rev": rev, "change": change, "action": action}
            else:
                uncertain = True
                errors.append({"verb": "files", "text": f"unexpected file record {path!r}"})
        if not uncertain:
            visible_absences.update(absent - seen)
    outcomes = {}
    for cl, scope in queries.items():
        source = shelves.get(cl, {})
        if "files" not in source:
            outcomes[cl] = {"status": "shelf_unverified", "reason": source.get("error", "no visible describe result")}
            continue
        rows = []
        for path, action, rev in source["files"]:
            head = heads.get(path)
            rows.append({"file": path, "action": action, "shelf_base_rev": rev or None, "head": head,
                         "status": file_state(action, rev, head, path in visible_absences),
                         "outside_regular_scope": not path.startswith(scope + "/")})
        states = {row["status"] for row in rows}
        status = summarize_states(states)
        if any(row["outside_regular_scope"] for row in rows) and status in ("at_head", "at_head_with_adds"):
            status = "manual_review"
        outcomes[cl] = {"status": status, "shelved_time": source["shelved_time"], "files": rows}
    return outcomes, errors


def display_packet(work, name, first=1):
    require(name in ("forecast.json", "head-detail.json"), "unknown packet artifact")
    path = work / name
    require(path.resolve(strict=True) == path and path.is_file(), "invalid packet file")
    blob = path.read_bytes()
    compressed = base64.b64encode(zlib.compress(blob, 9)).decode()
    chunks = [compressed[i:i + 180] for i in range(0, len(compressed), 180)]
    require(1 <= first <= len(chunks), "packet part out of range")
    print(f"PACKET {name} encoding=zlib+base64 sha256={shelf_sha(blob)} parts={len(chunks)}")
    for i in range(first, min(first + 180, len(chunks) + 1)):
        print(f"PART {i:04d}/{len(chunks):04d} {chunks[i - 1]}")
    if first + 180 <= len(chunks):
        print(f"PACKET_NEXT_PART {first + 180}")


def main():
    now = datetime.now(timezone.utc)
    require(now.astimezone(ZoneInfo("America/Los_Angeles")).date() >= date(2026, 12, 14),
            "hold until Monday 14 December Pacific time")
    require(WORKSPACE.resolve(strict=True) == WORKSPACE and WORKSPACE.is_dir(), "invalid audit workspace")
    mode = input("Lite S18 shelf head audit [audit/export] (audit): ").strip() or "audit"
    if mode == "export":
        name = input("Audit workdir basename: ").strip()
        require(re.fullmatch(r"lite-s18-shelf-audit-[A-Za-z0-9_-]+", name), "invalid audit workdir name")
        work = WORKSPACE / name
        require(work.resolve(strict=True) == work and work.is_dir(), "invalid audit workdir")
        artifact = input("Artifact (forecast.json or head-detail.json): ").strip()
        part = int(input("First packet part (1): ").strip() or "1")
        display_packet(work, artifact, part)
        return
    require(mode == "audit", "unknown audit mode")
    require(input("Confirm PM approval and an active P4 login [yes]: ").strip() == "yes",
            "PM approval and P4 login confirmation required")
    packed = json.loads(zlib.decompress(base64.b64decode(S18, validate=True)))
    entries = [dict(zip(("scope", "cl", "package"), row)) for row in packed]
    require(len(entries) == 930 and shelf_sha(regular_bytes(entries)) == REGULAR_SHA, "embedded S18 identity differs")
    arm_raw, x86_raw = ARM.read_bytes(), X86.read_bytes()
    require(shelf_sha(arm_raw) == FIRST_ARM_SHA and len(x86_raw) == FIRST_X86_SIZE, "retained Lite roster identity differs")
    arm, x86 = lite_roster(arm_raw), lite_roster(x86_raw)
    require(len(arm) == FIRST_ARM_COUNT, "first armv7l path count differs")
    forecast = map_forecast(entries, arm, x86)
    cl_scope = {row["cl"]: row["scope"] for row in entries}
    queries = {row["cl"]: cl_scope[row["cl"]] for row in forecast["rows"] if row["class"] in ("a", "b")}
    work = Path(tempfile.mkdtemp(prefix=f"lite-s18-shelf-audit-{now:%Y%m%dT%H%M%SZ}-", dir=WORKSPACE))
    print(f"LITE_S18_AUDIT {work} classes={forecast['counts']} describe_count={len(queries)}", flush=True)
    (work / "classes.json").write_bytes(encoded(forecast))
    fresh, errors = audit(queries)
    metadata = {"schema": SCHEMA, "s18_sha256": REGULAR_SHA, "arm_sha256": FIRST_ARM_SHA,
                "x86_sha256": shelf_sha(x86_raw), "collected_utc": now.isoformat()}
    forecast.update(metadata, head_status={cl: data["status"] for cl, data in fresh.items()})
    (work / "forecast.json").write_bytes(encoded(forecast))
    (work / "head-detail.json").write_bytes(encoded(dict(metadata, results=fresh, p4_errors=errors)))
    print(f"LITE_S18_HEAD counts={dict(Counter(row['status'] for row in fresh.values()))} p4_errors={len(errors)}")
    display_packet(work, "forecast.json")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, OSError, ValueError, KeyError, TypeError, SyntaxError, subprocess.SubprocessError) as exc:
        print(f"LITE_S18_STOP {exc}", flush=True)
        raise SystemExit(2)
