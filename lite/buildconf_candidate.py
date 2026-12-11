"""Generate a Lite Clang review candidate using a PM-reviewed exact-edit recipe."""

import argparse
import difflib
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
ARCHES = ("armv7l", "x86_64")
HOOKS = ("prep", "__spec_prep_pre", "build", "__spec_build_pre", "install", "__spec_install_pre")
OUTPUT = "TIZEN_KantSU2e_Lite_Clang_build.conf"
INITIAL = "878e6918fe497e0575479ebca509fad16b5a7949fd45d51f97dc7657dcbe458b"
MACRO_PATH = "/usr/lib/rpm/macros:/usr/lib/rpm/macros.d/macros.*"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def protected(line):
    m = re.match(r"\s*Optflags:\s*(\S+)", line)
    return ("sec_buildconf" in line or "gcc_warning" in line or line.lstrip().startswith("Order:")
            or "Build Config Item Version" in line
            or m is not None and m[1] not in ARCHES)


def apply_recipe(original, recipe):
    need(recipe.get("donor_gcc_cl") == 14452502 and recipe.get("donor_clang_cl") == 14452507,
         "wrong donor reference CLs")
    for field in ("donor_gcc_sha256", "donor_clang_sha256"):
        need(re.fullmatch(r"[a-f0-9]{64}", recipe.get(field, "")), f"missing provenance field: {field}")
    steps = recipe.get("edits", [])
    used = set()
    work = original
    for s in steps:
        group, before, after = (s[k] for k in ("group", "before", "after"))
        need(group in {"toolchain_macros", "clang_accel", "dependencies", "optflags", "hooks"},
             f"unknown toolchain edit group: {group}")
        need(before and before.endswith("\n") and (not after or after.endswith("\n")) and before != after,
             f"invalid exact edit: {group}")
        changes = [line[2:] for line in difflib.ndiff(before.splitlines(), after.splitlines()) if line[:2] in ("+ ", "- ")]
        need(changes and not any(protected(line) for line in changes), f"protected content change: {group}")
        hits = list(re.finditer(r"(?m)^" + re.escape(before), work))
        need(len(hits) == 1, f"exact {group} anchor occurs {len(hits)} times; recipe needs review")
        start, stop = hits[0].span()
        work = work[:start] + after + work[stop:]
        used.add(group)
    need(used == {"toolchain_macros", "clang_accel", "dependencies", "optflags", "hooks"},
         "incomplete toolchain recipe")
    need([s for s in original.splitlines() if protected(s)] == [s for s in work.splitlines() if protected(s)],
         "Lite product or out-of-scope architecture directives changed")
    return work


def split_config(conf, arch):
    """Keep every active Macros block in source order; fail on unclear eligibility."""
    blocks, stack, opt = [], [], []
    speedpython = False
    content = None
    directive = re.compile(r"^%(ifn?arch|ifn?os|if|else|endif)\b(?:\s+(.*))?$")
    for n, line in enumerate(conf.splitlines(keepends=True), 1):
        s = line.strip()
        if content is not None:
            if s == ":Macros":
                eligible, data, first = content
                if eligible:
                    blocks.append((first, n, "".join(data)))
                content = None
            else:
                need(s != "Macros:", f"nested Macros at line {n}")
                content[1].append(line)
            continue
        m = directive.fullmatch(s)
        if m:
            key, args = m[1], m[2] or ""
            if key.startswith("if"):
                tokens = args.split()
                if (key in ("ifarch", "ifnarch") and tokens
                        and all(a == "%arm" or re.fullmatch(r"[A-Za-z0-9_]+", a) for a in tokens)):
                    # RPM's %arm includes armv7l but not x86_64, the only two probe targets.
                    state = arch in tokens or "%arm" in tokens and arch == "armv7l"
                    stack.append((state if key == "ifarch" else not state, False))
                elif key == "if" and args == "%speedpython":
                    stack.append((speedpython, False))
                else:
                    stack.append((None, False))
            elif key == "else":
                need(stack and not stack[-1][1], f"unexpected else at line {n}")
                state, _ = stack[-1]
                stack[-1] = (None if state is None else not state, True)
            else:
                need(stack, f"unmatched endif at line {n}")
                stack.pop()
            continue
        need(s != ":Macros", f"unmatched Macros end at line {n}")
        speed = re.fullmatch(r"%define\s+speedpython\s+([01])", s)
        if speed and not any(x is False for x, _ in stack):
            speedpython = bool(int(speed[1])) if all(x is not None for x, _ in stack) else None
        flag = re.match(rf"^Optflags:\s+{arch}\s+(.*)$", s)
        if s != "Macros:" and not flag:
            continue
        inactive = any(x is False for x, _ in stack)
        need(inactive or all(x is not None for x, _ in stack), f"unresolved build condition for line {n} on {arch}")
        if s == "Macros:":
            content = not inactive, [], n
        elif not inactive:
            opt.append(flag[1])
    need(not stack and content is None and blocks and len(opt) == 1, f"unbalanced or ambiguous config for {arch}")
    return blocks, opt[0]


def rpm_eval(macros, arch, expr, *defines):
    args = ["rpm", "--macros", MACRO_PATH + ":" + str(macros), "--define", "_target_cpu " + arch,
            "--define", f"_host {arch}-tizen-linux"]
    for item in defines:
        args += ["--define", item]
    result = subprocess.run(args + ["--eval", expr], capture_output=True, text=True, check=True, timeout=20)
    need(not result.stderr.strip(), f"RPM macro diagnostics on {arch}: {result.stderr.strip()}")
    return result.stdout.strip()


