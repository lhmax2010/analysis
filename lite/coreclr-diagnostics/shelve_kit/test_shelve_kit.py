from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_native
import prepare_shelf as kit


SPEC = b"""Name: coreclr-diagnostics
Version: 8.0.547301
Release: 37
Summary: Fixture
License: MIT
Source0: %{name}-%{version}.tar.gz

%description
Fixture
%prep
%setup -q -n %{name}-%{version}
%build
./build.sh
"""


def gbs_and_ledger():
    ledger = json.dumps([{"depotFile": kit.SPEC, "rev": "5", "sha256": kit.digest(SPEC)}]).encode()
    rows = [{"package": "coreclr-patched", "lane": lane, "scope": kit.SCOPE, "arch": "armv7l",
             "status": "pass", "exit_code": 0, "sos_memcall_diagnostic": False,
             "rpms": [{"file": "coreclr-diagnostics.armv7l.rpm", "bytes": 123}]} for lane in ("GCC", "Clang")]
    return ({"buildconf_sha256": kit.CONFS, "patch_sha256": kit.PATCH_SHA, "repository_metadata_unchanged": True,
             "lanes": rows, "inputs": {"coreclr-diagnostics": {"scope": kit.SCOPE, "spec": kit.SPEC_REL,
             "p4_head_receipt_sha256": kit.digest(ledger)}}}, ledger)


class ShelveKitTest(unittest.TestCase):
    def test_exact_edit_and_drift(self):
        edited = kit.edit_spec(SPEC)
        self.assertEqual(edited, SPEC.replace(b".tar.gz\n", b".tar.gz\nPatch1001: " +
                         Path(kit.PATCH_REL).name.encode() + b"\n", 1).replace(b"%{version}\n%build",
                         b"%{version}\n%patch -P 1001 -p1\n%build", 1))
        for invalid in (edited, SPEC.replace(b"-q -n", b"-n"), SPEC.replace(b"8.0.547301", b"8.0.0")):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                kit.edit_spec(invalid)

    def test_holds_on_failed_lane_or_wrong_head_ledger(self):
        report, ledger = gbs_and_ledger()
        self.assertEqual(kit.verified_heads(report, ledger)[kit.SPEC], ("5", kit.digest(SPEC)))
        with self.assertRaisesRegex(ValueError, "ledger hash"):
            kit.verified_heads(report, b"[]")
        report["lanes"][1]["status"] = "fail"
        with self.assertRaisesRegex(ValueError, "patched Clang did not pass"):
            kit.verified_heads(report, ledger)

    def test_limited_perforce_sequence_and_files(self):
        report, ledger = gbs_and_ledger()
        index = kit.verified_heads(report, ledger)
        patch_bytes = (HERE.parent / Path(kit.PATCH_REL).name).read_bytes()
        description = (HERE / "description.txt").read_text()
        with tempfile.TemporaryDirectory(dir=HERE) as folder:
            work = Path(folder)
            called = []
            expected = [{"depotFile": kit.SPEC, "action": "edit"}, {"depotFile": kit.PATCH, "action": "add"}]
            def mock_p4(args, client=None, data=None, tagged=False):
                called.append(tuple(args))
                if args[0] == "files":
                    return [{b"depotFile": kit.SPEC.encode(), b"rev": b"5"}]
                if args[0] == "print":
                    return SPEC
                if args[0] == "info":
                    return [{b"userName": b"fixture-user"}]
                if args[0] == "clients":
                    return []
                if args[0] == "client":
                    self.assertEqual(data.count(b"\n\t//TIZEN/"), 2)
                if args[0] == "sync":
                    local = work / "client" / kit.SPEC_REL
                    local.parent.mkdir()
                    local.write_bytes(SPEC)
                if args[0] == "change":
                    self.assertIn("TEST-ONLY – DO NOT SUBMIT".encode(), data)
                    return b"Change 777 created.\n"
                if args[0] == "opened":
                    return [{k.encode(): v.encode() for k, v in row.items()} for row in expected]
                if args[0] == "describe":
                    return [{b"change": b"777", b"desc": description.encode(), b"depotFile0": kit.SPEC.encode(),
                             b"action0": b"edit", b"depotFile1": kit.PATCH.encode(), b"action1": b"add"}]
                return b""
            with patch.object(kit, "p4", side_effect=mock_p4):
                receipt = kit.shelf(index, patch_bytes, description, work)
            self.assertEqual(receipt["cl"], "777")
            self.assertEqual((work / "client" / kit.PATCH_REL).read_bytes(), patch_bytes)
            self.assertEqual((work / "client" / kit.SPEC_REL).read_bytes(), kit.edit_spec(SPEC))
            self.assertEqual([row[0] for row in called], ["files", "print", "info", "clients", "client",
                             "sync", "change", "edit", "add", "opened", "shelve", "describe"])
            self.assertEqual(called[-2], ("shelve", "-c", "777", kit.SPEC, kit.PATCH))

    def test_head_drift_stops_before_the_client(self):
        with patch.object(kit, "p4", return_value=[{b"depotFile": kit.SPEC.encode(), b"rev": b"6"}]) as calls:
            with self.assertRaisesRegex(ValueError, "head changed"):
                kit.shelf({kit.SPEC: ("5", kit.digest(SPEC))}, b"", "", HERE)
        calls.assert_called_once_with(["files", "-e", kit.SCOPE + "/..."], tagged=True)

    def test_launcher_binds_reviewed_assets(self):
        command = (HERE / "native-coreclr-shelve-command.txt").read_bytes()
        delimiter = make_native.DELIMITER
        head, tail = command.split(b" <<'" + delimiter + b"'\n", 1)
        payload = make_native.payload_bytes()
        self.assertEqual(tail, payload + delimiter + b"\n")
        self.assertIn(kit.digest(payload).encode(), head)
        subprocess.run(["bash", "-n"], input=command, check=True)
        scope = {"__name__": "embedded_test"}
        exec(payload, scope)
        self.assertEqual(kit.digest(scope["asset"]("patch")), kit.PATCH_SHA)
        self.assertTrue(scope["asset"]("description").decode().startswith("TEST-ONLY – DO NOT SUBMIT"))


if __name__ == "__main__":
    unittest.main()
