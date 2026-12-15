"""Render the Lite S18 forecast from local rosters or the Native audit receipt."""

import argparse
from collections import Counter
import csv
from html import escape
import io
import json
import re
from pathlib import Path
import sys
from xml.etree.ElementTree import ParseError

if __package__ == "lite.qb_plan":
    from ..hq_submission.read_receipts import load_json, read_bytes
    from ..shelf_prediction import (
        ARCHES, CLASSES, FIRST_ARM_COUNT, FIRST_ARM_SHA, FIRST_X86_SIZE, REGULAR_SHA,
        SCHEMA, lite_roster, map_forecast, regular_bytes, require, scope_path, shelf_sha,
    )
else:
    from hq_submission.read_receipts import load_json, read_bytes
    from shelf_prediction import (
        ARCHES, CLASSES, FIRST_ARM_COUNT, FIRST_ARM_SHA, FIRST_X86_SIZE, REGULAR_SHA,
        SCHEMA, lite_roster, map_forecast, regular_bytes, require, scope_path, shelf_sha,
    )

HERE = Path(__file__).resolve().parent
X86_SHA = "91d3434bca6afdae3b95fc4f46f9adc09c6a8d686c47806708736257b1db00fc"
BASELINE_COUNTS = {"armv7l": FIRST_ARM_COUNT, "x86_64": 43, "shared": 39}
STATUSES = {"at_head", "at_head_with_adds", "needs_rebase_or_conflict_review", "manual_review", "shelf_unverified"}
ORDER = (
    ("Exact-path build fixes", "Review the first QB candidates against Lite head and the first LLVM diagnostics."),
    ("Same-name build fixes", "Confirm source identity and port the fix when the Lite source still needs it."),
    ("Compiler-selection checks", "Verify the 27-package cohort at Lite head to catch builds that silently use GCC."),
    ("Compatibility and unclear cases", "Review ABI, dependency and behavior changes with evidence from Lite."),
    ("Optimizations and experiments", "Defer these to a later QB."),
)
INTRO = """# Predicted regular-line shelves for the first LLVM Lite QB

S18 contains 930 regular-line shelves. The recovered manifest matches SHA-256
`c89e2317911e12a9725e81e63c9cc9b9aa8ec8d04f1dfb85a4609f083deb6736`.
The [shelf catalog](regular-shelf-catalog.json) records every CL and its regular-line reason.
It joins S18 comments to the historical tracker, curated shelf cases and the 27-package HQ inventory.

Class A means the regular shelf scope exists in Lite on at least one architecture.
Class B means a case-sensitive package name matches a different Lite depot path.
Class C means neither lookup matched. The mapper checks the tracked package name
and the regular scope leaf against the Lite scope leaf and any name in the QB record.
The armv7l baseline has path names only. Same-name matches need source review.
Each class counts shelves, and a Class B shelf can list multiple Lite paths.

The [first QB plan](README.md) uses glibc and coreclr shelves only.
A [class-A Clang build fallback list](clang-build-fallback.tsv) is available for failure triage.
A regular shelf at head still needs applicability review. An at-head Class B
result describes the regular depot path and gives no freshness evidence for the Lite path.
See the [27 compiler-selection cases](gcc-hardcoded-review.md) and [25 Base changes](base-inheritance.md).
"""


def load_catalog():
    catalog = json.loads((HERE / "regular-shelf-catalog.json").read_text())
    entries = catalog["entries"]
    require(len(entries) == 930 and len({row["cl"] for row in entries}) == 930
            and shelf_sha(regular_bytes(entries)) == REGULAR_SHA, "unexpected S18 catalog")
    return catalog