def without_exports(expansion):
    return [line for line in expansion.splitlines() if not re.fullmatch(
        r"\s*export (AR=.* RANLIB=.*|CC=.* CXX=.*);\s*", line)]


def verify(original, candidate):
    receipt = []
    need(not re.search(r"clang[_-](?:un)?force|U1_PREP_PROBE", candidate, re.I),
         "the Lite baseline candidate must not enable U1 forcing")
    with tempfile.TemporaryDirectory(dir=HERE, prefix=".rpm-eval-") as scratch:
        root = Path(scratch)
        for arch in ARCHES:
            old, old_opt = split_config(original, arch)
            new, new_opt = split_config(candidate, arch)
            # Optflags commonly references config-level %define, outside Macros.
            # Expose these specific flag definitions without importing other OBS
            # configuration syntax into the RPM macro file.
            for kind, conf, blocks in (("before", original, old), ("candidate", candidate, new)):
                top_flags = re.findall(r"(?m)^%define\s+(__global_cflags|__optflags)\s+([^\r\n]+)$", conf)
                need(len({name for name, _ in top_flags}) == len(top_flags), "duplicate config-level Optflags definitions")
                path = root / kind
                path.write_text("".join(body for _, _, body in blocks) +
                                "".join(f"%{name} {value}\n" for name, value in top_flags))
            src, dst = root / "before", root / "candidate"
            old_expanded = rpm_eval(src, arch, old_opt)
            guises = {}
            for toolchain in ("clang", "gcc"):
                defs = () if toolchain == "clang" else ("_toolchain_override gcc",)
                resolved = rpm_eval(dst, arch, "%{_toolchain} %{__cc} %{__cxx} %{__ar} %{__ranlib}", *defs).split()
                need(len(resolved) == 5 and resolved[0] == toolchain, f"toolchain probe failed for {arch}/{toolchain}")
                if toolchain == "clang":
                    need(resolved[1].endswith("-clang") and resolved[2].endswith("-clang++")
                         and resolved[3:] == ["llvm-ar", "llvm-ranlib"], f"unexpected clang tools: {resolved}")
                else:
                    need(resolved[1].endswith("-gcc") and resolved[2].endswith("-g++")
                         and resolved[3:] == ["gcc-ar", "gcc-ranlib"], f"unexpected GCC override tools: {resolved}")
                flags = rpm_eval(dst, arch, new_opt, *defs)
                thumb_count = flags.split().count("-mthumb")
                need("%{" not in flags and thumb_count == (1 if arch == "armv7l" else 0),
                     f"unresolved Optflags or incorrect -mthumb count on {arch}/{toolchain}")
                required = ("-Os", "-fstack-protector") if toolchain == "clang" else ("-O2", "-fstack-protector-strong")
                need(all(f in flags.split() for f in required), f"unexpected optimization flags for {arch}/{toolchain}")
                hooks = {}
                for hook in HOOKS:
                    expr = "%{?" + hook + "}"
                    controls = ("___build_pre echo LITE_PREP_PROBE", "__ar probe-ar", "__ranlib probe-ranlib",
                                "__cc probe-cc", "__cxx probe-cxx")
                    before = rpm_eval(src, arch, expr, *controls)
                    after = rpm_eval(dst, arch, expr, *controls, *defs)
                    old_lines, new_lines = without_exports(before), without_exports(after)
                    if before:
                        it = iter(new_lines)
                        need(all(line in it for line in old_lines),
                             f"effective baseline hook lines changed in {hook} on {arch}/{toolchain}")
                    if hook in ("prep", "__spec_prep_pre", "build", "install"):
                        need("export AR=probe-ar RANLIB=probe-ranlib;" in after,
                             f"effective AR export missing in {hook} on {arch}/{toolchain}")
                    if hook in ("__spec_prep_pre", "build", "install"):
                        need("export CC=probe-cc CXX=probe-cxx;" in after,
                             f"effective CC export missing in {hook} on {arch}/{toolchain}")
                    hooks[hook] = after
                guises[toolchain] = {"tools": resolved, "optflags": flags, "thumb_count": thumb_count, "hooks": hooks}
            receipt.append({"arch": arch, "ordered_macro_blocks": [[start, end] for start, end, _ in new],
                            "baseline_optflags": old_expanded, "modes": guises,
                            "probe_host": f"{arch}-tizen-linux", "u1_forcing": False})
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gcc_config", type=Path)
    parser.add_argument("toolchain_recipe", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--gcc-sha256", default=INITIAL)
    parser.add_argument("--recipe-sha256", required=True)
    args = parser.parse_args()
    out = args.output_dir.resolve()
    need(out != HERE and out.is_relative_to(HERE) and not out.exists(), "use a new Lite-local output directory")
    gcc, raw_recipe = args.gcc_config.read_bytes(), args.toolchain_recipe.read_bytes()
    need(sha(gcc) == args.gcc_sha256, "Lite GCC input SHA-256 mismatch")
    need(sha(raw_recipe) == args.recipe_sha256, "reviewed recipe SHA-256 mismatch")
    original = gcc.decode("utf-8")
    candidate = apply_recipe(original, json.loads(raw_recipe))
    flags = verify(original, candidate)
    diff = "".join(difflib.unified_diff(original.splitlines(keepends=True), candidate.splitlines(keepends=True),
                                        fromfile="Lite_GCC_build.conf", tofile=OUTPUT))
    out.mkdir()
    (out / OUTPUT).write_bytes(candidate.encode())
    (out / (OUTPUT + ".diff")).write_text(diff)
    (out / "rpm-eval.json").write_text(json.dumps({"gcc_sha256": sha(gcc), "clang_sha256": sha(candidate.encode()),
                                                  "recipe_sha256": sha(raw_recipe), "architectures": flags},
                                                 indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
