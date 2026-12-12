"""Compare regular shelf scopes with a Lite repo manifest or QB rosters."""

import argparse
import csv
from pathlib import Path
import re
import sys

if __package__:
    from .daily_update import LIMIT, SCOPE, projects
else:
    from daily_update import LIMIT, SCOPE, projects


FIELDS = ("status", "shelf_scope", "shelf_cl", "lite_depot", "lite_path", "lite_cl", "match")


def read(path):
    with path.open("rb") as stream:
        data = stream.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError(f"oversized input: {path}")
    return data


def depot(value):
    if not value.startswith("//"):
        raise ValueError(f"expected an absolute depot path: {value!r}")
    parts = value[2:].split("/")
    if (any(x in ("", ".", "..", "...") for x in parts)
            or re.search(r"[\s@#*\\\x00-\x1f\x7f]", value)):
        raise ValueError(f"invalid depot path: {value!r}")
    return value


def shelves(text):
    rows = {}
    for line, raw in enumerate(text.splitlines(), 1):
        if not raw.strip():
            continue
        m = SCOPE.fullmatch(raw)
        if not m:
            raise ValueError(f"bad shelf manifest line {line}: {raw!r}")
        scope, cl = depot(m[1]), m[2]
        rows.setdefault((scope, cl), None)
    return rows


def identify(name, path, known_depots, prefix):
    explicit = {depot(s) for s in (name, path) if s.startswith("//")}
    if len(explicit) > 1:
        raise ValueError(f"project name and path name different depots: {name!r}, {path!r}")
    if explicit:
        return explicit.pop()
    head, sep, _ = name.partition("/")
    if sep and head in known_depots:
        return depot("//" + name)
    if prefix is not None:
        return depot(prefix + "/" + name)
    return None


def mapping(shelf_text, manifest, prefix=None):
    entries = shelves(shelf_text)
    if prefix is not None:
        prefix = depot(prefix)
    known_depots = {scope.split("/")[2] for scope, _ in entries}
    # An explicit project-side //depot path can establish another depot spelling.
    parsed = projects(manifest)
    for path, detail in parsed.items():
        known_depots.update(s.split("/")[2] for s in (path, detail["name"]) if s.startswith("//"))
    lite = {}
    unidentified = set()
    for path, detail in parsed.items():
        canonical = identify(detail["name"], path, known_depots, prefix)
        if canonical is None:
            unidentified.add(path)
            continue
        lite.setdefault(canonical, []).append((path, detail["cl"]))

    rows = []
    for scope, shelf_cl in entries:
        hits = [(p, "exact" if p == scope else "shelf_covers_project")
                for p in sorted(lite) if p == scope or p.startswith(scope + "/")]
        # A package-scoped shelf may name a subfolder rather than the project root.
        roots = [p for p in lite if scope.startswith(p + "/")]
        if scope not in lite and roots:
            hits.append((max(roots, key=len), "shelf_inside_project"))
        if not hits:
            status = "unresolved" if unidentified else "absent"
            rows.append((status, scope, shelf_cl, "", "", "", ""))
            continue
        for p, match in hits:
            rows.extend(("present_same_cl" if cl == shelf_cl else "present_different_cl",
                         scope, shelf_cl, p, path, cl, match) for path, cl in sorted(lite[p]))
    return rows, sorted(unidentified)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["predict"]:
        if __package__:
            from .qb_plan.render_shelf_forecast import main as predict
        else:
            from qb_plan.render_shelf_forecast import main as predict
        return predict(argv[1:])
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("regular_shelves", type=Path)
    parser.add_argument("lite_product_manifest", type=Path)
    parser.add_argument("--depot-prefix", help="explicit Perforce root for relative repo project names")
    args = parser.parse_args(argv)
    try:
        rows, unknown = mapping(read(args.regular_shelves).decode("utf-8-sig"),
                                read(args.lite_product_manifest), args.depot_prefix)
    except (OSError, ValueError, SyntaxError) as exc:
        parser.exit(2, f"shelf_mapping: {exc}\n")
    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    writer.writerow(FIELDS)
    writer.writerows(rows)
    if unknown:
        print(f"shelf_mapping: {len(unknown)} manifest project(s) lack an explicit depot identity; "
              f"unmatched shelves are unresolved. Examples: {', '.join(unknown[:3])}", file=sys.stderr)


if __name__ == "__main__":
    main()
