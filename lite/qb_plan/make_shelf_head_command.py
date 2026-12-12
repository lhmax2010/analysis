"""Generate the single Native paste block and hash its embedded Python."""

import base64
from hashlib import sha256
import json
from pathlib import Path
import sys
from textwrap import wrap
import zlib


HERE = Path(__file__).resolve().parent
LITE = HERE.parent
sys.path.insert(0, str(LITE))
from latest_cl.make_command import render
from shelf_prediction import REGULAR_SHA, regular_bytes, require

DELIMITER = b"LITE_S18_VERIFIED_PYTHON"
ANCHOR = 'S18 = ""  # Generated input anchor.'


def make_payload():
    entries = json.loads((HERE / "regular-shelf-catalog.json").read_text())["entries"]
    require(sha256(regular_bytes(entries)).hexdigest() == REGULAR_SHA, "unexpected S18 catalog")
    compact = [[row[key] for key in ("scope", "cl", "package")] for row in entries]
    data = json.dumps(compact, separators=(",", ":")).encode()
    packed = base64.b64encode(zlib.compress(data, 9)).decode()
    source = (HERE / "native_shelf_head.py").read_text()
    require(source.count(ANCHOR) == 1, "missing S18 anchor")
    body = "S18 = (\n" + "".join(f'    "{chunk}"\n' for chunk in wrap(packed, 96)) + ")"
    shared = (LITE / "shelf_prediction.py").read_bytes()
    payload = shared + b"\n\n" + source.replace(ANCHOR, body).encode()
    require(len(payload) < 120000, "payload is too large for the shell argument")
    return payload


def main():
    payload = make_payload()
    command = render(payload, DELIMITER)
    (HERE / "native-shelf-head-command.txt").write_bytes(command)
    (HERE / "native-shelf-head-payload.sha256").write_text(
        f"{sha256(payload).hexdigest()}  embedded Python payload\n")
    print("whole command SHA-256", sha256(command).hexdigest())
    print("embedded Python SHA-256", sha256(payload).hexdigest())


if __name__ == "__main__":
    main()
