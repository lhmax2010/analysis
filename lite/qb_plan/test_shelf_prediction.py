import base64
from copy import deepcopy
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zlib

HERE = Path(__file__).resolve().parent
LITE = HERE.parent
sys.path.insert(0, str(LITE))
from hq_submission.read_receipts import unpack_if_packet
from qb_plan.make_shelf_head_command import DELIMITER, make_payload
from qb_plan import render_shelf_forecast
from qb_plan.render_shelf_forecast import load_catalog, render, validate_receipt
from shelf_prediction import FIRST_ARM_COUNT, FIRST_ARM_SHA, REGULAR_SHA, SCHEMA, lite_roster, map_forecast


ARM = b"//depot/Product/a/...\n//lite/Product/same-name/...\n"
X86 = (b'<package revision="//depot/Product/a/...@101"/>\n'
       b'<package name="known-name" revision="//lite/Product/new-fork/...@202"/>\n')


class FallbackFixtureTest(unittest.TestCase):
    def test_exact_build_fixes_exclude_gcc_selection_and_optimization(self):
        # The real fallback is built from the same validated catalog and head schema.
        catalog = {"gcc_cohort": [{"shelf_cl": "2"}], "entries": [
            dict(cl=str(n), kind=kind, reason=reason, scope=f"//d/p{n}", package=f"p{n}", category="fixture")
            for n, kind, reason in ((1, "build fix", "missing header"), (2, "build fix", "compiler selection"),
                                    (3, "optimization", "speed"), (4, "build fix", "hard-coded GCC"),
                                    (5, "build fix", "format warning"))
        ]}
        forecast = {"rows": [{"cl": str(n), "class": "b" if n == 5 else "a"} for n in range(1, 6)],
                    "head_status": {"1": "needs_rebase_or_conflict_review"}}
        rows = list(csv.DictReader(io.StringIO(render_shelf_forecast.fallback(catalog, forecast)), delimiter="\t"))
        self.assertEqual([(row["cl"], row["status"]) for row in rows], [("1", "needs_rebase_or_conflict_review")])
ENTRIES = [
    {"cl": "1", "scope": "//depot/Product/a", "package": "alt-a", "kind": "build fix",
     "category": "Clang build", "reason": "Template instantiation rejected"},
    {"cl": "2", "scope": "//depot/Product/same-name", "package": "something-else", "kind": "build fix",
     "category": "warning-as-error", "reason": "-Werror diagnostic"},
    {"cl": "3", "scope": "//depot/Product/original", "package": "known-name", "kind": "optimization",
     "category": "optimization", "reason": "Enable MLGO"},
    {"cl": "4", "scope": "//depot/other/missing", "package": "missing", "kind": "build fix",
     "category": "Clang build", "reason": "No Lite target"},
]
BASE = "//depot/Product/a"


