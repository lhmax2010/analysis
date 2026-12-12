"""Generate the single-entry LLVM Lite QB shelves manifest on the workstation."""

import argparse
import json
from pathlib import Path
import re
import sys

SCOPE = "//TIZEN/[MAIN]/[TIZENPROD_Prj]/[INT]/PLATFORM/COMMON/Profile/platform/core/dotnet/diagnostics"
PATCH_NAME = "fix-clang22-disasm-nontrivial-memcall.patch"
PATCH_SHA = "b313834a4e66d51f1605df19063c9af90853b3ace360e491d5f850da1cfa8f3c"
FILES = {f"{SCOPE}/packaging/coreclr-diagnostics.spec": "edit", f"{SCOPE}/packaging/{PATCH_NAME}": "add"}


def generate(receipt):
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
    return f"{SCOPE}/...@{change}\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shelf_receipt", type=Path, help="JSON emitted by the TEST-ONLY shelf kit")
    args = parser.parse_args()
    try:
        with args.shelf_receipt.open("rb") as stream:
            raw = stream.read((64 << 10) + 1)
        if len(raw) > 64 << 10:
            raise ValueError("oversized shelf receipt")
        print(generate(json.loads(raw)), end="")
    except (OSError, ValueError) as exc:
        print(f"LITE_SHELVE_MANIFEST_ERROR {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
