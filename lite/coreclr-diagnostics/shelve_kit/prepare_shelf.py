"""Verify the GBS gate and shelve two files in the dedicated Lite P4 client."""

import base64
from datetime import date, datetime, timezone
from hashlib import sha256
import io
import json
import marshal
from pathlib import Path
import re
import shlex
import subprocess
import tempfile
from zoneinfo import ZoneInfo
import zlib

WORKSPACE = Path("/home1/chengkai/vd-tree/workspace/temp")
CLIENT = "DEV-Toolchain-Tizen_Lite"
SCOPE = "//TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/COMMON/Profile/platform/core/dotnet/diagnostics"
CLIENT_SOURCE = Path("src", *(part.strip("[]") for part in SCOPE[2:].split("/")))
SPEC_REL = "packaging/coreclr-diagnostics.spec"
PATCH_REL = "packaging/fix-clang22-disasm-nontrivial-memcall.patch"
SPEC = f"{SCOPE}/{SPEC_REL}"
PATCH = f"{SCOPE}/{PATCH_REL}"
PATCH_SHA = "b313834a4e66d51f1605df19063c9af90853b3ace360e491d5f850da1cfa8f3c"
CONFS = {"GCC": "878e6918fe497e0575479ebca509fad16b5a7949fd45d51f97dc7657dcbe458b",
         "Clang": "7513de109ccc82f96ccf984c09b0cecdbee192ae1610236a1950b6ae2d5cee65"}
ASSETS = {}  # Replaced by the workstation renderer.


