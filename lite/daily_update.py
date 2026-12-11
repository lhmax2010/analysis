"""Read the published Lite inputs and keep immutable, local daily snapshots."""

import base64
import csv
import hashlib
from datetime import datetime, timezone
from html.parser import HTMLParser
import fcntl
import io
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
from urllib.error import HTTPError
from urllib.parse import unquote, urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, build_opener
import xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo
import zlib


MANIFEST_PARENT = Path("/home1/chengkai/vd-tree/manifest")
PRODUCT_ROOT = "PRECEDENCE/26_Tizen_Lite/KantSU2e"
ARCHES = ("armv7l", "x86_64")
MANIFEST_FILES = {"armv7l": "base-manifest.xml", "x86_64": "base-manifest.x86_64.xml"}
PATH_TABLES = {"armv7l": "path-cl.tsv", "x86_64": "path-cl.x86_64.tsv"}
RELEASE = re.compile(r"TIZEN-26-Tizen-Lite-KantSU2e-RELEASE_([0-9]{8})\.([0-9]+)")
BASE = re.compile(r"tizen-10\.1-base-standard_[0-9]{8}\.[0-9]+")
REV = re.compile(r"(?:vbs-[^\s]+-0-)?([1-9][0-9]*)")
CL = re.compile(r"[1-9][0-9]*")
SCOPE = re.compile(r"(//[^\s@#*]+?)/\.\.\.@([1-9][0-9]*)")
CONF = "//SHARED/PLATFORM_LICENSE/REL_BUILD_CONFIG/TV/TIZENPROD_Prj/TV/TIZEN_KantSU2e_build.conf"
KNOWN = {"14404267": "878e6918fe497e0575479ebca509fad16b5a7949fd45d51f97dc7657dcbe458b"}
LEDGER = ("shelf_scope", "shelf_cl", "project_path", "source_package", "adapted_base_cl", "evidence")
LIMIT = 8 << 20
RELEASE_PREVIEW = 180


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def json_bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode()


def tsv(header, rows):
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return stream.getvalue().encode()


def regular(path):
    need(not path.is_symlink() and path.is_file(), f"not a regular input: {path}")
    with path.open("rb") as stream:
        blob = stream.read(LIMIT + 1)
    need(len(blob) <= LIMIT, f"input too large: {path}")
    return blob


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError(f"unexpected HTTP redirect: {req.full_url}")


class DirectoryLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.links.extend(v for k, v in attrs if k == "href" and v)


def relative(value):
    need(bool(re.fullmatch(r"[A-Za-z0-9_./-]+", value))
         and not value.startswith("/") and not value.endswith("/")
         and all(part not in ("", ".", "..") for part in value.split("/")),
         f"invalid publication-relative path: {value}")
    return value


class Publication:
    def __init__(self, root):
        self.root = root.rstrip("/")
        self.url = urlsplit(self.root)
        need(unquote(self.url.path).endswith("/" + PRODUCT_ROOT), "wrong Lite publication subtree")
        need(not self.url.query and not self.url.fragment, "invalid publication root")
        if self.url.scheme:
            need(self.url.scheme in ("http", "https") and self.url.hostname
                 and self.url.username is None and self.url.password is None, "invalid publication URL")
            self.opener = build_opener(ProxyHandler({}), NoRedirect())
        else:
            self.local = Path(self.root)
            need(self.local.is_absolute() and self.local.is_dir(), "publication is not an absolute directory")

    def fetch(self, rel):
        if self.url.scheme:
            with self.opener.open(self.root + "/" + rel, timeout=30) as stream:
                data = stream.read(LIMIT + 1)
            need(len(data) <= LIMIT, f"publication input too large: {rel}")
            return data
        target = self.local / rel
        need(target.resolve().is_relative_to(self.local.resolve()), f"publication path escaped: {rel}")
        return regular(target)

    def listing(self):
        if not self.url.scheme:
            entries = sorted(p.name for p in self.local.iterdir() if p.is_dir())
            return [name for name in entries if RELEASE.fullmatch(name)], ("release-index.json", json_bytes(entries))
        raw = self.fetch("")
        parser = DirectoryLinks()
        parser.feed(raw.decode("utf-8", errors="replace"))
        names = set()
        for href in parser.links:
            link = urlsplit(href)
            if link.query or link.fragment or link.username or link.password:
                continue
            path = unquote(link.path).rstrip("/")
            if link.netloc and (link.scheme not in ("", self.url.scheme) or link.netloc != self.url.netloc):
                continue
            if not link.netloc and link.scheme:
                continue
            prefix = unquote(self.url.path) + "/"
            if path.startswith(prefix):
                path = path[len(prefix):]
            elif path.startswith("./"):
                path = path[2:]
            if RELEASE.fullmatch(path):
                names.add(path)
        return sorted(names), ("release-index.html", raw)


