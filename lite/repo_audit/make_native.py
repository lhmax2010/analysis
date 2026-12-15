"""Build the single PM review paste block from the pinned Lite build.conf."""

from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
LITE = HERE.parent
sys.path.insert(0, str(LITE))
from latest_cl.make_command import render
from repo_audit.native_coverage import ARCHES, CONF_SHA, need

DELIMITER = b"LITE_BASE_20261022_COVERAGE_PYTHON"
ANCHOR = b"TARGETS = {}  # Populated by the workstation renderer."
KEEP = {"clang", "llvm", "libllvm", "llvm-devel"}
RUNTIMES = ("compiler-rt", "libomp")


def targets(conf, arch):
    stack = []
    result = defaultdict(list)
    macros = False
    host = None
    speed = False
    for number, line in enumerate(conf.splitlines(), 1):
        line = line.split("#", 1)[0].strip()
        if line == "Macros:":
            macros = True
        elif line == ":Macros":
            macros = False
        elif not macros:
            words = line.split()
            directive = words[0] if words else ""
            if directive in ("%ifarch", "%ifnarch"):
                applies = arch in words[1:] or "%arm" in words[1:] and arch == "armv7l"
                stack.append((applies == (directive == "%ifarch"), False))
            elif directive == "%if" and words[1:] == ["%speedpython"]:
                need(speed is not None, "speedpython is undefined")
                stack.append((speed, False))
            elif directive.startswith("%if"):
                raise ValueError(f"unsupported build.conf conditional at line {number}")
            elif directive == "%else":
                valid, previously_else = stack.pop()
                need(not previously_else, "duplicate %else")
                stack.append((not valid, True))
            elif directive == "%endif":
                stack.pop()
            elif all(applies for applies, _ in stack):
                if words[:2] == ["%define", "build_hostarch"]:
                    host = words[2]
                elif words[:2] == ["%define", "speedpython"]:
                    need(words[2] in ("0", "1"), "invalid speedpython value")
                    speed = words[2] == "1"
                elif directive in ("Preinstall:", "Required:", "Support:", "VMinstall:", "Keep:"):
                    for package in words[1:]:
                        if directive == "Keep:" and package not in KEEP:
                            continue
                        if "%{build_hostarch}" in package:
                            need(host == "x86_64", "unexpected build host architecture")
                            package = package.replace("%{build_hostarch}", host)
                        need(re.fullmatch(r"[A-Za-z0-9_.+-]+", package), f"unexpanded package token at line {number}")
                        result[package].append(f"{directive[:-1]} line {number}")
    need(not stack and not macros and result, f"invalid build.conf inventory for {arch}")
    for runtime in RUNTIMES:
        result[runtime].append("Clang runtime cross-check")
    return dict(sorted(result.items()))


def payload():
    raw = (LITE / "candidate/generated/TIZEN_KantSU2e_Lite_Clang_build.conf").read_bytes()
    need(sha256(raw).hexdigest() == CONF_SHA, "unexpected Lite build.conf SHA-256")
    inputs = {"sha256": CONF_SHA, **{arch: targets(raw.decode(), arch) for arch in ARCHES}}
    lines = (HERE / "native_coverage.py").read_bytes()
    need(lines.count(ANCHOR) == 1, "missing inventory anchor")
    shared = lines.partition(b'\nif __name__ == "__main__":')[0]
    runner = (HERE / "base_recheck.py").read_bytes()
    _, marker, body = runner.partition(b"\nQB_BASE = ")
    need(marker, "missing Base audit entry point")
    return shared.replace(ANCHOR, b"TARGETS = " + json.dumps(inputs, indent=4).encode()) + marker + body


def main():
    source = payload()
    command = render(source, DELIMITER)
    (HERE / "native-base-20261022.1-command.txt").write_bytes(command)
    (HERE / "base-20261022.1-payload.sha256").write_text(sha256(source).hexdigest() + "\n")
    print("whole command SHA-256", sha256(command).hexdigest())
    print("embedded Python SHA-256", sha256(source).hexdigest())


if __name__ == "__main__":
    main()
