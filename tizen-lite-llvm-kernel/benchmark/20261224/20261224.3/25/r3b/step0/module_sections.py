"""Read-only check of on-image ELF files corresponding to loaded modules."""
import csv
import hashlib
from pathlib import Path
import re
import subprocess
import sys

board = sys.argv[1]
if board not in ("25", "26"):
    raise SystemExit("Expected board 25 or 26")
work = Path(".r3b/step0") / board
serial = f"192.168.108.{board}:26101"
sdb = ["sdb", "-s", serial]
identity = (work / "identity.txt").read_text()
before = identity.split("=== IDENTITY ===\n", 1)[1].splitlines()[0]
loaded = identity.split("=== LOADED MODULES ===\n", 1)[1].split("\n\n=== END BOOT ===", 1)[0]
modinfo = (work / "checks.txt").read_text().split("=== MODULE PATHS ===\n", 1)[1]
paths = {name: path for name, path in re.findall(r"(?m)^([\w-]+)\|(/lib/modules/\S+)$", modinfo)}
for filename in ("payloads.txt", "sim.txt"):
    for path, name in re.findall(r"(?m)^(/lib/modules/[^|\s]+)\|([\w-]+)$", (work / filename).read_text()):
        paths.setdefault(name, path)
work.joinpath("modules").mkdir(exist_ok=True)
log = work / "module-transfer.txt"

def run(args, timeout=30):
    proc = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
    with log.open("a") as output:
        import shlex
        output.write("$ " + shlex.join(args) + f"\nexit={proc.returncode}\n" + proc.stdout + proc.stderr)
    return proc

with (work / "module-sections.tsv").open("w", newline="") as ledger:
    writer = csv.writer(ledger, delimiter="\t", lineterminator="\n")
    writer.writerow(["loaded_name", "image_path", "sha256", "exidx_sections", "exidx_bytes", "status"])
    for line in loaded.splitlines():
        name = line.split()[0]
        path = paths.get(name)
        if not path or not path.endswith(".ko"):
            writer.writerow([name, path or "", "", "", "", "unresolved .ko path"])
            continue
        dst = work / "modules" / (name + ".ko")
        result = run(sdb + ["pull", path, str(dst)])
        if result.returncode or not dst.is_file():
            writer.writerow([name, path, "", "", "", "read failed"])
            continue
        data = subprocess.run(["readelf", "-SW", str(dst)], capture_output=True, text=True)
        digest = hashlib.sha256(dst.read_bytes()).hexdigest()
        if data.returncode or "section headers" not in data.stdout or data.stderr:
            writer.writerow([name, path, digest, "", "", "ELF section table unreadable"])
            continue
        records = re.findall(
            r"(?m)^\s*\[\s*\d+\]\s+(\.ARM\.exidx\S*)\s+\S+\s+[0-9a-f]+\s+[0-9a-f]+\s+([0-9a-f]+)\b",
            data.stdout,
        )
        writer.writerow([name, path, digest, len(records), sum(int(size, 16) for _, size in records), "read"])
        (work / "modules" / (name + ".sections.txt")).write_text(data.stdout)

final = run(sdb + ["shell", "cat /proc/sys/kernel/random/boot_id /proc/modules"]).stdout
(work / "module-end-boot.txt").write_text(final)
same_boot = final.splitlines()[0] == before
initial_names = {line.split()[0] for line in loaded.splitlines()}
final_names = {line.split()[0] for line in final.splitlines()[1:] if line.strip()}
with (work / "module-sections.tsv").open() as infile:
    rows = list(csv.DictReader(infile, delimiter="\t"))
known = [row for row in rows if row["status"] == "read"]
present = [row for row in known if int(row["exidx_sections"])]
print(f"boot_unchanged={same_boot}")
print("added_loaded_names=" + ",".join(sorted(final_names - initial_names)))
print("removed_loaded_names=" + ",".join(sorted(initial_names - final_names)))
print(f"payloads_read={len(known)}/{len(rows)}")
print("unresolved_names=" + ",".join(row["loaded_name"] for row in rows if row["status"] != "read"))
print(f"payloads_with_exidx={len(present)}")
print(f"exidx_bytes={sum(int(row['exidx_bytes']) for row in present)}")
