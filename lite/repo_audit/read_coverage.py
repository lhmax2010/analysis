"""Render the verified Native repository matrix and the conditional Lite Base decision."""

import argparse
from html import escape
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from hq_submission.read_receipts import load_json
from repo_audit.base_recheck import QB_BASE, QB_BASE_SCHEMA
from repo_audit.native_coverage import ARCHES, CONF_SHA, GBS_SHA, REPOS, SCHEMA, need, provider_coverage

LABELS = (*REPOS, "regular-product-mirror")
TOOLCHAIN = ("clang", "llvm-devel", "llvm", "libllvm", "compiler-rt", "libomp")
ACCEL = "clang-accel-x86_64-armv7l"


def md(value):
    return escape(str(value)).replace("|", "&#124;").replace("\n", " ")


def query(result, repo, arch, text):
    entry = result["repos"][f"{repo}/{arch}"]
    if entry["status"] != "checked":
        return entry["status"], []
    capability = entry["requirements"][text]
    return capability["status"], capability["providers"]


def available(result, repo, arch, text):
    status, providers = query(result, repo, arch, text)
    return provider_coverage(status, providers, arch, text)


def decision(result):
    holes = sorted({text for text, tags in result["queries"]["armv7l"].items()
                    if any(tag == "PM capability check" or tag.startswith(("product-lib/", "org.tizen.tv-viewer/"))
                           for tag in tags)})
    known = [(arch, name) for arch in ARCHES for name in TOOLCHAIN] + [("armv7l", ACCEL)]
    deps = [available(result, "gcc-lite-base", "armv7l", text) for text in holes]
    compiler = [available(result, "gcc-lite-base", arch, name) for arch, name in known]
    gcc_missing = [f"{arch} {name}" for (arch, name), present in zip(known, compiler) if present is False]
    compiler_state = ("missing " + ", ".join(gcc_missing) if gcc_missing
                      else "unverified" if None in compiler else "all queried LLVM packages and runtimes present")
    if result["log_issues"] or None in deps or None in compiler:
        finding = "Retain the HQ hold. Unreadable metadata or unresolved log evidence blocks a Base decision."
    elif (all(compiler) and all(
            available(result, "llvm-base", "armv7l", text) is False
            and available(result, "gcc-lite-base", "armv7l", text) is False
            and available(result, "regular-product-mirror", "armv7l", text) is True for text in holes)):
        finding = ("The unresolved capabilities are Product dependencies and the audited Lite 10.1 Base supplies "
                   "the toolchain. Use Lite 10.1 for the first QB after checking the exact QB snapshot and Product. "
                   "OBS Lite migration stays off the first QB critical path.")
    elif all(deps) and all(compiler):
        finding = ("GCC Lite Base 10.1 is a candidate for the first LLVM Lite QB. Rerun the GBS matrix and "
                   "verify build-root closure before selecting it. OBS migration is conditional on those results.")
    elif (all(deps)
          and any(available(result, "llvm-base", "armv7l", text) is False
                  and available(result, "lite-product", "armv7l", text) is False for text in holes)):
        finding = ("The two current Bases alone do not establish a usable input. A Lite 10.1 Base with the "
                   "verified LLVM toolchain and compatible dependency closure is required unless PM identifies an "
                   "equivalent vetted Base. With no equivalent Base, the Lite OBS migration is on the critical path.")
    else:
        finding = ("Retain the HQ hold. Resolve remaining provider gaps or resolver selection before choosing a Base. "
                   "Provider presence by itself does not establish closure.")
    return holes, compiler_state, finding


