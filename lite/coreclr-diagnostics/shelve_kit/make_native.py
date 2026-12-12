"""Render the TEST-ONLY shelf command with the reviewed patch and description."""

import base64
from hashlib import sha256
from pathlib import Path
import sys
import zlib

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from latest_cl.make_command import render

DELIMITER = b"LITE_CORECLR_SHELF_VERIFIED_PYTHON"


def payload_bytes():
    assets = {
        "description": (HERE / "description.txt").read_bytes(),
        "patch": (HERE.parent / "fix-clang22-disasm-nontrivial-memcall.patch").read_bytes(),
    }
    lines = ["ASSETS = {"]
    for name, blob in assets.items():
        encoded = base64.b64encode(zlib.compress(blob, 9)).decode()
        lines.extend([f"    {name!r}: (", *(f"        {encoded[i:i+96]!r}" for i in range(0, len(encoded), 96)), "    ),"])
    lines.append("}")
    source = (HERE / "prepare_shelf.py").read_bytes()
    target = b"ASSETS = {}  # Replaced by the workstation renderer."
    if source.count(target) != 1:
        raise ValueError("missing unique asset anchor")
    return source.replace(target, "\n".join(lines).encode())


if __name__ == "__main__":
    payload = payload_bytes()
    command = render(payload, DELIMITER)
    (HERE / "native-coreclr-shelve-command.txt").write_bytes(command)
    print("whole command SHA-256", sha256(command).hexdigest())
    print("embedded Python SHA-256", sha256(payload).hexdigest())
