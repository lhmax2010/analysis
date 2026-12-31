"""Bind board 13 to X24UL and add read-only receipts to kit v2.1.2-llvm."""
import gzip
import json
from pathlib import Path
import re
import sys

BASE = Path(__file__).resolve().parent
BENCH = BASE.parents[1]
KIT = BENCH / "kit_x24ul_llvm"
SERIAL = "192.168.108.13:26101"
sys.path[:0] = [str(KIT), str(KIT / "round"), str(BENCH / "youtube_tools"),
                str(BASE / "D/0021i/workstation-review"), str(BASE / "D/0021h/workstation-review")]

from board import Board, KNOWN_UNITS, USB, save_json
import collect_u11 as kit
from kernel_health import classify
from media_cpu import window
from v76_rules import audit_catalog, capture_media, read
from tv_state import PLAYER_LOG, SOURCE_READ

PROFILE = BASE / "MODS/step0"
CSSP = r"""
package=com.samsung.tv.CSSP
base=/opt/usr/apps/$package/
manifest=/opt/share/packages/$package.xml
printf 'BOOT|'; cat /proc/sys/kernel/random/boot_id
printf 'UPTIME|'; cat /proc/uptime
test -r "$manifest" || exit 1
entry=$(sed -n 's/.*appid="com.samsung.tv.CSSP"[^>]* exec="\([^"]*\)".*/\1/p' "$manifest" | head -1)
case "$entry" in "$base"*) ;; *) exit 1;; esac
printf 'ENTRY|%s\n' "$entry"
candidates=$({
    grep -alF "$package" /proc/[0-9]*/cmdline 2>/dev/null || true
    grep -lF " $entry" /proc/[0-9]*/maps 2>/dev/null || true
    ls -ld /proc/[0-9]*/exe 2>/dev/null | awk -v path="$base" 'index($NF,path)==1 {print $(NF-2)}'
} | cut -d/ -f3 | sort -nu)
for pid in $candidates; do
    proc=/proc/$pid
    exe=$(readlink "$proc/exe" 2>/dev/null) || continue
    argv=$(tr '\000' '\n' < "$proc/cmdline" 2>/dev/null | head -1)
    case "$exe|$argv" in
        "$base"*|*"|$base"*|*"|team:$package"|*"|$package") ;;
        *) grep -qF " $entry" "$proc/maps" 2>/dev/null || continue ;;
    esac
    printf 'PROC|%s|%s|%s\n' "$pid" "$exe" "$argv"
done
echo DONE
"""


def main():
    args = kit.parse_args()
    if args.serial != SERIAL:
        raise SystemExit("This wrapper is limited to board 13.")
    expected_usb = (PROFILE / "usb.txt").read_text().splitlines()
    board = Board(SERIAL)
    kit.u7.FixedStateRun.validate_board = validate_profile
    old_line, old_b, old_p2, old_g = kit.c1.memory_line, kit.c1.b_sample, kit.p2, kit.g
    old_review = kit.u7.review_only

    def kernel(run, label):
        raw = re.sub(r"\x1b\[[0-9;]*m", "", board.shell("dmesg", 22))
        data = classify(raw)
        save_json(run.out / f"{label}-kernel-health.json", data)
        (run.out / f"{label}-dmesg.txt.gz").write_bytes(gzip.compress(raw.encode(), mtime=0))
        if data["first_s"] is None or any(data["other"].values()):
            raise RuntimeError(f"STOP: {label} unexpected kernel diagnostic or unavailable dmesg")

    def usb(run, label):
        current = board.shell(USB)
        run.save(f"{label}-usb-sysfs", current)
        if sorted(current.splitlines()) != sorted(expected_usb):
            raise RuntimeError(f"STOP: {label} USB inventory changed")

    def memory_line(run):
        old_line(run)
        check_identity(board, run)
        usb(run, "A")
        kernel(run, "A")

    def snapshot(run, label):
        old_b(run, label)
        receipt = board.shell(CSSP, 24)
        run.save(f"{label}-cssp-executables", receipt)
        if f"BOOT|{run.boot}" not in receipt.splitlines() or not receipt.rstrip().endswith("DONE"):
            raise RuntimeError("CSSP executable scan incomplete")
        kernel(run, label)

    def p2(run, label, *args, **kwargs):
        result = old_p2(run, label, *args, **kwargs)
        first, last = (read(run.out / f"{label}-P2-{suffix}.txt") for suffix in ("t0", "t1"))
        try:
            data = window(first, last)
            if data["boot_id"] != run.boot:
                raise ValueError("P2 boot changed")
        except (KeyError, ValueError) as exc:
            data = {"unverified": str(exc)}
        save_json(run.out / f"{label}-media-cpu.json", data)
        if data.get("confirmed_above_10"):
            capture_media(run, board.shell, SOURCE_READ, PLAYER_LOG)
            raise RuntimeError(f"STOP: {label} media-server P2 exceeded 10% of one core")
        if data.get("one_core_pct") is None:
            run.issue(f"{label} media-server P2 unverified")
        return result

    def finish(run):
        old_g(run)
        check_identity(board, run)
        usb(run, "G")
        kernel(run, "G")
        audit_catalog(run, board.shell)
        system = board.shell("cat /proc/asound/cards; ps -ww -eo pid,etimes,comm | grep '[n]ative-home'")
        run.save("G-platform-health", system)
        failed_units = re.sub(r"\x1b\[[0-9;]*m", "", read(run.out / "G-failed.txt"))
        failed = set(re.findall(r"(?m)^\s*(?:●\s+)?(\S+?)\.service\s+loaded\s+failed", failed_units))
        if (not re.search(r"(?m)^utpa2k\s", read(run.out / "G-modules.txt")) or
                not re.search(r"(?m)^\s*\d+\s+\[", system) or "native-home" not in system or
                failed - KNOWN_UNITS or "PipelineTV/TVS gate failed G" in run.issues):
            raise RuntimeError("STOP: G platform health changed")

    def review(run, issue):
        return issue in getattr(run, "v76_allowed_issues", ()) or old_review(run, issue)

    kit.c1.memory_line = memory_line
    kit.c1.b_sample = snapshot
    kit.p2 = p2
    kit.g = finish
    kit.u7.review_only = review
    kit.main()


def validate_profile(run, detail):
    run.kantsu2e = False
    if run.args.serial != SERIAL or "kantsu2e" in detail.lower():
        raise RuntimeError("Expected the board 13 X24UL profile")
    if not re.search(r"MemTotal:\s+[1-9]\d* kB", detail):
        raise RuntimeError("X24UL MemTotal unavailable")


def check_identity(board, run):
    state = board.check_boot(run.boot)
    previous = json.loads((PROFILE / "identity.json").read_text())
    if any(state[key] != previous[key] for key in ("build_id", "version")):
        raise RuntimeError("STOP: MODS BUILD_ID or kernel banner changed")


if __name__ == "__main__":
    main()