def validate_receipt(receipt, entries):
    require(receipt.get("schema") == SCHEMA and receipt.get("s18_sha256") == REGULAR_SHA
            and receipt.get("arm_sha256") == FIRST_ARM_SHA
            and receipt.get("x86_sha256") == X86_SHA, "audit roster identity differs")
    rows = receipt["rows"]
    by_cl = {entry["cl"]: entry for entry in entries}
    require(len(rows) == len(by_cl) and {row["cl"] for row in rows} == by_cl.keys(), "audit shelf roster differs")
    tally = Counter()
    matched = set()
    observed = {arch: set() for arch in ARCHES}
    for row in rows:
        cl, group, matches = row["cl"], row["class"], row["matches"]
        scope = by_cl[cl]["scope"]
        require(group in CLASSES and bool(matches) == (group != "c"), f"invalid match class for {cl}")
        require(len({m[0] for m in matches}) == len(matches), f"duplicate match for {cl}")
        for path, arches in matches:
            scope_path(path)
            require(arches and arches == [arch for arch in ARCHES if arch in arches], f"invalid architectures for {cl}")
            require((path == scope) == (group == "a"), f"invalid path relation for {cl}")
            for arch in arches:
                observed[arch].add(path)
        if matches:
            matched.add(cl)
        tally[group] += 1
    require(receipt["counts"] == {group: tally[group] for group in CLASSES}, "audit class counts differ")
    head = receipt["head_status"]
    require(head.keys() == matched and set(head.values()) <= STATUSES, "missing or invalid head status")
    counts = receipt["architecture_counts"]
    require(counts == BASELINE_COUNTS and all(type(counts[key]) is int for key in (*ARCHES, "shared"))
            and all(len(observed[arch]) <= counts[arch] for arch in ARCHES)
            and len(observed["armv7l"] & observed["x86_64"]) <= counts["shared"] <= min(counts[a] for a in ARCHES),
            "audit architecture counts differ")


def priority(kind, group, compiler_selection=False):
    if compiler_selection:
        return 2
    if kind == "build fix":
        return 0 if group == "a" else 1
    return 4 if kind == "optimization" else 3


def order_text():
    return "\n".join(f"{i}. **{label}.** {text}" for i, (label, text) in enumerate(ORDER, 1))


def md(value):
    return escape(str(value)).replace("|", "&#124;").replace("`", "&#96;").replace("\n", " ")


def compiler_selection(entries):
    gcc = {item["shelf_cl"] for item in entries["gcc_cohort"]}
    gcc_only = re.compile(r"hard.cod(?:e|ed|ing) gcc|toolchain of the environment instead of|"
                          r"GCC compatibility of the Clang fixes", re.IGNORECASE)
    gcc.update(row["cl"] for row in entries["entries"] if gcc_only.search(row["reason"]))
    return gcc


def fallback(catalog, forecast):
    exact = {row["cl"] for row in forecast["rows"] if row["class"] == "a"}
    head = forecast["head_status"]
    gcc = compiler_selection(catalog)
    entries = [row for row in catalog["entries"]
               if row["cl"] in exact and row["kind"] == "build fix" and row["cl"] not in gcc]
    entries.sort(key=lambda row: (head[row["cl"]] not in ("at_head", "at_head_with_adds"), row["package"], row["cl"]))
    output = io.StringIO()
    writer = csv.writer(output, delimiter="\t", lineterminator="\n")
    writer.writerow(("package", "cl", "scope", "status", "reason_class", "reason"))
    for row in entries:
        writer.writerow((row["package"], row["cl"], row["scope"] + "/...", head[row["cl"]],
                         row["category"], row["reason"]))
    return output.getvalue()


