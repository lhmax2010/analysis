import contextlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from lite import shelf_mapping as tool


def xml(*records):
    return ("<manifest>" + "".join(f'<project name="{name}" path="{path}" revision="{rev}"/>'
                                   for name, path, rev in records) + "</manifest>").encode()


class ShelfMappingTest(unittest.TestCase):
    def test_present_absent_different_and_case_sensitive(self):
        data = xml(("//TIZEN/[MAIN]/app/ui", "workspace/renamed", "vbs-ui-20261211.070000-0-123"),
                   ("TIZEN/[MAIN]/app/codec", "workspace/codec", "321"),
                   ("//TIZEN/[MAIN]/other/ui", "workspace/other", "333"))
        shelf = ("//TIZEN/[MAIN]/app/ui/...@123\n//TIZEN/[MAIN]/app/codec/...@320\n"
                 "//TIZEN/[MAIN]/app/uix/...@42\n//tizen/[MAIN]/app/ui/...@123\n")
        rows, unknown = tool.mapping(shelf, data)
        self.assertEqual([r[0] for r in rows], ["present_same_cl", "present_different_cl", "absent", "absent"])
        self.assertEqual(rows[0][4], "workspace/renamed")
        self.assertEqual(rows[1][5], "321")
        self.assertEqual(unknown, [])

    def test_scope_containment_and_duplicate_shelf_line(self):
        data = xml(("//depot/app/ui", "ui", "1"), ("//depot/app/ui/nested", "nested", "2"),
                   ("//depot/app/widget", "widget", "3"))
        rows, _ = tool.mapping("//depot/app/...@1\n//depot/app/...@1\n//depot/app/ui/nested/packaging/...@2\n", data)
        self.assertEqual(len(rows), 4)
        self.assertEqual([r[-1] for r in rows], ["shelf_covers_project"] * 3 + ["shelf_inside_project"])
        self.assertEqual((rows[-1][0], rows[-1][4]), ("present_same_cl", "nested"))

    def test_unresolved_does_not_guess_by_workspace_or_basename(self):
        data = xml(("app", "workspace/app", "19"))
        rows, unknown = tool.mapping("//depot/base/app/...@19", data)
        self.assertEqual((rows[0][0], unknown), ("unresolved", ["workspace/app"]))
        rows, unknown = tool.mapping("//depot/base/app/...@19", data, "//depot/base")
        self.assertEqual((rows[0][0], unknown), ("present_same_cl", []))

    def test_absolute_path_identity_and_conflict(self):
        data = xml(("alias", "//depot/app", "19"))
        self.assertEqual(tool.mapping("//depot/app/...@19", data)[0][0][0], "present_same_cl")
        conflict = xml(("//depot/app-other", "//depot/app", "19"))
        with self.assertRaisesRegex(ValueError, "different depots"):
            tool.mapping("//depot/app/...@19", conflict)

    def test_reject_invalid_input_and_allow_empty_shelves(self):
        data = xml(("//depot/app", "workspace/app", "19"))
        self.assertEqual(tool.mapping("", data), ([], []))
        with self.assertRaisesRegex(ValueError, "bad shelf manifest line"):
            tool.mapping("//depot/app@100", data)
        with self.assertRaisesRegex(ValueError, "invalid depot path"):
            tool.mapping("//depot/../app/...@100", data)
        with self.assertRaisesRegex(ValueError, "unresolved include"):
            tool.mapping("", b'<manifest><include name="anything" /></manifest>')

    def test_cli_tsv_keeps_both_cl_columns(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[1]) as work:
            regular, lite = (Path(work) / text for text in ("regular.txt", "lite.xml"))
            regular.write_text("//depot/app/...@18\n")
            lite.write_bytes(xml(("//depot/app", "workspace/app", "19")))
            with patch.object(sys, "argv", ["tool", str(regular), str(lite)]), contextlib.redirect_stdout(io.StringIO()) as out:
                tool.main()
        self.assertEqual(out.getvalue().splitlines()[0].split("\t"), list(tool.FIELDS))
        self.assertIn("present_different_cl\t//depot/app\t18\t//depot/app\tworkspace/app\t19\texact", out.getvalue())


if __name__ == "__main__":
    unittest.main()