def select_release(names, day):
    found = {}
    for name in names:
        match = RELEASE.fullmatch(name)
        if match and match[1] == day.replace("-", ""):
            num = int(match[2])
            need(num not in found or found[num] == name, f"ambiguous release suffix: {num}")
            found[num] = name
    need(found, f"no Lite release published for {day}; no fallback to another day or QB")
    return [found[n] for n in sorted(found)]


def report_listing(pub, now, local, out):
    day = local.date().isoformat()
    print(f"RELEASE_INDEX_REQUEST root={pub.root}/ day={day} publication_clock={local.isoformat()}", flush=True)
    try:
        names, index = pub.listing()
    except HTTPError as exc:
        print(f"HOLD stage=release-index http_status={exc.code} root={pub.root}/", flush=True)
        return None
    except (OSError, ValueError) as exc:
        print(f"HOLD stage=release-index root={pub.root}/ reason={str(exc)!r}", flush=True)
        return None
    stamp = now.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    snapshot = archive(directory(out / "release-indexes"), stamp,
                       {index[0]: index[1], "release-list.json": json_bytes(names)})
    print(f"RELEASE_INDEX_OK count={len(names)} sha256={sha(index[1])} snapshot={snapshot}")
    # Bound the number of compact terminal lines, even on a long-running mirror.
    preview = names if len(names) <= RELEASE_PREVIEW else names[-RELEASE_PREVIEW:]
    for i in range(0, len(preview), 2):
        print("PUBLISHED", *preview[i:i + 2])
    if len(names) > len(preview):
        print(f"RELEASE_INDEX_PREVIEW omitted={len(names) - len(preview)} full_list={snapshot}/release-list.json")
    try:
        candidates = select_release(names, day)
    except ValueError as exc:
        print(f"HOLD stage=release-selection day={day} reason={str(exc)!r}", flush=True)
        if len(names) > len(preview):
            emit_packet("published-releases", json_bytes(names))
        return None
    print(f"SELECTED day={day} release={candidates[0]} same_day_count={len(candidates)}", flush=True)
    return index, names, candidates


def element(raw, tag):
    need(not re.search(rb"<!\s*(?:DOCTYPE|ENTITY)\b", raw, re.I), "unexpected XML DTD/entity")
    root = ET.fromstring(raw)
    need(root.tag.split("}")[-1] == tag, f"expected XML <{tag}>")
    return root


def projects(raw):
    root = element(raw, "manifest")
    result = {}
    for child in root:
        tag = child.tag.split("}")[-1]
        need(tag not in ("include", "submanifest", "remove-project", "extend-project"),
             f"manifest contains an unresolved {tag}")
        if tag != "project":
            continue
        path, name, revision = (child.get(k, "") for k in ("path", "name", "revision"))
        match = REV.fullmatch(revision)
        need(path and name and match and not re.search(r"[\x00-\x1f\x7f]", path + name),
             f"unsupported project line: {path!r}")
        need(path not in result, f"duplicate project path: {path}")
        need(not any(node.tag.split("}")[-1] == "project" for node in child.iter() if node is not child),
             f"nested project under {path}")
        result[path] = {"name": name, "cl": match[1], "revision": revision}
    need(result, "empty repo manifest")
    return result


