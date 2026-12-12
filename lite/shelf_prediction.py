"""Match pinned regular shelf entries against the two Lite package rosters."""

from collections import Counter, defaultdict
from hashlib import sha256
import re
import xml.etree.ElementTree as ET

ARCHES = ("armv7l", "x86_64")
CLASSES = ("a", "b", "c")
REGULAR_SHA = "c89e2317911e12a9725e81e63c9cc9b9aa8ec8d04f1dfb85a4609f083deb6736"
FIRST_ARM_SHA = "2fad7003ad5b211d6e6991126c6c29b39af5622af974e31f954564dc8fd9814b"
FIRST_ARM_COUNT = 2242
FIRST_X86_SIZE = 5377
SCHEMA = "lite-s18-shelf-audit-v1"
DEPOT = re.compile(r"//[^\s@#*\\\x00-\x1f\x7f]+")
PACKAGE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.+\-]*")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def shelf_sha(blob):
    return sha256(blob).hexdigest()


def scope_path(value):
    require(DEPOT.fullmatch(value) and all(p not in ("", ".", "..", "...") for p in value[2:].split("/")),
            f"invalid depot path {value!r}")
    return value


def regular_bytes(entries):
    return "".join(f"{row['scope']}/...@{row['cl']}\n" for row in entries).encode()


def lite_roster(blob):
    """Accept an unpinned base manifest or QB full-list XML/fragments."""
    source = blob.decode("utf-8-sig")
    entries = defaultdict(set)
    if source.lstrip().startswith("<"):
        require(not re.search(r"<!\s*(?:DOCTYPE|ENTITY)\b", source, re.I), "unexpected XML DTD")
        try:
            root = ET.fromstring(source)
        except ET.ParseError:
            text = re.sub(r"\A\s*<\?xml\s+[^?]*\?>", "", source, count=1)
            root = ET.fromstring(f"<qb>{text}</qb>")
        def local(node):
            return node.tag.rsplit("}", 1)[-1]

        is_package = local(root) == "package"
        require(is_package or not (root.text or "").strip(), "unexpected text in QB package list")
        for node in ([root] if is_package else list(root)):
            match = re.fullmatch(r"(//.+)/\.\.\.@([1-9][0-9]*)", node.get("revision", ""))
            require(local(node) == "package" and match and not list(node)
                    and not (node.text or "").strip() and not (node.tail or "").strip(),
                    "invalid QB package record")
            path = scope_path(match[1])
            entries[path].add(path.rsplit("/", 1)[-1])
            name = node.get("name", "")
            if PACKAGE.fullmatch(name):
                entries[path].add(name)
    else:
        for value in source.splitlines():
            require(value.endswith("/..."), "expected an unpinned base-manifest scope")
            path = scope_path(value[:-4])
            require(path not in entries, f"duplicate base-manifest path: {path}")
            entries[path].add(path.rsplit("/", 1)[-1])
    require(entries, "empty Lite roster")
    return entries


def map_forecast(entries, arm, x86):
    rosters = dict(zip(ARCHES, (arm, x86)))
    names = defaultdict(set)
    for roster in rosters.values():
        for path, aliases in roster.items():
            for alias in aliases:
                names[alias].add(path)
    rows = []
    for entry in entries:
        scope = entry["scope"]
        if any(scope in roster for roster in rosters.values()):
            classification, paths = "a", [scope]
        else:
            names_to_check = {scope.rsplit("/", 1)[-1], entry["package"]}
            paths = sorted(set().union(*(names[name] for name in names_to_check)))
            classification = "b" if paths else "c"
        matches = [[path, [arch for arch, roster in rosters.items() if path in roster]] for path in paths]
        rows.append({"cl": entry["cl"], "class": classification, "matches": matches})
    counts = Counter(row["class"] for row in rows)
    return {"rows": rows, "counts": {item: counts[item] for item in CLASSES},
            "architecture_counts": {"armv7l": len(arm), "x86_64": len(x86), "shared": len(arm.keys() & x86.keys())}}
