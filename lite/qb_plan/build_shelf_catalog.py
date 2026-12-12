"""Derive the S18 shelf forecast catalog from retained workstation evidence."""

import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import sys


HERE = Path(__file__).resolve().parent
LITE = HERE.parent
REPO = LITE.parent
sys.path.insert(0, str(LITE))
from shelf_prediction import REGULAR_SHA, regular_bytes, require, scope_path

ARCHIVE = (REPO.parent / "tizen-llvm-handover/hq-prebuilt-20261117/"
           "shelf-comments-1bfdqmky/all-cl-descriptions.tsv")
TRACKER = REPO / "artifacts/historical-tracker"
CASES = REPO / "artifacts/shelf-cases.csv"
HQ_TABLE = REPO / "reports/weekly/2026-11-20/06_HQ_Table_GCC_Gpp.md"
OPT = re.compile(r"\b(?:mlgo|lto|thinlto|fat lto|optimization|optimi[sz]e|size reduction|"
                 r"regalloc|inliner|outlin(?:e|ing)|performance)\b|(?<!\S)-O[0-3sz]\b", re.I)
ABI = re.compile(r"\b(?:abi|odr|symbol version|symbol export|visibility|fortify|"
                 r"compiler selection|toolchain selection|hard[- ]?coded|clang-force|fPIC|mthumb|marm|"
                 r"linker flag|compile options|calling convention|_toolchain_override)\b", re.I)
WARN = re.compile(r"(?:-Werror\b|\[-W[a-z-]+\]|\bwarnings?\b.*\b(?:clang|error|fail)|"
                  r"\b(?:clang|error|fail)\b.*\bwarnings?\b)", re.I)


def table_rows(path, delim=","):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream, delimiter=delim))


def hq_roster(path):
    matches = re.findall(r"(?m)^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|",
                         path.read_text())
    rows = [{"item": int(idx), "package": name.replace("\\_", "_").strip(" `"),
             "base_cl": base, "shelf_cl": cl} for idx, name, base, cl in matches if 1 <= int(idx) <= 27]
    require([row["item"] for row in rows] == list(range(1, 28)), "could not recover the 27-package HQ cohort")
    return rows


def tracker_evidence(paths):
    result = defaultdict(list)
    for path in paths:
        for row in table_rows(path):
            for cl in re.findall(r"\b[0-9]{7,9}\b", row["Historical LLVM shelf"]):
                result[cl].append((row["Package"], row["Historical row"], row["Historical category"].split(".", 1)[0]))
    return result


def clean(line, length=200):
    return re.sub(r"\s+", " ", line).strip()[:length]


def classify(description, case, tracker, hq):
    lines = [clean(line) for line in description.splitlines() if line.strip()]
    lines = [line for line in lines if line.lower() not in ("[comment]", "[comment].")]
    title = lines[0] if lines else "No retained description"
    detail = next((m[1].strip() for line in lines[1:]
                   if (m := re.search(r"(?:\b(?:fatal )?error:\s+)(.+)", line, re.I))), "")
    diagnostic = clean(detail, 140)
    reason = clean(title + (f" · {diagnostic}" if diagnostic and diagnostic not in title else ""), 270)
    if case:
        kind = case["category"]
        category = "ABI/option" if kind not in ("UB", "LIFETIME", "FORTIFY") else "Clang build"
        # Curated runtime fixes address behavior that a successful build alone cannot establish.
        runtime = {"GCC_PREBUILT_CALL_ABI", "ODR_DSO_LAYOUT", "ALIGNMENT_UB",
                   "LIFETIME", "FORTIFY", "PREBUILT_DEPENDENCY_VERSION", "DEPENDENCY_DLOPEN"}
        category = "ABI/option" if kind in runtime else category
        return category, ("compatibility check" if kind in runtime else "build fix"), clean(case["cause"], 270), "shelf-cases + description"
    if hq:
        return "ABI/option", "build fix", reason, "HQ hard-coded compiler cohort + description"
    if OPT.search(title):
        return "optimization", "optimization", reason, "description headline"
    if WARN.search(title) or WARN.search(diagnostic) or WARN.search("\n".join(lines[:12])):
        return "warning-as-error", "build fix", reason, "description diagnostic"
    if re.search(r"\bGCC compatibility of the Clang fixes\b", title, re.I):
        return "ABI/option", "build fix", reason, "description headline"
    if ABI.search(title) or ABI.search(diagnostic):
        return "ABI/option", "build fix", reason, "description"
    if re.search(r"\b(?:fix|fail|error|build)\b", title, re.I) or diagnostic:
        return "Clang build", "build fix", reason, "description"
    if {row[2] for row in tracker} & {"2", "3"}:
        return "optimization", "optimization", reason, "historical tracker + description"
    return "unclassified", "review", reason, "description"


def make_catalog(descriptions, cases, tracker, hq):
    cases_by_cl = {row["CL"]: row for row in cases}
    hq_by_cl = {row["shelf_cl"]: row for row in hq}
    result = []
    for row in descriptions:
        raw, cl = row["manifest_path"], row["CL"]
        require(raw.endswith("/...") and re.fullmatch(r"[1-9][0-9]*", cl), "invalid S18 manifest entry")
        scope = scope_path(raw[:-4])
        history = tracker.get(cl, [])
        known_hq = hq_by_cl.get(cl)
        # Historical package names are a secondary signal. Preserve the scope
        # leaf as a second alias when the source and binary labels differ.
        names = {h[0] for h in history if re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.+\-]*", h[0])}
        name = known_hq["package"] if known_hq else next(iter(names)) if len(names) == 1 else scope.rsplit("/", 1)[-1]
        category, kind, reason, source = classify(row["description"], cases_by_cl.get(cl), history, known_hq)
        result.append({"scope": scope, "cl": cl, "package": name, "category": category, "kind": kind,
                       "reason": reason, "evidence": source, "tracker_rows": sorted({h[1] for h in history})})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--descriptions", type=Path, default=ARCHIVE)
    args = parser.parse_args()
    tracker_paths = sorted(TRACKER.glob("part-*.csv"))
    descriptions = table_rows(args.descriptions, "\t")
    cohort = hq_roster(HQ_TABLE)
    result = make_catalog(descriptions, table_rows(CASES), tracker_evidence(tracker_paths), cohort)
    actual = sha256(regular_bytes(result)).hexdigest()
    require(len(result) == 930 and len({row["cl"] for row in result}) == 930 and actual == REGULAR_SHA,
            f"S18 reconstruction does not match the retained 930-line manifest: {actual}")
    evidence = {p.name: sha256(p.read_bytes()).hexdigest()
                for p in [args.descriptions, CASES, HQ_TABLE, *tracker_paths]}
    (HERE / "regular-shelf-catalog.json").write_text(json.dumps({
        "s18_sha256": actual, "inputs_sha256": evidence, "summary": dict(Counter(row["kind"] for row in result)),
        "gcc_cohort": cohort, "entries": result,
    }, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
