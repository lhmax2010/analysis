"""Native entry point appended to the shared RPM repository reader."""

from pathlib import Path
import json
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET

from .native_coverage import ARCHES, CONF_SHA, TARGETS, WORK, json_bytes, need, packet, provider_coverage, repository


QB_BASE = "http://repos.vd.sec.samsung.net/base/tizen-10.1-base/standard/tizen-10.1-base-standard_20261022.1/"
QB_BASE_SCHEMA = "lite-qb-19641821-base-coverage-v1"


def base_recheck(inventory=None, lookup=None):
    inventory = TARGETS if inventory is None else inventory
    lookup = repository if lookup is None else lookup
    need(inventory["sha256"] == CONF_SHA, "unexpected build.conf inventory")
    repos = {}
    missing = {}
    for arch in ARCHES:
        source = QB_BASE + f"repos/base/{arch}/packages/"
        capabilities = inventory[arch]
        try:
            result = lookup(source, capabilities)
            missing[arch] = [
                name for name, row in result["requirements"].items()
                if provider_coverage(row["status"], row["providers"], arch, name) is not True
            ]
            need(result["requirements"].keys() == capabilities.keys(), "incomplete Base capability inventory")
            repos[arch] = result
        except (OSError, ValueError, KeyError, AttributeError, ET.ParseError, subprocess.SubprocessError) as exc:
            repos[arch] = {"status": "unavailable", "source": source, "error": str(exc)}
            missing[arch] = None
    return {"schema": QB_BASE_SCHEMA, "base": QB_BASE, "qb": "19641821",
            "buildconf_sha256": CONF_SHA, "queries": {arch: inventory[arch] for arch in ARCHES},
            "repos": repos, "missing_or_unverified": missing,
            "all_resolve": all(values == [] for values in missing.values())}


def base_main():
    need(WORK.resolve(strict=True) == WORK and WORK.is_dir(), "invalid workspace")
    mode = input("Lite 10.1 Base 20261022.1 [audit/export] (audit): ").strip() or "audit"
    prefix = "lite-base-20261022-coverage-"
    if mode == "export":
        name = input("Coverage workdir basename: ").strip()
        need(re.fullmatch(prefix + r"[A-Za-z0-9_-]+", name), "invalid coverage workdir")
        packet(WORK / name, int(input("First packet part (1): ").strip() or "1"))
        return 0
    need(mode == "audit", "unknown mode")
    result = base_recheck()
    work = Path(tempfile.mkdtemp(prefix=prefix, dir=WORK))
    (work / "coverage.json").write_bytes(json_bytes(result))
    for arch, entry in result["repos"].items():
        print(f"LITE_BASE_ARCH {arch} {entry['status']} {entry.get('repomd_sha256', entry.get('error', ''))}")
        missing = result["missing_or_unverified"][arch]
        print(f"LITE_BASE_MISSING {arch} {json.dumps(missing)}")
    print(f"LITE_BASE_COVERAGE all_resolve={result['all_resolve']} {work}")
    packet(work, 1)
    return 0 if result["all_resolve"] else 3


if __name__ == "__main__":
    try:
        raise SystemExit(base_main())
    except (OSError, ValueError, KeyError, AttributeError, EOFError, ET.ParseError) as exc:
        print(f"LITE_BASE_STOP {exc}", flush=True)
        raise SystemExit(2)