def buildinfo(raw, release):
    root = element(raw, "build")
    def get(key):
        values = [(node.text or "").strip() for node in root.findall(key)]
        need(len(values) == 1 and bool(values[0]), f"missing or duplicate build.xml field: {key}")
        return values[0]
    need(get("id") == release, "build.xml id does not match the selected Lite publication")
    base_url = get("base_repo")
    base = base_url.rstrip("/").rsplit("/", 1)[-1]
    need(BASE.fullmatch(base), f"unexpected Base version: {base}")
    revision = get("buildconf_version")
    path, _, cl = revision.rpartition("@")
    need(path == CONF and CL.fullmatch(cl), f"unexpected Lite GCC build.conf reference: {revision}")
    token = get("buildconf")
    match = re.fullmatch(r"([0-9a-f]{32}|[0-9a-f]{40}|[0-9a-f]{64})-build\.conf", token)
    need(match, f"unexpected published build.conf token: {token}")
    return base_url, base, revision, cl, token


def difference(old, new, before, after):
    def transition(key):
        return {"previous": before.get(key), "today": after[key],
                "changed": before[key] != after[key] if before else None}
    return {
        "previous_day": before.get("day"),
        "base": transition("base"),
        "base_url": transition("base_url"),
        "buildconf_sha256": transition("buildconf_sha256"),
        "buildconf_ref": transition("buildconf_ref"),
        "projects_added": [{"path": p, **new[p]} for p in sorted(new.keys() - old.keys())] if before else [],
        "projects_removed": [{"path": p, **old[p]} for p in sorted(old.keys() - new.keys())],
        "project_cls_changed": [{"path": p, "before": old[p], "after": new[p]}
                                for p in sorted(old.keys() & new.keys()) if old[p]["cl"] != new[p]["cl"]],
        "project_names_changed": [{"path": p, "before": old[p], "after": new[p]}
                                  for p in sorted(old.keys() & new.keys()) if old[p]["name"] != new[p]["name"]],
    }


def delta_table(changes, old, new):
    return tsv(("change", "path", "old_name", "old_cl", "new_name", "new_cl"),
               [(kind, item["path"], old.get(item["path"], {}).get("name", ""),
                 old.get(item["path"], {}).get("cl", ""), new.get(item["path"], {}).get("name", ""),
                 new.get(item["path"], {}).get("cl", ""))
                for kind in ("projects_added", "projects_removed", "project_cls_changed", "project_names_changed")
                for item in changes[kind]])


def parse_shelves(raw, ledger):
    shelves = set()
    for no, line in enumerate(raw.decode("utf-8").splitlines(), 1):
        match = SCOPE.fullmatch(line)
        need(match, f"unsupported line {no} in shelve-manifest.txt")
        key = match[1], match[2]
        need(key not in shelves, f"duplicate shelf line {no}")
        shelves.add(key)
    rows = {}
    if ledger is not None:
        reader = csv.DictReader(io.StringIO(ledger.decode("utf-8"), newline=""), delimiter="\t")
        need(tuple(reader.fieldnames or ()) == LEDGER, "wrong shelf-bases.tsv header")
        for row in reader:
            need(None not in row and all(row.values()), f"malformed shelf ledger line {reader.line_num}")
            scope, cl, path, package, base, evidence = (row[k] for k in LEDGER)
            need(SCOPE.fullmatch(f"{scope}/...@{cl}") and CL.fullmatch(base)
                 and re.fullmatch(r"[A-Za-z0-9_.+\-]+", package)
                 and not re.search(r"[\x00-\x1f\x7f]", path + evidence),
                 f"invalid shelf provenance line {reader.line_num}")
            per_shelf = rows.setdefault((scope, cl), {})
            need(path not in per_shelf, f"duplicate project in shelf ledger line {reader.line_num}")
            per_shelf[path] = row
    return shelves, rows


