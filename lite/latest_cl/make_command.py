"""Workstation only. Render the immutable Native paste block."""

from hashlib import sha256
from pathlib import Path
import shlex


HERE = Path(__file__).resolve().parent
DELIMITER = b"LITE_LATEST_CL_VERIFIED_PYTHON"


def render(payload, delimiter=DELIMITER):
    if not payload.endswith(b"\n") or delimiter in payload.splitlines() or b"\0" in payload:
        raise ValueError("payload must end in LF and not contain the heredoc delimiter or NUL")
    digest = sha256(payload).hexdigest()
    body = (
        'src=$(cat && printf .) || exit 2\n'
        'src=${src%.}\n'
        'digest=$(printf "%s" "$src" | sha256sum) || exit 2\n'
        f'[ "${{digest%% *}}" = "{digest}" ] || {{ printf "%s\\n" LITE_PAYLOAD_SHA256_MISMATCH >&2; exit 2; }}\n'
        'exec /usr/bin/python3 -I -B -c "$src" </dev/tty'
    )
    return ("bash -o pipefail -c " + shlex.quote(body)).encode() + b" <<'" + delimiter + b"'\n" + payload + delimiter + b"\n"


def main():
    payload = (HERE / "daily_qb.py").read_bytes()
    command = render(payload)
    (HERE / "native-latest-cl-dualarch-command.txt").write_bytes(command)
    print("whole command SHA-256", sha256(command).hexdigest())
    print("embedded Python SHA-256", sha256(payload).hexdigest())


if __name__ == "__main__":
    main()