class MappingTests(unittest.TestCase):
    def setUp(self):
        self.forecast = map_forecast(ENTRIES, lite_roster(ARM), lite_roster(X86))

    def test_exact_leaf_name_and_xml_alias(self):
        self.assertEqual(self.forecast["counts"], {"a": 1, "b": 2, "c": 1})
        self.assertEqual(self.forecast["architecture_counts"], {"armv7l": 2, "x86_64": 2, "shared": 1})
        self.assertEqual(self.forecast["rows"][0]["matches"], [[BASE, ["armv7l", "x86_64"]]])
        self.assertEqual(self.forecast["rows"][2]["matches"], [["//lite/Product/new-fork", ["x86_64"]]])

    def test_exact_path_precedes_names_and_names_are_case_sensitive(self):
        x86 = b'<qb><package name="alt-a" revision="//lite/A/same/...@101"/></qb>'
        arm = ARM + b"//lite/Product/Missing/...\n"
        data = map_forecast(ENTRIES, lite_roster(arm), lite_roster(x86))
        self.assertEqual(data["rows"][0]["matches"], [[BASE, ["armv7l"]]])
        self.assertEqual(data["rows"][3]["class"], "c")

    def test_rejects_invalid_rosters(self):
        for value in (b"//depot/Product/a/...@10\n", ARM + ARM,
                      b'<qb>unexpected<package revision="//a/b/...@1"/></qb>',
                      b'<!DOCTYPE qb><qb><package revision="//a/b/...@1"/></qb>',
                      b'<qb><package revision="//a/../b/...@1"/></qb>'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                lite_roster(value)

    def test_receipt_and_report(self):
        forecast = deepcopy(self.forecast)
        forecast["architecture_counts"]["armv7l"] = FIRST_ARM_COUNT
        forecast.update(schema=SCHEMA, s18_sha256=REGULAR_SHA, arm_sha256=FIRST_ARM_SHA,
                        x86_sha256=sha256(X86).hexdigest(),
                        head_status={"1": "at_head", "2": "needs_rebase_or_conflict_review", "3": "manual_review"})
        raw = json.dumps(forecast).encode()
        packet = (f"PACKET forecast.json encoding=zlib+base64 sha256={sha256(raw).hexdigest()} parts=1\n"
                  f"PART 0001/0001 {base64.b64encode(zlib.compress(raw)).decode()}\n").encode()
        receipt = json.loads(unpack_if_packet(packet))
        with self.assertRaisesRegex(ValueError, "audit roster identity"):
            validate_receipt(receipt, ENTRIES)
        pinned_fixture = {"X86_SHA": forecast["x86_sha256"], "BASELINE_COUNTS": forecast["architecture_counts"]}
        with patch.multiple(render_shelf_forecast, **pinned_fixture):
            validate_receipt(receipt, ENTRIES)
        report = render({"entries": ENTRIES, "gcc_cohort": [{"package": "something-else", "shelf_cl": "2"}]},
                        receipt, forecast["x86_sha256"])
        self.assertIn("| A · Exact path | 1 |", report)
        self.assertIn("| B · Same name | 2 |", report)
        self.assertLess(report.index("Template instantiation rejected"), report.index("Enable MLGO"))
        self.assertIn("needs_rebase_or_conflict_review", report)
        self.assertNotIn("No Lite target", report)
        receipt["rows"][0]["matches"][0][0] = "//lite/Product/substituted"
        with (patch.multiple(render_shelf_forecast, **pinned_fixture),
              self.assertRaisesRegex(ValueError, "path relation")):
            validate_receipt(receipt, ENTRIES)

    def test_pinned_catalog_and_hq_cohort(self):
        catalog = load_catalog()
        entries = {row["cl"]: row for row in catalog["entries"]}
        self.assertEqual(len(entries), 930)
        self.assertEqual(len(catalog["gcc_cohort"]), 27)
        self.assertTrue(all(row["shelf_cl"] in entries for row in catalog["gcc_cohort"]))
        self.assertEqual(entries["14446699"]["kind"], "optimization")
        self.assertEqual(entries["14392070"]["kind"], "compatibility check")


def shelved(cl, *files):
    row = {"code": "stat", "status": "pending", "change": cl, "shelved": "", "time": "12345"}
    for i, (path, action, rev) in enumerate(files):
        row.update({f"depotFile{i}": path, f"action{i}": action, f"rev{i}": rev})
    return row


def head(path, rev, action):
    return {"code": "stat", "depotFile": path, "rev": rev, "change": "9001", "action": action}


class NativePayloadTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = make_payload()
        cls.native = {"__name__": "workstation_fixture"}
        exec(compile(cls.payload, "shelf-head-fixture", "exec"), cls.native)

    def test_paste_block_and_embedded_hash(self):
        paste = (HERE / "native-shelf-head-command.txt").read_bytes()
        marker = b" <<'" + DELIMITER + b"'\n"
        header, found, remainder = paste.partition(marker)
        self.assertEqual(found, marker)
        self.assertEqual(remainder, self.payload + DELIMITER + b"\n")
        self.assertIn(sha256(self.payload).hexdigest().encode(), header)
        self.assertEqual((HERE / "native-shelf-head-payload.sha256").read_text().split()[0],
                         sha256(self.payload).hexdigest())

    def test_audit_files_and_shelf_status(self):
        stale, current, added = (f"{BASE}/{name}" for name in ("stale.cc", "same.h", "new.patch"))
        missing, gone, move = (f"{BASE}/{name}" for name in ("unverified", "deleted", "renamed"))
        outside = "//depot/Product/b/cross-package"

        def p4(verb, args):
            if verb == "describe":
                self.assertEqual(args[:2], ["-S", "-s"])
                return [shelved("1", (stale, "edit", "4"), (current, "edit", "1")),
                        shelved("2", (added, "add", "1"), (current, "edit", "1")),
                        shelved("3", (missing, "add", "1")),
                        shelved("4", (outside, "edit", "1"), (move, "move/add", "1")),
                        shelved("5", (gone, "add", "1"))]
            self.assertEqual(verb, "files")
            self.assertEqual(sorted(args), sorted((stale, current, added, missing, outside, move, gone)))
            return [head(stale, "5", "edit"), head(current, "1", "edit"), head(outside, "1", "add"),
                    head(gone, "2", "delete"), {"code": "error", "data": f"{added} - no such file(s).\n"}]

        results, errors = self.native["audit"]({str(i): BASE for i in range(1, 7)}, p4)
        self.assertEqual(errors, [])
        self.assertEqual([results[str(i)]["status"] for i in range(1, 7)], [
            "needs_rebase_or_conflict_review", "at_head_with_adds", "manual_review", "manual_review",
            "manual_review", "shelf_unverified",
        ])
        states = {row["file"]: row["status"] for result in results.values() for row in result.get("files", [])}
        self.assertEqual(states[stale], "behind_head")
        self.assertEqual(states[missing], "head_unverified")
        self.assertEqual(states[gone], "add_deleted_history")
        self.assertEqual(states[move], "manual_base_check")

    def test_permission_error_cannot_clear_add(self):
        path = BASE + "/c.txt"

        def p4(verb, args):
            if verb == "describe":
                return [shelved("1", (path, "add", "1"))]
            return [{"code": "error", "data": "Perforce password invalid or unset."}]

        results, errors = self.native["audit"]({"1": BASE}, p4)
        self.assertEqual(results["1"]["status"], "manual_review")
        self.assertEqual(errors[0]["verb"], "files")

    def test_packet_round_trip(self):
        raw = b'{"counts":{"a":1,"b":2,"c":3}}\n'
        with TemporaryDirectory(dir=HERE) as folder:
            work = Path(folder)
            (work / "forecast.json").write_bytes(raw)
            output = io.StringIO()
            with patch("sys.stdout", output):
                self.native["display_packet"](work, "forecast.json")
            self.assertEqual(unpack_if_packet(output.getvalue().encode()), raw)


if __name__ == "__main__":
    unittest.main()