def reconcile(shelves, ledger, today):
    records = []
    for scope, cl in sorted(shelves):
        key = scope, cl
        if key not in ledger:
            records.append({"shelf_scope": scope, "shelf_cl": cl, "status": "missing_provenance"})
            continue
        for path, row in sorted(ledger[key].items()):
            current = {arch: today[arch][path]["cl"] for arch in ARCHES if path in today[arch]}
            changed = [arch for arch in ARCHES if arch in current and current[arch] != row["adapted_base_cl"]]
            status = ("project_removed" if not current else "needs_readaptation" if changed else "unchanged")
            records.append(dict(row, today_base_cl=current.get("armv7l"), today_base_cls=current,
                                changed_architectures=changed, status=status))
    return records


def directory(path):
    need(not path.is_symlink(), f"invalid output directory: {path}")
    path.mkdir(mode=0o700, exist_ok=True)
    need(path.is_dir() and not path.is_symlink(), f"invalid output directory: {path}")
    return path


def archive(parent, name, files):
    dest = parent / name
    need(not dest.exists() and not dest.is_symlink(), f"existing snapshot: {dest}")
    stage = Path(tempfile.mkdtemp(prefix=".stage-", dir=parent))
    try:
        for filename, data in files.items():
            (stage / filename).write_bytes(data)
        stage.rename(dest)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    return dest


def baseline_history(baselines, day):
    entries = sorted(p for p in baselines.iterdir() if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", p.name)
                     and p.name < day)
    if not entries:
        return {arch: {} for arch in ARCHES}, {}
    path = entries[-1]
    need(not path.is_symlink() and path.is_dir(), f"invalid previous baseline: {path}")
    receipt = json.loads(regular(path / "receipt.json"))
    need(receipt["day"] == path.name, "previous baseline receipt changed")
    previous = {}
    for arch in ARCHES:
        manifest = regular(path / MANIFEST_FILES[arch])
        need(sha(manifest) == receipt["manifests"][arch]["sha256"],
             f"previous baseline manifest changed: {arch}")
        previous[arch] = projects(manifest)
    return previous, receipt


def emit_packet(name, data, override=None):
    # Bound the terminal response. A specific part can be requested from an
    # already retained snapshot through the same reviewed launcher.
    blob = base64.b64encode(zlib.compress(data, 9)).decode()
    parts = [blob[i:i + 160] for i in range(0, len(blob), 160)]
    print(f"PACKET {name} sha256={sha(data)} encoding=zlib+base64 parts={len(parts)}")
    if override is None and len(parts) > 180:
        print("PACKET_RETAINED use source.json return_part with the same launcher for one numbered part")
    else:
        need(override is None or type(override) is int and 1 <= override <= len(parts), "invalid return_part")
        for i in ([override] if override else range(1, len(parts) + 1)):
            print(f"PART {i:04d}/{len(parts):04d} {parts[i-1]}")


