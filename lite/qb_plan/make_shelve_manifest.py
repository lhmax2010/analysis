"""Generate the single-entry LLVM Lite QB shelves manifest on the workstation."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

SCOPE = "//TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/COMMON/Profile/platform/core/dotnet/diagnostics"
PATCH_NAME = "fix-clang22-disasm-nontrivial-memcall.patch"
PATCH_SHA = "b313834a4e66d51f1605df19063c9af90853b3ace360e491d5f850da1cfa8f3c"
GLIBC_SHELF = "//TIZEN/[MAIN]/[BASE2026_Prj]/[INT]/VD_PKGS/glibc/...@14464283"
FILES = {f"{SCOPE}/packaging/coreclr-diagnostics.spec": "edit", f"{SCOPE}/packaging/{PATCH_NAME}": "add"}


def generate(receipt, gbs_sha=None):
    if not isinstance(receipt, dict):
        raise ValueError("expected one coreclr shelf receipt object")
    change = receipt.get("cl")
    if not isinstance(change, str) or not re.fullmatch(r"[1-9][0-9]*", change):
        raise ValueError("expected one numeric TEST-ONLY shelf CL")
    if receipt.get("files") != FILES or receipt.get("patch_sha256") != PATCH_SHA:
        raise ValueError("expected exactly the reviewed coreclr spec and SOS patch shelf")
    if not all(isinstance(receipt.get(key), str) and re.fullmatch(r"[a-f0-9]{64}", receipt[key])
               for key in ("gbs_receipt_sha256", "head_spec_sha256", "shelved_spec_sha256")):
        raise ValueError("shelf receipt lacks GBS and spec provenance")
    if gbs_sha is not None and receipt["gbs_receipt_sha256"] != gbs_sha:
        raise ValueError("shelf receipt refers to a different GBS result")
    return f"{SCOPE}/...@{change}\n"


def load_receipt(raw):
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        lines = raw.decode().splitlines()
        headers = [(i, m[1]) for i, line in enumerate(lines)
                   if (m := re.fullmatch(r"LITE_CORECLR_SHELVED sha256=([a-f0-9]{64}) path=\S+/shelf-receipt\.json", line))]
        if len(headers) != 1 or headers[0][0] + 1 >= len(lines):
            raise ValueError("expected one Native shelf receipt header followed by its JSON") from None
        index, expected = headers[0]
        receipt = json.loads(lines[index + 1])
        canonical = (json.dumps(receipt, indent=2, sort_keys=True) + "\n").encode()
        if sha256(canonical).hexdigest() != expected:
            raise ValueError("Native shelf receipt SHA-256 mismatch")
        return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shelf_receipt", type=Path, help="receipt JSON or transcript emitted by the TEST-ONLY shelf kit")
    parser.add_argument("--gbs-sha256", help="pin the approved GBS summary SHA-256")
    parser.add_argument("--qb-19641821", action="store_true", help="prepend the inherited glibc shelf")
    args = parser.parse_args()
    try:
        with args.shelf_receipt.open("rb") as stream:
            raw = stream.read((64 << 10) + 1)
        if len(raw) > 64 << 10:
            raise ValueError("oversized shelf receipt")
        coreclr = generate(load_receipt(raw), args.gbs_sha256)
        print((GLIBC_SHELF + "\n" if args.qb_19641821 else "") + coreclr, end="")
    except (OSError, ValueError) as exc:
        print(f"LITE_SHELVE_MANIFEST_ERROR {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