def need(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def asset(name):
    return zlib.decompress(base64.b64decode(ASSETS[name], validate=True))


def edit_spec(original):
    need(b"\r" not in original, "expected the tested LF spec preimage")
    text = original.decode("utf-8")
    need(re.search(r"(?mi)^Name:[ \t]*coreclr-diagnostics[ \t]*$", text), "unexpected spec name")
    need(re.search(r"(?mi)^Version:[ \t]*8\.0\.547301[ \t]*$", text), "expected coreclr spec 8.0.547301")
    need(not re.search(r"(?mi)^\s*Patch1001\s*:", text) and Path(PATCH_REL).name not in text
         and not re.search(r"(?mi)^\s*%patch(?:\s+-P\s+|\s+)1001\b", text), "patch 1001 is already used")
    preps = list(re.finditer(r"(?m)^%prep[ \t]*\n", text))
    need(len(preps) == 1, "expected exactly one %prep section")
    prep = preps[0].start()
    end = re.search(r"(?m)^%(?:build|install|check|files|changelog)\b", text[preps[0].end():])
    tail = preps[0].end() + end.start() if end else len(text)
    header, body, rest = text[:prep], text[prep:tail], text[tail:]
    header, anchors = re.subn(r"(?m)^(Source0:[ \t]*%\{name\}-%\{version\}\.tar\.gz[ \t]*\n)",
                              r"\1Patch1001: " + Path(PATCH_REL).name + "\n", header)
    body, setups = re.subn(r"(?m)^(%setup[ \t]+-q[ \t]+-n[ \t]+%\{name\}-%\{version\}[ \t]*\n)",
                           r"\1%patch -P 1001 -p1\n", body)
    need(anchors == 1 and setups == 1, "tested Source0 or %setup anchor differs")
    return (header + body + rest).encode()


def verified_heads(report, ledger):
    need(isinstance(report, dict) and report.get("buildconf_sha256") == CONFS
         and report.get("patch_sha256") == PATCH_SHA, "GBS config or SOS patch identity differs")
    need(not report.get("audit_error") and report.get("repository_metadata_unchanged") is True,
         "GBS receipt has an audit error or unstable repositories")
    rows = [row for row in report.get("lanes", []) if row.get("package") == "coreclr-patched"]
    need(len(rows) == 2 and {row.get("lane") for row in rows} == {"GCC", "Clang"}, "expected both patched lanes")
    for row in rows:
        rpms = row.get("rpms", [])
        need(row.get("scope") == SCOPE and row.get("arch") == "armv7l" and row.get("status") == "pass"
             and row.get("exit_code") == 0 and row.get("sos_memcall_diagnostic") is False
             and any(item.get("file", "").endswith(".rpm")
                     and not item["file"].endswith((".src.rpm", ".nosrc.rpm"))
                     and type(item.get("bytes")) is int and item["bytes"] > 0 for item in rpms),
             f"patched {row.get('lane')} did not pass with a binary RPM")
    tested = report["inputs"]["coreclr-diagnostics"]
    need(tested.get("scope") == SCOPE and tested.get("spec") == SPEC_REL, "tested spec or project differs")
    need(digest(ledger) == tested["p4_head_receipt_sha256"], "tested P4 head ledger hash mismatch")
    items = json.loads(ledger)
    index = {}
    for item in items:
        path, rev, checksum = item["depotFile"], item["rev"], item["sha256"]
        need(isinstance(path, str) and path.startswith(SCOPE + "/") and path not in index
             and re.fullmatch(r"[1-9][0-9]*", rev) and re.fullmatch(r"[a-f0-9]{64}", checksum), "bad P4 head ledger")
        index[path] = (rev, checksum)
    need(SPEC in index and PATCH not in index, "expected one tested spec and an unused patch path")
    return index


def p4(args, client=None, data=None, tagged=False, show=True, cwd=None):
    command = ["p4"]
    if client is not None:
        command += ["-c", client]
    if tagged:
        command.append("-G")
    command += args
    if show:
        print(shlex.join(command), flush=True)
    result = subprocess.run(command, cwd=cwd if cwd is not None else WORKSPACE,
                            input=data, capture_output=True, timeout=360)
    if not tagged:
        need(result.returncode == 0 and not result.stderr.strip(), result.stderr.decode(errors="replace").strip()
             or result.stdout.decode(errors="replace").strip() or f"p4 {args[0]} failed")
        return result.stdout
    stream = io.BytesIO(result.stdout)
    rows = []
    while stream.tell() < len(result.stdout):
        rows.append(marshal.load(stream))
    if (args == ["opened"] and len(rows) == 1 and not result.stderr.strip()
            and rows[0].get(b"code") == b"error" and rows[0].get(b"generic") == 17
            and rows[0].get(b"data", b"").strip() == b"File(s) not opened on this client."):
        return []
    errors = [row.get(b"data", b"").decode(errors="replace") for row in rows if row.get(b"code") == b"error"]
    need(result.returncode == 0 and not errors and not result.stderr.strip(),
         "P4 tagged command failed: " + " ".join(errors + [result.stderr.decode(errors="replace")]))
    return [row for row in rows if row.get(b"code") == b"stat"]


def client_view():
    return ("View:\n" + "".join(
        f"\t{SCOPE}/{folder}/... //{CLIENT}/{CLIENT_SOURCE}/{folder}/...\n"
        for folder in ("packaging", "src")
    )).encode()


def make_client_form(owner, root):
    return (f"Client: {CLIENT}\nOwner: {owner}\nRoot: {root}\n"
            "Description:\n\tIsolated Tizen Lite coreclr TEST-ONLY shelf.\n"
            "LineEnd: unix\n").encode() + client_view()


def update_client_form(previous, owner, root):
    for label, expected in ((b"Client", CLIENT.encode()), (b"Owner", owner.encode())):
        values = re.findall(rb"(?m)^" + label + rb":[ \t]*([^\r\n]*)", previous)
        need(values == [expected], f"existing client {label.decode()} does not match {expected.decode()}")
    need(not re.search(rb"(?m)^Stream:[ \t]*\S", previous), "existing client view is managed by a stream")
    updated, roots = re.subn(rb"(?m)^Root:[^\r\n]*$", lambda _: f"Root:\t{root}".encode(), previous)
    updated, views = re.subn(rb"(?m)^View:[ \t]*\n(?:[ \t]+[^\r\n]+\n)*", lambda _: client_view(), updated)
    need(roots == views == 1, "expected one Root and one View in the existing client form")
    return updated


def prepare_client(owner, root):
    rows = p4(["clients", "-e", CLIENT], tagged=True)
    if not rows:
        return make_client_form(owner, root), None
    need(len(rows) == 1 and rows[0].get(b"client") == CLIENT.encode(), "unexpected client listing")
    previous = p4(["client", "-o", CLIENT])
    client_form = update_client_form(previous, owner, root)
    need(not p4(["opened"], CLIENT, tagged=True), f"{CLIENT} has opened files")
    return client_form, previous


def make_change_form(client, owner, description):
    need(description.startswith("TEST-ONLY – DO NOT SUBMIT\n"), "invalid TEST-ONLY description")
    indented = "\n".join("\t" + line for line in description.rstrip().splitlines())
    return f"Change: new\nClient: {client}\nUser: {owner}\nStatus: new\nDescription:\n{indented}\n".encode()


def shelf(index, patch_bytes, description, work):
    current = p4(["files", "-e", SCOPE + "/..."], tagged=True)
    heads = {row[b"depotFile"].decode(): row[b"rev"].decode() for row in current}
    need(len(heads) == len(current) and heads == {path: value[0] for path, value in index.items()},
         "P4 head changed since the patched GBS runs")
    version, checksum = index[SPEC]
    original = p4(["print", "-q", f"{SPEC}#{version}"])
    need(digest(original) == checksum, "current spec bytes differ from the tested P4 preimage")
    updated = edit_spec(original)
    owner_rows = p4(["info"], tagged=True)
    need(len(owner_rows) == 1, "could not identify the P4 operator")
    owner = owner_rows[0][b"userName"].decode()
    need(re.fullmatch(r"[A-Za-z0-9_.@-]+", owner), "invalid P4 user name")
    root = work / "client"
    client_form, previous = prepare_client(owner, root)
    previous_spec = previous.decode() if previous is not None else None
    root.mkdir()
    change_form = make_change_form(CLIENT, owner, description)
    if previous is not None:
        (work / "previous-client.form").write_bytes(previous)
    (work / "client.form").write_bytes(client_form)
    (work / "change.form").write_bytes(change_form)
    print(f"LITE_CORECLR_WORKDIR {work} CLIENT {CLIENT}", flush=True)
    p4(["client", "-i"], CLIENT, client_form)
    local_spec, local_patch = root / CLIENT_SOURCE / SPEC_REL, root / CLIENT_SOURCE / PATCH_REL
    mappings = p4(["where", SPEC, PATCH], CLIENT, tagged=True, cwd=root)
    expected_paths = {SPEC.encode(): bytes(local_spec), PATCH.encode(): bytes(local_patch)}
    need(len(mappings) == 2 and {r.get(b"depotFile"): r.get(b"path") for r in mappings} == expected_paths,
         "client View does not map both packaging files into the fresh Root")
    p4(["sync", "-q", "-f", f"{SPEC}#{version}"], CLIENT, cwd=root)
    need(local_spec.is_file() and not local_spec.is_symlink() and digest(local_spec.read_bytes()) == checksum,
         "isolated client spec differs from the printed preimage")
    change = p4(["change", "-i"], CLIENT, change_form, cwd=root)
    number = re.fullmatch(rb"Change ([1-9][0-9]*) created\.\s*", change)
    need(number, f"could not read the pending CL number: {change!r}")
    cl = number[1].decode()
    print(f"LITE_CORECLR_PENDING_CL {cl}", flush=True)
    p4(["edit", "-c", cl, SPEC], CLIENT, cwd=root)
    local_spec.write_bytes(updated)
    with local_patch.open("xb") as stream:
        stream.write(patch_bytes)
    p4(["add", "-c", cl, str(local_patch)], CLIENT, cwd=root)
    expected = {SPEC: "edit", PATCH: "add"}
    opened = p4(["opened", "-c", cl], CLIENT, tagged=True, cwd=root)
    need(len(opened) == 2 and {r[b"depotFile"].decode(): r[b"action"].decode() for r in opened} == expected,
         "opened set differs from the two planned packaging files")
    p4(["shelve", "-c", cl, SPEC, PATCH], CLIENT, cwd=root)
    rows = p4(["describe", "-S", "-s", cl], CLIENT, tagged=True, cwd=root)
    need(len(rows) == 1 and rows[0].get(b"change") == cl.encode()
         and rows[0].get(b"desc", b"").decode().startswith("TEST-ONLY – DO NOT SUBMIT"), "shelf identity differs")
    record = rows[0]
    shelved = {record[key].decode(): record[b"action" + key[9:]].decode() for key in record
               if re.fullmatch(rb"depotFile[0-9]+", key)}
    need(shelved == expected, "shelved files differ from the opened set")
    return {"cl": cl, "client": CLIENT, "previous_client_spec": previous_spec, "files": expected,
            "head_spec_rev": version, "head_spec_sha256": checksum,
            "shelved_spec_sha256": digest(updated), "patch_sha256": digest(patch_bytes)}


def main():
    now = datetime.now(timezone.utc)
    need(now.astimezone(ZoneInfo("America/Los_Angeles")).date() >= date(2026, 12, 14),
         "hold until Monday 14 December (America/Los_Angeles)")
    need(WORKSPACE.resolve(strict=True) == WORKSPACE, "invalid Native workspace")
    summary = Path(input("Absolute Native GBS summary.json path: ").strip())
    need(summary.parent.parent == WORKSPACE and re.fullmatch(r"lite-gbs-verify-[A-Za-z0-9._-]+", summary.parent.name)
         and summary.name == "summary.json" and summary.resolve(strict=True) == summary, "invalid Native audit path")
    expected = input("PM-verified GBS receipt SHA-256: ").strip()
    raw = summary.read_bytes()
    need(re.fullmatch(r"[a-f0-9]{64}", expected) and digest(raw) == expected, "GBS receipt SHA-256 mismatch")
    report = json.loads(raw)
    ledger_sha = report["inputs"]["coreclr-diagnostics"]["p4_head_receipt_sha256"]
    parents = summary.parent / "p4/coreclr-diagnostics"
    paths = [path for path in parents.glob("*-head.json") if path.resolve(strict=True) == path and path.is_file()]
    ledgers = [path.read_bytes() for path in paths]
    matches = [value for value in ledgers if digest(value) == ledger_sha]
    need(len(matches) == 1, "expected one hash-matched coreclr head ledger")
    index = verified_heads(report, matches[0])
    patch_bytes, description = asset("patch"), asset("description").decode()
    need(digest(patch_bytes) == PATCH_SHA, "embedded patch SHA-256 mismatch")
    need(input("Confirm PM approval and an active P4 login [yes]: ").strip() == "yes", "PM approval and P4 login required")
    p4(["login", "-s"])
    work = Path(tempfile.mkdtemp(prefix=f"lite-coreclr-shelf-{now:%Y%m%dT%H%M%SZ}-", dir=WORKSPACE))
    receipt = shelf(index, patch_bytes, description, work)
    receipt["gbs_receipt_sha256"] = expected
    path = work / "shelf-receipt.json"
    payload = (json.dumps(receipt, indent=2, sort_keys=True) + "\n").encode()
    path.write_bytes(payload)
    print(f"LITE_CORECLR_SHELVED sha256={digest(payload)} path={path}")
    print(json.dumps(receipt, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (EOFError, OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        print(f"LITE_CORECLR_STOP {exc}", flush=True)
        raise SystemExit(2)
