from contextlib import redirect_stdout
from datetime import datetime, timezone
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from lite import daily_update as daily


parent = Path(__file__).resolve().parents[1]


def manifest(entries):
    xml = "".join(f'<project name="//depot/{name}" path="sub/{name}" revision="{rev}"/>\n'
                  for name, rev in entries)
    return f'<?xml version="1.0"?>\r\n<manifest>\r\n{xml}</manifest>\r\n'.encode()


class DailyTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=parent)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / daily.PRODUCT_ROOT
        self.root.mkdir(parents=True)
        self.out = Path(self.temp.name) / "archive"
        self.out.mkdir()
        self.config = {"precedence_root": str(self.root),
                       "manifest_rel_template": "builddata/manifest/{release}_{arch}.xml",
                       "publication_timezone": "Asia/Seoul"}

    def publish(self, suffix, xml, conf=b"safe fixture\n", cl="14500000",
                base="tizen-10.1-base-standard_20261210.3", x86=None):
        release = f"TIZEN-26-Tizen-Lite-KantSU2e-RELEASE_{suffix}"
        path = self.root / release
        (path / "builddata/manifest").mkdir(parents=True)
        token = "d8405e76223f3417603bb3de9c24aac12f5abd9acc54b98464c57a21f994ad05-build.conf"
        if x86 is None:
            x86 = manifest([("x86-keep", "701")])
        (path / f"builddata/manifest/{release}_armv7l.xml").write_bytes(xml)
        (path / f"builddata/manifest/{release}_x86_64.xml").write_bytes(x86)
        (path / "builddata" / token).write_bytes(conf)
        (path / "builddata/build.xml").write_text(
            f"<build><id>{release}</id><base_repo>http://base/{base}/</base_repo>"
            f"<buildconf_version>{daily.CONF}@{cl}</buildconf_version><buildconf>{token}</buildconf></build>")
        return release

    def run_at(self, day, hours=1):
        with redirect_stdout(io.StringIO()) as stream:
            code = daily.run(self.out, self.config, datetime(2026, 12, day, hours, tzinfo=timezone.utc))
        self.terminal = stream.getvalue()
        return code

    def test_snapshots_diff_shelf_provenance_and_rerun(self):
        day1 = manifest([("fixed", "vbs-fixed-20261210.000000-0-100"), ("removed", "200"), ("stable", "500")])
        self.publish("20261210.10", b"invalid XML in the release that must not be selected")
        release = self.publish("20261210.2", day1)
        self.assertEqual(self.run_at(10), 3)  # a missing manifest cannot masquerade as zero shelves
        first = self.out / "baselines/2026-12-10"
        self.assertEqual((first / "base-manifest.xml").read_bytes(), day1)
        self.assertEqual((first / "base-manifest.x86_64.xml").read_bytes(), manifest([("x86-keep", "701")]))
        receipt = json.loads((first / "receipt.json").read_bytes())
        self.assertEqual(receipt["release"], release)
        self.assertNotEqual(receipt["buildconf_token"].split("-")[0], receipt["buildconf_sha256"])
        self.assertIn("_20261210.10", self.terminal.split("SELECTED")[0])
        self.assertIn(f"SELECTED day=2026-12-10 release={release} same_day_count=2", self.terminal)
        self.assertIn(b"sub/fixed\t100\t", (first / "path-cl.tsv").read_bytes())
        self.assertIsNone(json.loads((first / "changes.json").read_bytes())["base"]["changed"])
        shelf = self.out / "shelve-manifest.txt"
        shelf.write_bytes(b"//depot/fixed/...@888\n//depot/removed/...@889\n"
                          b"//depot/stable/...@892\n//depot/unknown/...@890\n//depot/x86-keep/...@894\n")
        rows = [("//depot/fixed", "888", "sub/fixed", "fixed-src", "101", "adaptation receipt"),
                ("//depot/removed", "889", "sub/removed", "removed-src", "200", "adaptation receipt"),
                ("//depot/stable", "892", "sub/stable", "stable-src", "500", "adaptation receipt"),
                ("//depot/x86-keep", "894", "sub/x86-keep", "x86-src", "701", "adaptation receipt")]
        (self.out / "shelf-bases.tsv").write_bytes(daily.tsv(daily.LEDGER, rows))
        day2 = manifest([("fixed", "109"), ("added", "300"), ("stable", "500")])
        self.publish("20261211.1", day2, b"updated", cl="14500001", base="tizen-10.1-base-standard_20261211.1",
                     x86=manifest([("x86-keep", "701"), ("x86-add", "702")]))
        self.assertEqual(self.run_at(11), 3)
        second = self.out / "baselines/2026-12-11"
        diff = json.loads((second / "changes.json").read_bytes())
        self.assertEqual(diff["previous_day"], "2026-12-10")
        self.assertTrue(diff["base"]["changed"] and diff["buildconf_sha256"]["changed"])
        self.assertEqual(diff["projects_added"][0]["path"], "sub/added")
        self.assertEqual(diff["projects_removed"][0]["path"], "sub/removed")
        self.assertEqual(diff["project_cls_changed"][0]["before"]["cl"], "100")
        self.assertEqual(diff["x86_64"]["projects_added"][0]["path"], "sub/x86-add")
        self.assertIn(b"sub/x86-add\t702\t", (second / "path-cl.x86_64.tsv").read_bytes())
        reports = sorted((self.out / "shelf-reports").glob("*/shelves.json"))
        data = json.loads(reports[-1].read_bytes())
        self.assertEqual([r["status"] for r in data["records"]],
                         ["needs_readaptation", "project_removed", "unchanged", "missing_provenance", "unchanged"])
        self.assertEqual(data["records"][0]["adapted_base_cl"], "101")
        self.assertEqual(data["records"][0]["today_base_cl"], "109")
        self.assertEqual(data["records"][-1]["today_base_cls"], {"x86_64": "701"})

        shelf.write_bytes(b"")
        orig = (second / "receipt.json").read_bytes()
        self.assertEqual(self.run_at(11, 2), 0)
        self.assertEqual((second / "receipt.json").read_bytes(), orig)
        self.assertEqual(len(list((self.out / "shelf-reports").iterdir())), 3)

    def test_unknown_day_and_bad_pin(self):
        self.publish("20261210.1", manifest([("dummy", "100")]), cl="14404267")
        self.assertEqual(self.run_at(11), 2)
        self.assertIn("HOLD stage=release-selection day=2026-12-11", self.terminal)
        self.assertIn("PUBLISHED TIZEN-26-Tizen-Lite-KantSU2e-RELEASE_20261210.1", self.terminal)
        self.assertNotIn("SELECTED", self.terminal)
        with self.assertRaisesRegex(ValueError, "known SHA"):
            self.run_at(10)
        self.assertFalse((self.out / "baselines").exists())

    def test_http_403_and_404_stop_before_release_fetch(self):
        root = "http://localhost/" + daily.PRODUCT_ROOT
        self.config["precedence_root"] = root
        for status in (403, 404):
            with self.subTest(status=status):
                problem = HTTPError(root + "/", status, "fixture failure", None, None)
                with patch.object(daily.Publication, "fetch", side_effect=problem) as fetch:
                    self.assertEqual(self.run_at(11), 2)
                fetch.assert_called_once_with("")
                self.assertIn(f"HOLD stage=release-index http_status={status}", self.terminal)
                self.assertNotIn("SELECTED", self.terminal)
                self.assertFalse((self.out / "baselines").exists())

    def test_conflicting_reread_does_not_overwrite(self):
        old = manifest([("dummy", "100")])
        self.publish("20261211.2", old)
        self.run_at(11)
        self.publish("20261211.1", manifest([("dummy", "200")]))
        with self.assertRaisesRegex(ValueError, "same-day baseline conflict"):
            self.run_at(11, 2)
        self.assertEqual((self.out / "baselines/2026-12-11/base-manifest.xml").read_bytes(), old)

    def test_listing_urls_are_scope_bound(self):
        origin = "http://localhost/" + daily.PRODUCT_ROOT
        pub = daily.Publication(origin)
        name = "TIZEN-26-Tizen-Lite-KantSU2e-RELEASE_20261211.3"
        wrong = name[:-1] + "2"
        pub.fetch = lambda _: (f'<a href="{origin}/{name}/">r3</a>'
                               f'<a href="https://elsewhere/{daily.PRODUCT_ROOT}/{wrong}/">wrong</a>'
                               f'<a href="/different/{wrong}/">wrong</a>'
                               f'<a href="../{wrong}/">wrong</a>').encode()
        self.assertEqual(pub.listing()[0], [name])

    def test_reject_duplicate_and_unresolved_manifest(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            daily.projects(manifest([("p", "10"), ("p", "20")]))
        with self.assertRaisesRegex(ValueError, "unresolved"):
            daily.projects(b'<manifest><include name="something"/></manifest>')

    def run_native_entry_fixture(self, parent):
        run = daily.run
        fixed = datetime(2026, 12, 11, 1, tzinfo=timezone.utc)
        with (patch.object(daily, "MANIFEST_PARENT", parent),
              patch.object(daily.sys, "argv", ["fixture", json.dumps(self.config)]),
              patch.object(daily, "run", side_effect=lambda out, cfg, _: run(out, cfg, fixed)),
              redirect_stdout(io.StringIO())):
            return daily.main()

    def test_native_entry_keeps_output_inside_manifest_lite(self):
        parent = Path(self.temp.name) / "manifest"
        parent.mkdir()
        sibling = parent / "regular-shelves.txt"
        sibling.write_bytes(b"regular line stays untouched\n")
        original = sibling.stat()
        release = manifest([("lite-src", "100")])
        self.publish("20261211.1", release)
        self.assertEqual(self.run_native_entry_fixture(parent), 3)  # no active Lite shelves manifest
        lite = parent / "lite"
        self.assertEqual({p.name for p in parent.iterdir()}, {"lite", sibling.name})
        self.assertEqual((lite / "baselines/2026-12-11/base-manifest.xml").read_bytes(), release)
        self.assertTrue((lite / ".daily.lock").is_file())
        self.assertTrue((lite / "release-indexes").is_dir())
        self.assertTrue((lite / "shelf-reports").is_dir())
        self.assertEqual(sibling.read_bytes(), b"regular line stays untouched\n")
        self.assertEqual((sibling.stat().st_ino, sibling.stat().st_mtime_ns), (original.st_ino, original.st_mtime_ns))

    def test_native_entry_refuses_parent_lite_and_archive_symlinks(self):
        parent = Path(self.temp.name) / "manifest"
        parent.mkdir()
        outside = Path(self.temp.name) / "outside-lite"
        outside.mkdir()
        parent_link = Path(self.temp.name) / "parent-link"
        parent_link.symlink_to(parent, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "unexpected Native manifest parent"):
            self.run_native_entry_fixture(parent_link)
        self.assertFalse(list(parent.iterdir()))
        lite = parent / "lite"
        lite.symlink_to(outside, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "invalid output directory"):
            self.run_native_entry_fixture(parent)
        self.assertFalse(list(outside.iterdir()))
        lite.unlink()
        lite.mkdir()
        (lite / "release-indexes").symlink_to(outside, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "invalid output directory"):
            self.run_native_entry_fixture(parent)
        self.assertFalse(list(outside.iterdir()))


if __name__ == "__main__":
    unittest.main()
