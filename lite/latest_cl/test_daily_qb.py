from contextlib import redirect_stdout
from datetime import date, datetime, timezone
import base64
import errno
import hashlib
import io
import os
from pathlib import Path
import pty
import select
import signal
import subprocess
import tempfile
from time import monotonic
import unittest
import zlib

from lite.latest_cl import daily_qb as qb
from lite.latest_cl.make_command import DELIMITER, render


HERE = Path(__file__).resolve().parent


def xml(*pairs, wrapper=False):
    rows = [f'<package revision="//TIZEN/[MAIN]/{path}/...@{cl}"/>' for path, cl in pairs]
    if wrapper:
        rows = ['<?xml version="1.0" encoding="UTF-8"?>', "<packages>", *rows, "</packages>"]
    return ("\r\n".join(rows) + "\r\n").encode()


def time(day, hour=1):
    return datetime(2026, 12, day, hour, 2, 3, 456789, tzinfo=timezone.utc)


class DailyQBTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(dir=HERE)
        self.addCleanup(scratch.cleanup)
        self.work = Path(scratch.name)
        self.parent = self.work / "manifest"
        self.parent.mkdir()
        self.root = self.parent / "lite"
        self.gcc = self.work / "gcc-list.xml"
        self.llvm = self.work / "llvm-list.xml"

    def set_gcc(self, *rows, wrapper=False):
        blob = xml(*rows, wrapper=wrapper)
        self.gcc.write_bytes(blob)
        return blob

    def add_baseline(self, day, *rows, hour=1):
        self.set_gcc(*rows)
        return qb.run(self.root, time(day, hour), self.gcc)[0]

    def test_fragments_to_sorted_unpinned_base_and_sha_counts(self):
        raw = self.set_gcc(("zeta", 81), ("alpha", 9), ("zeta", 81), ("alpha", 10))
        sibling = self.parent / "regular.txt"
        sibling.write_bytes(b"unchanged\n")
        self.root.mkdir()
        shelves = self.root / "shelve-manifest.txt"
        shelves.write_bytes(b"//TIZEN/[MAIN]/existing-shelf/...@42\n")
        name, files, receipt = qb.run(self.root, time(11), self.gcc)
        self.assertEqual(name, "20261211T010203.456789Z")
        self.assertEqual(files[qb.BASE_NAME], b"//TIZEN/[MAIN]/alpha/...\n//TIZEN/[MAIN]/zeta/...\n")
        self.assertEqual((self.root / name / qb.BASE_NAME).read_bytes(), files[qb.BASE_NAME])
        self.assertEqual(receipt["inputs"]["gcc"]["sha256"], hashlib.sha256(raw).hexdigest())
        self.assertEqual([receipt["inputs"]["gcc"][k] for k in ("input_lines", "package_elements", "unique_paths",
                                                               "deduplicated_package_rows", "paths_with_conflicting_cls")],
                         [4, 4, 2, 2, 1])
        self.assertEqual(receipt["base"]["lines"], 2)
        self.assertEqual(receipt["base_diff"]["status"], "no_previous_day_baseline")
        self.assertIsNone(receipt["base_diff"]["added"])
        self.assertEqual([sibling.read_bytes(), shelves.read_bytes()],
                         [b"unchanged\n", b"//TIZEN/[MAIN]/existing-shelf/...@42\n"])

    def test_qb_wrap_and_later_previous_utc_baseline(self):
        self.add_baseline(9, ("not_yesterday", 1))
        self.add_baseline(10, ("earlier", 1), hour=1)
        expected = self.add_baseline(10, ("removed", 1), ("unchanged", 11), hour=2)
        self.llvm.write_bytes(xml(("removed", 1), ("unchanged", 11)))
        qb.run(self.root, time(10, 3), self.gcc, self.llvm, make_base=False)
        (self.root / qb.stamp(time(10, 4))).mkdir()  # no completion receipt
        self.add_baseline(11, ("same_day", 1))
        self.set_gcc(("added", 8), ("unchanged", 124), wrapper=True)
        _, files, receipt = qb.run(self.root, time(11, 5), self.gcc)
        self.assertEqual(receipt["base_diff"]["previous_snapshot_utc"], expected)
        self.assertEqual(receipt["base_diff"]["previous_utc_day"], "2026-12-10")
        self.assertEqual(receipt["inputs"]["gcc"]["input_lines"], 5)
        self.assertEqual(files[qb.DIFF_NAME].decode().splitlines(),
                         ["change\tpath", "added\t//TIZEN/[MAIN]/added/...", "removed\t//TIZEN/[MAIN]/removed/..."])

    def test_no_earlier_day_excludes_same_day(self):
        self.add_baseline(12, ("arm-only", 1), hour=10)
        self.set_gcc(("arm-only", 2))
        x86 = self.work / "gcc-x86_64.xml"
        x86.write_bytes(xml(("x86-only", 1)))
        _, files, receipt = qb.run(self.root, time(12, 15), self.gcc, gcc_x86_path=x86)
        self.assertEqual(files[qb.DIFF_NAME], b"change\tpath\n")
        self.assertEqual(receipt["base_diff"]["status"], "no_previous_day_baseline")

    def test_next_daily_run_compares_with_latest_completed_snapshot_across_gap(self):
        self.add_baseline(12, ("arm-only", 1), hour=10)
        x86 = self.work / "gcc-x86_64.xml"
        x86.write_bytes(xml(("x86-only", 1)))
        self.set_gcc(("arm-only", 2))
        wanted = qb.run(self.root, time(12, 15), self.gcc, gcc_x86_path=x86)[0]
        self.llvm.write_bytes(self.gcc.read_bytes())
        qb.run(self.root, time(13), self.gcc, self.llvm, make_base=False)
        (self.root / qb.stamp(time(13, 2))).mkdir()
        self.set_gcc(("arm-only", 3), ("fresh", 1))
        _, files, receipt = qb.run(self.root, time(14), self.gcc, gcc_x86_path=x86)
        self.assertEqual(receipt["base_diff"], {
            "previous_snapshot_utc": wanted, "previous_utc_day": "2026-12-12",
            "status": "compared", "added": 1, "removed": 0,
        })
        self.assertEqual(files[qb.DIFF_NAME], b"change\tpath\nadded\t//TIZEN/[MAIN]/fresh/...\n")

    def test_pair_reports_every_mismatch_with_both_cl_values(self):
        self.set_gcc(("equal", 4), ("change", 100), ("gcc_only", 1), ("conflict_same", 9), ("conflict_same", 10))
        self.llvm.write_bytes(xml(("equal", 4), ("change", 101), ("llvm_only", 2),
                                  ("conflict_same", 10), ("conflict_same", 9), wrapper=True))
        result = qb.run(self.root, time(11), self.gcc, self.llvm, make_base=False, pair_day=date(2026, 12, 11))
        name, files, receipt = result
        self.assertNotIn(qb.BASE_NAME, files)
        self.assertIn(qb.PAIR_NAME, files)
        self.assertEqual(files[qb.PAIR_NAME].decode().splitlines()[1:], [
            "//TIZEN/[MAIN]/change/...\tdifferent_cl\t100\t101\t0",
            "//TIZEN/[MAIN]/conflict_same/...\tconflicting_cl\t9,10\t9,10\t1",
            "//TIZEN/[MAIN]/gcc_only/...\tgcc_only\t1\t\t0",
            "//TIZEN/[MAIN]/llvm_only/...\tllvm_only\t\t2\t0",
        ])
        self.assertFalse(receipt["pair"]["sources_match"])
        self.assertFalse(receipt["pair"]["qb_day_verified_from_file"])
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(qb.announce(self.root, *result), 3)
        self.assertIn("QB_PAIR ", out.getvalue())
        with redirect_stdout(io.StringIO()) as out:
            qb.export(self.root, name, qb.PAIR_NAME)
        packet = "".join(line.rsplit(" ", 1)[-1] for line in out.getvalue().splitlines() if line.startswith("PART "))
        self.assertEqual(zlib.decompress(base64.b64decode(packet)), files[qb.PAIR_NAME])

    def test_matching_pair_and_combined_mode(self):
        raw = self.set_gcc(("z", 1), ("y", 2), ("y", 2))
        self.llvm.write_bytes(xml(("y", 2), ("z", 1), wrapper=True))
        name, _, receipt = qb.run(self.root, time(11), self.gcc, self.llvm)
        self.assertTrue(receipt["pair"]["sources_match"])
        self.assertEqual(receipt["inputs"]["gcc"]["sha256"], hashlib.sha256(raw).hexdigest())
        self.assertTrue((self.root / name / qb.BASE_NAME).is_file())
        self.assertTrue((self.root / name / qb.PAIR_NAME).is_file())

    def test_base_union_keeps_pair_on_arm_and_records_arch_counts(self):
        self.set_gcc(("arm-only", 1), ("shared", 2))
        self.llvm.write_bytes(xml(("arm-only", 1), ("shared", 2)))
        x86 = self.work / "gcc-x86_64.xml"
        x86.write_bytes(xml(("shared", 99), ("x86-only", 4), ("x86-only", 4)))
        _, files, receipt = qb.run(self.root, time(11), self.gcc, self.llvm, gcc_x86_path=x86)
        self.assertEqual(files[qb.BASE_NAME].splitlines(), [
            b"//TIZEN/[MAIN]/arm-only/...", b"//TIZEN/[MAIN]/shared/...", b"//TIZEN/[MAIN]/x86-only/..."])
        self.assertEqual(receipt["base"]["per_arch_unique_paths"], {"armv7l": 2, "x86_64": 2})
        self.assertEqual(receipt["base"]["paths_shared_by_both_arches"], 1)
        self.assertEqual(receipt["inputs"]["gcc_x86_64"]["deduplicated_package_rows"], 1)
        self.assertEqual(receipt["inputs"]["gcc_x86_64"]["sha256"], hashlib.sha256(x86.read_bytes()).hexdigest())
        self.assertTrue(receipt["pair"]["sources_match"])
        _, _, legacy = qb.run(self.root, time(11, 2), self.gcc)
        self.assertEqual(set(legacy["inputs"]), {"gcc"})
        self.assertNotIn("per_arch_unique_paths", legacy["base"])

    def test_arm_only_snapshot_is_byte_identical_to_534f08d(self):
        self.set_gcc(("unchanged-format", 23), ("other", 5))
        old = (HERE / "native-latest-cl-command.txt").read_bytes()
        _, embedded = old.split(b" <<'" + DELIMITER + b"'\n", 1)
        namespace = {"__name__": "old_workstation_fixture"}
        exec(embedded[:-len(DELIMITER + b"\n")], namespace)
        alternative = self.work / "old-manifest"
        alternative.mkdir()
        previous = namespace["run"](alternative / "lite", time(11), self.gcc)
        current = qb.run(self.root, time(11), self.gcc)
        self.assertEqual(previous, current)

    def test_refuses_unexpected_input_shapes_before_output(self):
        for bad in (b"", b"<packages/>", b'<other revision="//x/y/...@19"/>',
                    b'<package revision="//x/../y/...@19"/>', b'<package revision="//x/y/..."/>',
                    b'<package revision="//x/y/...@0"/>',
                    b'<!DOCTYPE x [<!ENTITY a "text">]><package revision="&a;"/>',
                    b'<package revision="//x/y/...@19"/><bad/>', b'<package revision="//x/y/...@19"'):
            with self.subTest(bad=bad), self.assertRaises((ValueError, SyntaxError)):
                self.gcc.write_bytes(bad)
                qb.run(self.root, time(11), self.gcc)
        self.assertFalse(self.root.exists())

    def test_never_overwrites_existing_timestamp(self):
        name = self.add_baseline(11, ("first", 1))
        original = (self.root / name / qb.BASE_NAME).read_bytes()
        self.set_gcc(("would_overwrite", 2))
        with self.assertRaises(FileExistsError):
            qb.run(self.root, time(11), self.gcc)
        self.assertEqual((self.root / name / qb.BASE_NAME).read_bytes(), original)

    def test_refuses_symlink_ancestors_root_and_snapshot(self):
        self.set_gcc(("one", 1))
        outside = self.work / "outside"
        outside.mkdir()
        linked_parent = self.work / "manifest-link"
        linked_parent.symlink_to(outside, target_is_directory=True)
        with self.assertRaises(OSError):
            qb.run(linked_parent / "lite", time(11), self.gcc)
        self.root.symlink_to(outside, target_is_directory=True)
        with self.assertRaises(OSError):
            qb.run(self.root, time(11), self.gcc)
        self.root.unlink()
        self.root.mkdir()
        (self.root / qb.stamp(time(11))).symlink_to(outside, target_is_directory=True)
        with self.assertRaises(OSError):
            qb.run(self.root, time(11), self.gcc)
        self.assertEqual(list(outside.iterdir()), [])

    def test_rejects_changed_previous_snapshot_and_symlinked_base(self):
        name = self.add_baseline(10, ("first", 1))
        self.set_gcc(("today", 2))
        base = self.root / name / qb.BASE_NAME
        base.write_bytes(b"//changed/...\n")
        with self.assertRaisesRegex(ValueError, "previous-day base SHA-256 mismatch"):
            qb.run(self.root, time(11), self.gcc)
        base.unlink()
        base.symlink_to(self.gcc)
        with self.assertRaises(OSError):
            qb.run(self.root, time(11), self.gcc)
        self.assertFalse((self.root / qb.stamp(time(11))).exists())

    def test_paste_block_and_embedded_payload(self):
        payload = (HERE / "daily_qb.py").read_bytes()
        command = (HERE / "native-latest-cl-dualarch-command.txt").read_bytes()
        legacy = (HERE / "native-latest-cl-command.txt").read_bytes()
        self.assertEqual(hashlib.sha256(legacy).hexdigest(),
                         "7a2d6622bce56d3b9ae3a9709bf97316a7d32df38b10b6f26e255c6faa979722")
        self.assertEqual(command, render(payload))
        head, embedded = command.split(b" <<'" + DELIMITER + b"'\n", 1)
        self.assertIn(hashlib.sha256(payload).hexdigest().encode(), head)
        self.assertEqual(embedded, payload + DELIMITER + b"\n")
        subprocess.run(["bash", "-n"], input=command, check=True)
        damaged = command.replace(b"Snapshot an unpinned Lite", b"Snapshot a changed Lite", 1)
        run = subprocess.run(["bash"], input=damaged, capture_output=True)
        self.assertEqual(run.returncode, 2)
        self.assertIn(b"LITE_PAYLOAD_SHA256_MISMATCH", run.stderr)

    def test_paste_block_prompts_on_real_pty(self):
        self.set_gcc(("fixture", 19))
        payload = (HERE / "daily_qb.py").read_bytes()
        root = str(qb.NATIVE_ROOT).encode()
        self.assertEqual(payload.count(root), 1)
        test_command = self.work / "synthetic-command.txt"
        test_command.write_bytes(render(payload.replace(root, os.fsencode(self.root))))
        pid, fd = pty.fork()
        if pid == 0:
            os.execlp("bash", "bash", str(test_command))
        received = bytearray()
        deadline = monotonic() + 8
        finished = False
        mode_sent = path_sent = False
        try:
            while monotonic() < deadline:
                ready, _, _ = select.select([fd], [], [], max(0, deadline - monotonic()))
                if not ready:
                    break
                try:
                    data = os.read(fd, 8192)
                except OSError as exc:
                    if exc.errno != errno.EIO:
                        raise
                    finished = True
                    break
                if not data:
                    finished = True
                    break
                received.extend(data)
                if b"(base): " in received and not mode_sent:
                    os.write(fd, b"base\n")
                    mode_sent = True
                if b"Absolute GCC" in received and not path_sent:
                    os.write(fd, os.fsencode(self.gcc) + b"\n")
                    path_sent = True
            self.assertTrue(finished, received.decode(errors="replace"))
            self.assertIn(b"BASE output_lines=1", received)
            files = list(self.root.glob("*/base-manifest.txt"))
            self.assertEqual(len(files), 1)
            self.assertEqual(files[0].read_bytes(), b"//TIZEN/[MAIN]/fixture/...\n")
        finally:
            os.close(fd)
            if not finished:
                os.kill(pid, signal.SIGKILL)
            _, status = os.waitpid(pid, 0)
        self.assertEqual(os.waitstatus_to_exitcode(status), 0)


if __name__ == "__main__":
    unittest.main()