def run(out, cfg, now):
    if "return_snapshot" in cfg:
        replay = cfg["return_snapshot"]
        kind, stamp, filename = replay.split("/")
        names = {"baselines": {"changes.json", "receipt.json", "build.xml", "published-build.conf",
                               "release-list.json", *MANIFEST_FILES.values(), *PATH_TABLES.values()},
                 "shelf-reports": {"shelves.json", "shelve-manifest.txt", "shelf-bases.tsv"},
                 "release-indexes": {"release-list.json", "release-index.html", "release-index.json"}}
        need(kind in names and filename in names[kind] and
             bool(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}" if kind == "baselines"
                               else r"[0-9]{8}T[0-9]{12}Z", stamp)), "invalid return_snapshot")
        root = out / kind
        need(root.is_dir() and not root.is_symlink(), "invalid archive directory")
        snapshot = root / stamp
        need(snapshot.is_dir() and not snapshot.is_symlink(), "invalid snapshot directory")
        emit_packet(replay, regular(snapshot / filename), cfg.get("return_part"))
        return 0

    local = now.astimezone(ZoneInfo(cfg["publication_timezone"])) if "publication_timezone" in cfg else now.astimezone()
    day = local.date().isoformat()
    pub = Publication(cfg["precedence_root"])
    listing = report_listing(pub, now, local, out)
    if listing is None:
        return 2
    index, names, candidates = listing
    release = candidates[0]
    meta = pub.fetch(release + "/builddata/build.xml")
    base_url, base, conf_ref, conf_cl, token = buildinfo(meta, release)
    conf = pub.fetch(release + "/builddata/" + token)
    digest = sha(conf)
    # The observed publication uses a 64-hex filename token that is not the
    # body SHA-256. Treat it as a locator and validate known CLs independently.
    need(conf, "published build.conf is empty")
    if conf_cl in KNOWN:
        need(KNOWN[conf_cl] == digest, f"published build.conf differs from the known SHA for {conf_cl}: "
             f"expected={KNOWN[conf_cl]} actual={digest}")
    rel_xml = {arch: relative(cfg["manifest_rel_template"].format(release=release, arch=arch)) for arch in ARCHES}
    need(len(set(rel_xml.values())) == len(ARCHES), "architecture manifests must be distinct")
    raw_manifest = {arch: pub.fetch(release + "/" + rel_xml[arch]) for arch in ARCHES}
    today = {arch: projects(raw_manifest[arch]) for arch in ARCHES}
    baselines = directory(out / "baselines")
    shelves_dir = directory(out / "shelf-reports")
    before_paths, before = baseline_history(baselines, day)
    receipt = {"day": day, "first_observed_utc": now.isoformat(), "publication_clock": str(local.tzinfo),
               "publication_root": pub.root, "release": release, "candidates": candidates,
               "release_index_sha256": sha(index[1]), "build_xml_sha256": sha(meta),
               "manifests": {arch: {"relative_path": rel_xml[arch], "sha256": sha(raw_manifest[arch]),
                                    "project_count": len(today[arch])} for arch in ARCHES},
               "base": base, "base_url": base_url, "buildconf_ref": conf_ref,
               "buildconf_token": token, "buildconf_sha256": digest}
    changes_arch = {arch: difference(before_paths[arch], today[arch], before, receipt) for arch in ARCHES}
    changes = dict(changes_arch["armv7l"], x86_64=changes_arch["x86_64"])
    dest = baselines / day
    if dest.exists() or dest.is_symlink():
        need(dest.is_dir() and not dest.is_symlink(), "invalid output baseline")
        stored = json.loads(regular(dest / "receipt.json"))
        identity = ("day", "publication_root", "release", "manifests", "build_xml_sha256",
                    "base", "base_url", "buildconf_ref", "buildconf_sha256")
        need(all(stored[k] == receipt[k] for k in identity), "same-day baseline conflict; preserved existing snapshot")
        for arch in ARCHES:
            need(sha(regular(dest / MANIFEST_FILES[arch])) == receipt["manifests"][arch]["sha256"],
                 f"same-day manifest changed on disk: {arch}")
        need(sha(regular(dest / "published-build.conf")) == digest, "same-day build.conf changed on disk")
        changes = json.loads(regular(dest / "changes.json"))
    else:
        files = {"build.xml": meta, "published-build.conf": conf, "receipt.json": json_bytes(receipt),
                 index[0]: index[1], "release-list.json": json_bytes(names), "changes.json": json_bytes(changes)}
        for arch in ARCHES:
            files[MANIFEST_FILES[arch]] = raw_manifest[arch]
            files[PATH_TABLES[arch]] = tsv(("path", "cl", "project_name", "revision"),
                                           [(p, d["cl"], d["name"], d["revision"])
                                            for p, d in sorted(today[arch].items())])
            filename = "project-delta.tsv" if arch == "armv7l" else "project-delta.x86_64.tsv"
            files[filename] = delta_table(changes_arch[arch], before_paths[arch], today[arch])
        archive(baselines, day, files)
    print(f"BASELINE day={day} release={release} base={base} buildconf={conf_ref} sha256={digest}")
    for arch in ARCHES:
        print(f"MANIFEST arch={arch} projects={len(today[arch])} "
              f"sha256={receipt['manifests'][arch]['sha256']} snapshot={dest}/{MANIFEST_FILES[arch]}")
        delta = changes if arch == "armv7l" else changes["x86_64"]
        print(f"DELTA arch={arch} previous={delta['previous_day']} added={len(delta['projects_added'])} "
              f"removed={len(delta['projects_removed'])} cl_changed={len(delta['project_cls_changed'])}")
    print(f"BASE_DELTA base_changed={changes['base']['changed']} conf_bytes_changed="
          f"{changes['buildconf_sha256']['changed']} conf_ref_changed={changes['buildconf_ref']['changed']}")

    reports = {}
    shelf_file = out / "shelve-manifest.txt"
    ledger_file = out / "shelf-bases.tsv"
    records, issues = [], []
    shelf_count = None
    try:
        need(shelf_file.exists() or shelf_file.is_symlink(), f"missing Lite shelf manifest: {shelf_file}")
        raw = reports["shelve-manifest.txt"] = regular(shelf_file)
        ledger_raw = None
        if ledger_file.exists() or ledger_file.is_symlink():
            ledger_raw = reports["shelf-bases.tsv"] = regular(ledger_file)
        shelves, ledger = parse_shelves(raw, ledger_raw)
        shelf_count = len(shelves)
        records = reconcile(shelves, ledger, today)
    except (OSError, ValueError) as exc:
        issues.append(str(exc))
    actionable = [r for r in records if r["status"] != "unchanged"]
    needs_readaptation = sorted({(r["shelf_scope"], r["shelf_cl"]) for r in records
                               if r["status"] == "needs_readaptation"})
    report = {"baseline_day": day, "baseline_release": release,
              "baseline_manifest_sha256": {arch: receipt["manifests"][arch]["sha256"] for arch in ARCHES},
              "shelf_count": shelf_count, "issues": issues, "records": records,
              "needs_readaptation_shelves": [{"shelf_scope": scope, "shelf_cl": cl}
                                            for scope, cl in needs_readaptation],
              "inputs_sha256": {k: sha(v) for k, v in reports.items()}}
    reports["shelves.json"] = json_bytes(report)
    stamp = now.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    shelf_dest = archive(shelves_dir, stamp, reports)
    print(f"SHELVES count={shelf_count} needs_readaptation={len(needs_readaptation)} "
          f"removed_projects={sum(r['status'] == 'project_removed' for r in records)} "
          f"missing_provenance={sum(r['status'] == 'missing_provenance' for r in records)} snapshot={shelf_dest}")
    for issue in issues:
        print("D4_INCOMPLETE", repr(issue))
    packet = {"changes": changes, "shelf_actions": actionable, "shelf_issues": issues}
    if len(names) > RELEASE_PREVIEW:
        packet["published_releases"] = names
    emit_packet("daily-delta", json_bytes(packet))
    return 3 if issues or any(r["status"] == "missing_provenance" for r in records) else 0