def render(catalog, forecast, x86_sha, receipt_sha=None):
    rows = {row["cl"]: row for row in forecast["rows"]}
    counts, arch = forecast["counts"], forecast["architecture_counts"]
    head = forecast.get("head_status", {})
    lines = [INTRO, "## Membership", "",
             f"armv7l **{arch['armv7l']:,}**, x86_64 **{arch['x86_64']:,}**, "
             f"shared **{arch['shared']:,}**, union **{sum(arch[a] for a in ARCHES) - arch['shared']:,}**.", "",
             f"Armv7l snapshot SHA-256 `{FIRST_ARM_SHA}`. x86_64 QB list SHA-256 `{x86_sha}`."]
    if receipt_sha:
        lines.extend(["", f"Native forecast receipt SHA-256 `{receipt_sha}`."])
    if head:
        tally = Counter(head.values())
        lines.extend(["", f"Head status across A and B · {tally['at_head']} at head, "
                      f"{tally['at_head_with_adds']} at head with adds, "
                      f"{tally['needs_rebase_or_conflict_review']} require rebase or conflict review."])
    lines.extend(["", f"| Class | Shelves |", "|---|---:|", f"| A · Exact path | {counts['a']} |",
                  f"| B · Same name | {counts['b']} |", f"| C · Absent | {counts['c']} |",
                  "", "## Proposed review order", "", order_text(), "", "## Matched shelves", ""])
    table = ("| Class | Package | Regular CL | Lite scope and architecture | Reason class | Purpose | "
             "Regular-line reason | Regular P4 head |",
             "|---|---|---:|---|---|---|---|---|")
    gcc = compiler_selection(catalog)
    matched = [(priority(entry["kind"], rows[entry["cl"]]["class"], entry["cl"] in gcc), entry, rows[entry["cl"]])
               for entry in catalog["entries"] if rows[entry["cl"]]["class"] in ("a", "b")]
    for stage, (label, _) in enumerate(ORDER):
        lines.extend([f"### {label}", ""])
        group = [(entry, row) for rank, entry, row in matched if rank == stage]
        if not group:
            lines.extend(["None.", ""])
            continue
        lines.extend(table)
        for entry, row in group:
            paths = "<br>".join(f"`{md(path)}/...` ({', '.join(arches)})" for path, arches in row["matches"])
            values = (row["class"].upper(), md(entry["package"]), entry["cl"], paths, entry["category"],
                      entry["kind"], md(entry["reason"]), head.get(entry["cl"], "pending"))
            lines.append("| " + " | ".join(values) + " |")
        lines.append("")
    lines.extend(["## GCC-hardcoded cohort membership", "", "| Package | Regular CL | Lite class |",
                  "|---|---:|---|"])
    for item in catalog["gcc_cohort"]:
        cl = item["shelf_cl"]
        lines.append(f"| {md(item['package'])} | {cl} | {rows[cl]['class'].upper()} |")
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--arm", type=Path, help="pinned 20261212T102359.603158Z unpinned base manifest")
    source.add_argument("--packet", type=Path, help="Native forecast.json or complete saved forecast packet")
    parser.add_argument("--x86", type=Path, help="retained QB 19619485 x86_64 full package list")
    parser.add_argument("--receipt-sha256", help="expected digest for a raw receipt or packet")
    parser.add_argument("--write-plan", action="store_true", help="replace the workstation predicted-shelves.md")
    parser.add_argument("--fallback", action="store_true", help="render exact-path Clang build fixes as TSV")
    args = parser.parse_args(argv)
    try:
        catalog = load_catalog()
        require(not args.fallback or args.packet and not args.write_plan, "--fallback requires the Native packet")
        if args.arm:
            require(args.x86 and not args.receipt_sha256, "--arm requires --x86")
            arm, x86 = read_bytes(args.arm), read_bytes(args.x86)
            require(shelf_sha(arm) == FIRST_ARM_SHA and len(x86) == FIRST_X86_SIZE and shelf_sha(x86) == X86_SHA,
                    "retained Lite roster identity differs")
            arm_roster, x86_roster = lite_roster(arm), lite_roster(x86)
            require(len(arm_roster) == FIRST_ARM_COUNT, "first armv7l path count differs")
            forecast = map_forecast(catalog["entries"], arm_roster, x86_roster)
            require(forecast["architecture_counts"] == BASELINE_COUNTS, "Lite roster counts differ")
            rendered = render(catalog, forecast, shelf_sha(x86))
        else:
            require(not args.x86, "--x86 is only used with --arm")
            forecast, receipt_sha = load_json(args.packet, args.receipt_sha256)
            validate_receipt(forecast, catalog["entries"])
            rendered = (fallback(catalog, forecast) if args.fallback
                        else render(catalog, forecast, forecast["x86_sha256"], receipt_sha))
    except (OSError, ValueError, KeyError, TypeError, ParseError) as exc:
        parser.exit(2, f"shelf_mapping predict: {exc}\n")
    if args.write_plan:
        (HERE / "predicted-shelves.md").write_text(rendered)
    else:
        sys.stdout.write(rendered)
