"""Workstation renderer for the GBS command and its pinned byte inputs."""

import base64
import sys
from pathlib import Path
from hashlib import sha256
import zlib


HERE = Path(__file__).resolve().parent
LITE = HERE.parent
DELIMITER = b"LITE_GBS_VERIFIED_PYTHON"
sys.path.insert(0, str(LITE))
from latest_cl.make_command import render


def encoded_lines(blob):
    text = base64.b64encode(zlib.compress(blob, 9)).decode()
    return "\n".join(f"        {text[i:i + 102]!r}" for i in range(0, len(text), 102))


def payload_bytes():
    clang = (LITE / "candidate/generated/TIZEN_KantSU2e_Lite_Clang_build.conf").read_bytes()
    need = "7513de109ccc82f96ccf984c09b0cecdbee192ae1610236a1950b6ae2d5cee65"
    if sha256(clang).hexdigest() != need:
        raise ValueError("expected the original PM-pinned Lite candidate")
    patch = (LITE / "coreclr-diagnostics/fix-clang22-disasm-nontrivial-memcall.patch").read_bytes()
    assets = ('ASSETS = {\n'
              '    "clang": (\n' + encoded_lines(clang) + '\n    ),\n'
              '    "disasm_patch": (\n' + encoded_lines(patch) + '\n    ),\n'
              f'    "disasm_sha256": "{sha256(patch).hexdigest()}",\n' + '}')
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
