"""Reproduce the x86_64 review from the four pinned build configuration inputs."""

import argparse
from collections import Counter
import difflib
from hashlib import sha256
import json
from pathlib import Path
import re
import sys


HERE = Path(__file__).resolve().parent
LITE = HERE.parent
sys.path.insert(0, str(LITE))
from buildconf_candidate import apply_recipe, split_config, verify

ARCH = "x86_64"
PINS = {
    "lite_gcc.conf": "878e6918fe497e0575479ebca509fad16b5a7949fd45d51f97dc7657dcbe458b",
    "g_gcc.conf": "5e78db500271042c3d3d58c5f6933e6ef8365aaf1a039af45b9259bdbba20ba0",
    "reg_clang.conf": "98690f234ec8b79c728ae624f3ea91b12e6db5d918c70cfacb277d798dc95e03",
    "Lite candidate": "7513de109ccc82f96ccf984c09b0cecdbee192ae1610236a1950b6ae2d5cee65",
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def x86_projection(conf):
    stack, lines = [], []
    speedpython = False
    for raw in conf.splitlines():
        line = raw.strip()
        if (directive := re.fullmatch(r"%(ifarch|ifnarch|if) (.*)", line)):
            kind, operand = directive.groups()
            if kind == "if":
                need(operand == "%speedpython", f"unsupported build conditional {line}")
                state = speedpython
            else:
                archs = operand.split()
                need(archs and all(re.fullmatch(r"(?:%arm|[A-Za-z0-9_]+)", p) for p in archs),
                     f"unsupported architecture expression {line}")
                state = (ARCH in archs) if kind == "ifarch" else (ARCH not in archs)
            stack.append((state, False))
            continue
        if line == "%else":
            need(stack and not stack[-1][1], f"unbalanced {line}")
            stack[-1] = (not stack[-1][0], True)
            continue
        if line == "%endif":
            need(stack, f"unbalanced {line}")
            stack.pop()
            continue
        need(not re.match(r"%(?:if|elif|else|endif)\b", line), f"unhandled conditional {line}")
        if not line or not all(active for active, _ in stack):
            continue
        if (opt := re.match(r"(?i)optflags:\s+(\S+)", line)) and opt[1] not in (ARCH, "*"):
            continue
        if (speed := re.fullmatch(r"%define\s+speedpython\s+([01])", line)):
            speedpython = bool(int(speed[1]))
        lines.append(raw.rstrip())
    need(not stack, "unterminated architecture conditional")
    # Cross-check the architecture selection with the existing RPM probe parser.
    _, opt = split_config(conf, ARCH)
    need(any(line.strip().startswith(f"Optflags: {ARCH} ") and line.strip().split(None, 2)[2] == opt
             for line in lines), "projected x86_64 Optflags differs from the RPM parser")
    return lines


def warnings(lines):
    lists = {}
    for line in lines:
        if line.startswith("%gcc_warning_"):
            name, *tokens = line.split()
            lists[name] = tokens
    return lists


def review_diff(left, right, a, b):
    def normalize(seq):
        for line in seq:
            if line.startswith("%gcc_warning_"):
                key, *_ = line.split()
                yield key + " [see warning-token delta]"
            else:
                yield line
    return "\n".join(difflib.unified_diff(list(normalize(left)), list(normalize(right)), a, b, n=1, lineterm="")) + "\n"


def warning_delta(left, right):
    rendered, counts = [], {}
    before, after = warnings(left), warnings(right)
    for key in sorted(before.keys() | after.keys()):
        a, b = before.get(key, []), after.get(key, [])
        if a == b:
            continue
        ca, cb = Counter(a), Counter(b)
        removed, added = ca - cb, cb - ca
        counts[key] = {"added": sum(added.values()), "removed": sum(removed.values())}
        rendered.extend(difflib.unified_diff(a, b, key + "/GCC", key + "/Clang", n=0, lineterm=""))
        rendered.append("")
    return "\n".join(rendered), counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_folder", type=Path)
    args = parser.parse_args()
    inputs = {key: (args.input_folder / key).read_bytes() for key in PINS if key != "Lite candidate"}
    inputs["Lite candidate"] = (LITE / "candidate/generated/TIZEN_KantSU2e_Lite_Clang_build.conf").read_bytes()
    for key, value in inputs.items():
        need(sha256(value).hexdigest() == PINS[key], f"SHA-256 mismatch: {key}")
    text = {key: value.decode() for key, value in inputs.items()}
    lite, candidate = text["lite_gcc.conf"], text["Lite candidate"]
    regular_gcc, regular_clang = text["g_gcc.conf"], text["reg_clang.conf"]
    recipe = json.loads((LITE / "candidate/toolchain-recipe.json").read_text())
    need(apply_recipe(lite, recipe).encode() == inputs["Lite candidate"], "candidate differs from the recipe")
    lx, cx, gx, rx = map(x86_projection, (lite, candidate, regular_gcc, regular_clang))
    for label, before, after, left, right in (("lite", lx, cx, "Lite GCC @14404267", "Lite Clang candidate"),
                                             ("regular", gx, rx, "G GCC @14452502", "regular Clang @14452507")):
        (HERE / f"{label}-x86_64.diff").write_text(review_diff(before, after, left, right))
    need(warnings(lx) == warnings(cx), "candidate changes the Lite warning lists")
    tokens, counts = warning_delta(gx, rx)
    (HERE / "regular-warning-tokens.diff").write_text(tokens)
    lite_modes, regular_modes = [next(row for row in verify(before, after) if row["arch"] == ARCH)
                                  for before, after in ((lite, candidate), (regular_gcc, regular_clang))]
    need(lite_modes["modes"] == regular_modes["modes"], "effective x86_64 tools, flags or hooks differ from donor")
    (HERE / "evidence.json").write_text(json.dumps({
        "sha256": PINS, "recipe_matches_candidate": True, "lite_warning_lists_unchanged": True,
        "regular_warning_token_counts": counts, "x86_64_effective_lite_and_regular_modes_match": True,
        "x86_64_checks": {"lite": lite_modes, "regular": regular_modes},
    }, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