def render(result, sha):
    need(result.get("schema") == SCHEMA and result.get("buildconf_sha256") == CONF_SHA
         and result.get("gbs_summary_sha256") == GBS_SHA, "repository audit input identity differs")
    need(set(result["repos"]) == {f"{repo}/{arch}" for repo in LABELS for arch in ARCHES},
         "repository census is incomplete")
    holes, compiler_state, finding = decision(result)
    lines = ["# Lite repository coverage", "", f"Receipt SHA-256 `{sha}`.", "",
             f"GCC Lite 10.1 toolchain coverage · {md(compiler_state)}.", "", finding, "",
             "The HQ handoff remains blocked pending PM review.", "", "## armv7l dependency failures", "",
             "| Requirement | LLVM Base 10.0 | GCC Lite Base 10.1 | Lite Product | Regular Product mirror |",
             "|---|---|---|---|---|"]
    for text in holes:
        cells = []
        for repo in LABELS:
            value = available(result, repo, "armv7l", text)
            cells.append({True: "Provider", False: "No eligible provider in evidence", None: "Unverified"}[value])
        lines.append("| " + " | ".join([md(text), *cells]) + " |")
    lines.extend(["", "## Repository inputs", ""])
    for key, entry in result["repos"].items():
        fingerprint = entry.get("repomd_sha256", entry.get("error"))
        unchanged = entry.get("matches_gbs_repomd")
        detail = {True: " · matches GBS", False: " · differs from GBS"}.get(unchanged, "")
        lines.append(f"- {key} · {md(entry['status'])} · {md(fingerprint)}{detail}")
    if result["log_issues"]:
        lines.extend(["", "## Log lines requiring review", "", *("- " + md(line) for line in result["log_issues"])])
    for arch in ARCHES:
        lines.extend(["", f"## {arch} provider matrix", "",
                      "| Requirement | Source | LLVM Base 10.0 | GCC Lite Base 10.1 | Lite Product | Regular Product mirror |",
                      "|---|---|---|---|---|---|"])
        for text, reasons in sorted(result["queries"][arch].items()):
            values = []
            for repo in LABELS:
                status, found = query(result, repo, arch, text)
                entries = {f"{p[0]} {p[1]} ({p[2]})" + {False: " · version mismatch",
                           None: " · version unverified", True: ""}[p[5]] for p in found}
                values.append("<br>".join(md(item) for item in sorted(entries)) if entries else
                              "—" if status == "checked" else md(status))
            lines.append("| " + " | ".join([md(text), md(", ".join(reasons)), *values]) + " |")
    return "\n".join(lines) + "\n"


def render_base(result, sha):
    need(result.get("schema") == QB_BASE_SCHEMA and result.get("base") == QB_BASE
         and result.get("qb") == "19641821" and result.get("buildconf_sha256") == CONF_SHA,
         "unexpected QB Base audit identity")
    need(set(result["repos"]) == set(ARCHES) == set(result["queries"]), "QB Base audit is incomplete")
    lines = ["# Lite QB 19641821 Base coverage", "", f"Receipt SHA-256 `{sha}`.", ""]
    computed = {}
    for arch in ARCHES:
        entry = result["repos"][arch]
        lines += [f"## {arch}", "", md(entry.get("repomd_sha256", entry.get("error"))), ""]
        if entry["status"] != "checked":
            computed[arch] = None
            continue
        need(entry["requirements"].keys() == result["queries"][arch].keys(), "incomplete Base provider rows")
        computed[arch] = []
        lines += ["| Capability | Directive | Providers | Coverage |", "|---|---|---|---|"]
        for name, tags in result["queries"][arch].items():
            row = entry["requirements"][name]
            present = provider_coverage(row["status"], row["providers"], arch, name)
            if present is not True:
                computed[arch].append(name)
            providers = ", ".join(f"{p[0]} {p[1]} ({p[2]})" for p in row["providers"])
            lines.append(f"| {md(name)} | {md(', '.join(tags))} | {md(providers) or '—'} | "
                         f"{ {True: 'yes', False: 'missing', None: 'unverified'}[present]} |")
        lines.append("")
    need(computed == result["missing_or_unverified"]
         and result["all_resolve"] is all(items == [] for items in computed.values()), "Base summary differs from provider rows")
    lines[4:4] = ["All queries resolve." if result["all_resolve"] else "Base capability coverage is incomplete.", ""]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path)
    parser.add_argument("--sha256", help="expected SHA-256 for a detached packet or raw JSON")
    args = parser.parse_args()
    try:
        result, sha = load_json(args.receipt, args.sha256)
        reader = render_base if result.get("schema") == QB_BASE_SCHEMA else render
        print(reader(result, sha), end="")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, f"LITE_REPO_RECEIPT_ERROR {exc}\n")


if __name__ == "__main__":
    main()