def main():
    need(MANIFEST_PARENT.resolve(strict=True) == MANIFEST_PARENT and MANIFEST_PARENT.is_dir(),
         "unexpected Native manifest parent path")
    out = directory(MANIFEST_PARENT / "lite")
    need(out.resolve(strict=True) == out, "unexpected Native Lite manifest path")
    config = out / "source.json"
    cfg = json.loads(sys.argv[1]) if len(sys.argv) == 2 else None
    if config.exists() or config.is_symlink():
        disk = json.loads(regular(config))
        need(isinstance(disk, dict), "expected a JSON object in source.json")
        if cfg is not None:
            primary = ("precedence_root", "manifest_rel_template", "publication_timezone")
            need(all(k not in disk or disk[k] == cfg.get(k) for k in primary),
                 "source.json conflicts with the PM-pinned publication source")
            cfg.update({k: disk[k] for k in ("return_snapshot", "return_part") if k in disk})
        else:
            cfg = disk
    need(cfg is not None, f"missing {config}; need PM-confirmed Lite publication root and repo XML relative path")
    need(isinstance(cfg, dict), "expected a JSON object in source.json")
    lock = out / ".daily.lock"
    # O_NOFOLLOW prevents following a linked lock outside the Lite manifest directory.
    import os
    with os.fdopen(os.open(lock, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600), "r+") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return run(out, cfg, datetime.now(timezone.utc))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, ET.ParseError) as exc:
        print("LITE_DAILY_STOP", str(exc), file=sys.stderr)
        sys.exit(2)
