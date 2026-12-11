"""Workstation only. Render a standalone, self-verifying Native paste block."""

import argparse
import hashlib
import json
from pathlib import Path
import shlex


HERE = Path(__file__).resolve().parent


def render(raw, config=None):
    delimiter = "LITE_DAILY_VERIFIED_PYTHON"
    if not raw.endswith(b"\n") or delimiter.encode() in raw.splitlines():
        raise ValueError("exec payload must end with LF and must not contain the delimiter on a line")
    digest = hashlib.sha256(raw).hexdigest()
    bash = (
        'src=$(cat; printf .) || exit 2\n'
        'src=${src%.}\n'
        'actual=$(printf "%s" "$src" | sha256sum) || exit 2\n'
        f'[ "${{actual%% *}}" = "{digest}" ] || {{ printf "%s\\n" LITE_PAYLOAD_SHA256_MISMATCH >&2; exit 2; }}\n'
        'printf "%s" "$src" | /usr/bin/python3 -I -B -'
    )
    if config is not None:
        bash += " " + shlex.quote(json.dumps(config, separators=(",", ":"), sort_keys=True))
    return (("bash -o pipefail -c " + shlex.quote(bash) + " <<'" + delimiter + "'\n").encode() +
            raw + (delimiter + "\n").encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=HERE / "source.lite.json",
                        help="publication source to pin in the command")
    args = parser.parse_args()
    config = json.loads(args.config.read_bytes())
    raw = (HERE / "daily_update.py").read_bytes()
    command = render(raw, config)
    (HERE / "native-daily-command.txt").write_bytes(command)
    print("command sha256", hashlib.sha256(command).hexdigest())
    print("payload sha256", hashlib.sha256(raw).hexdigest())


if __name__ == "__main__":
    main()
