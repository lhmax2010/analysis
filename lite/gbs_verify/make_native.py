"""Workstation renderer for the GBS command and its pinned byte inputs."""

import base64
import json
import sys
from pathlib import Path
from hashlib import sha256
import zlib


HERE = Path(__file__).resolve().parent
LITE = HERE.parent
DELIMITER = b"LITE_GBS_VERIFIED_PYTHON"
sys.path.insert(0, str(LITE))
from latest_cl.make_command import render
from gbs_verify.native_gbs import CASE_RECEIPT_SHA, CLANG_SHA


def encoded_lines(blob):
    text = base64.b64encode(zlib.compress(blob, 9)).decode()
    return "\n".join(f"        {text[i:i + 102]!r}" for i in range(0, len(text), 102))


def payload_bytes():
    clang = (LITE / "candidate/generated/TIZEN_KantSU2e_Lite_Clang_build.conf").read_bytes()
    if sha256(clang).hexdigest() != CLANG_SHA:
        raise ValueError("expected the original PM-pinned Lite candidate")
    patch = (LITE / "coreclr-diagnostics/fix-clang22-disasm-nontrivial-memcall.patch").read_bytes()
    prior = (LITE / "hq_submission/evidence/20261214c/summary.json").read_bytes()
    if sha256(prior).hexdigest() != CASE_RECEIPT_SHA:
        raise ValueError("unexpected prior GBS case receipt")
    selected = json.loads(prior)["inputs"]
    labels = ("product-lib", "org.tizen.tv-viewer", "coreclr-diagnostics", "x86_64-package")
    cases = json.dumps({label: selected[label]["scope"] for label in labels}).encode()
    parser = (LITE / "repo_audit/native_coverage.py").read_bytes().partition(b'\n\ndef collect():')[0]
    assets = ("ASSETS = {\n" + "".join(
        f"    {name!r}: (\n{encoded_lines(blob)}\n    ),\n"
        for name, blob in (("clang", clang), ("disasm_patch", patch), ("cases", cases), ("repodata", parser))
    ) + f'    "disasm_sha256": "{sha256(patch).hexdigest()}",\n' + "}")
    source = (HERE / "native_gbs.py").read_bytes()
    anchor = b"ASSETS = {}  # Replaced by the workstation renderer."
    if source.count(anchor) != 1:
        raise ValueError("missing embedded asset anchor")
    return source.replace(anchor, assets.encode())


def main():
    payload = payload_bytes()
    command = render(payload, DELIMITER)
    (HERE / "native-gbs-command.txt").write_bytes(command)
    print("whole command SHA-256", sha256(command).hexdigest())
    print("embedded Python SHA-256", sha256(payload).hexdigest())


if __name__ == "__main__":
    main()
