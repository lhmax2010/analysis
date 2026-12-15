from pathlib import Path
import json
import marshal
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

PREVIOUS = (b"# Saved client\n\nClient:\tDEV-Toolchain-Tizen_Lite\n\nOwner:\tfixture-user\n\n"
            b"Host:\tfixture-host\n\nDescription:\n\tPersistent Lite workspace.\n\n"
            b"Root:\t/old/client\n\nAltRoots:\n\t/alternate/client\n\nOptions:\tallwrite clobber unlocked\n\n"
            b"LineEnd:\tlocal\n\nView:\n\t//first/file //DEV-Toolchain-Tizen_Lite/first/file\n"
            b"\t//second/file //DEV-Toolchain-Tizen_Lite/second/file\n\n")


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

    def verify_shelf_sequence(self, previous):
        report, ledger = gbs_and_ledger()
        index = kit.verified_heads(report, ledger)
        patch_bytes = (HERE.parent / Path(kit.PATCH_REL).name).read_bytes()
        description = (HERE / "description.txt").read_text()
        with tempfile.TemporaryDirectory(dir=HERE) as folder:
            work = Path(folder)
            called = []
            expected = [{"depotFile": kit.SPEC, "action": "edit"}, {"depotFile": kit.PATCH, "action": "add"}]
            def mock_p4(args, client=None, data=None, tagged=False, cwd=None):
                called.append(tuple(args))
                if client is not None:
                    self.assertEqual(client, kit.CLIENT)
                if args[0] == "files":
                    return [{b"depotFile": kit.SPEC.encode(), b"rev": b"5"}]
                if args[0] == "print":
                    return SPEC
                if args[0] == "info":
                    return [{b"userName": b"fixture-user"}]
                if args[0] == "clients":
                    return [{b"client": kit.CLIENT.encode()}] if previous else []
                if args[0] == "client":
                    if args[1] == "-o":
                        return previous
                    self.assertEqual(data.count(b"\n\t//TIZEN/"), 2)
                    self.assertIn(kit.CLIENT.encode(), data)
                    view = data.split(b"View:\n", 1)[1].split()
                    self.assertEqual(view[::2], [f"{kit.SCOPE}/{folder}/...".encode()
                                                 for folder in ("packaging", "src")])
                    self.assertEqual(view[1::2], [f"//{kit.CLIENT}/src/{kit.SCOPE[2:].replace('[', '').replace(']', '')}/{folder}/...".encode()
                                                   for folder in ("packaging", "src")])
                if args[0] == "where":
                    self.assertEqual(cwd, work / "client")
                    return [{b"depotFile": path.encode(), b"path": bytes(cwd / kit.CLIENT_SOURCE / rel)}
                            for path, rel in ((kit.SPEC, kit.SPEC_REL), (kit.PATCH, kit.PATCH_REL))]
                if args[0] == "sync":
                    self.assertEqual(args, ["sync", "-q", "-f", f"{kit.SPEC}#5"])
                    local = work / "client" / kit.CLIENT_SOURCE / kit.SPEC_REL
                    local.parent.mkdir(parents=True)
                    local.write_bytes(SPEC)
                if args[0] == "change":
                    self.assertIn("TEST-ONLY – DO NOT SUBMIT".encode(), data)
                    return b"Change 777 created.\n"
                if args[0] == "opened":
                    if len(args) == 1:
                        return []
                    return [{k.encode(): v.encode() for k, v in row.items()} for row in expected]
                if args[0] == "describe":
                    return [{b"change": b"777", b"desc": description.encode(), b"depotFile0": kit.SPEC.encode(),
                             b"action0": b"edit", b"depotFile1": kit.PATCH.encode(), b"action1": b"add"}]
                return b""
            with patch.object(kit, "p4", side_effect=mock_p4):
                receipt = kit.shelf(index, patch_bytes, description, work)
            self.assertEqual(receipt["cl"], "777")
            self.assertEqual(receipt["client"], "DEV-Toolchain-Tizen_Lite")
            self.assertEqual((work / "client" / kit.CLIENT_SOURCE / kit.PATCH_REL).read_bytes(), patch_bytes)
            self.assertEqual((work / "client" / kit.CLIENT_SOURCE / kit.SPEC_REL).read_bytes(), kit.edit_spec(SPEC))
            prior_check = ["client", "opened"] if previous else []
            self.assertEqual([row[0] for row in called],
                             ["files", "print", "info", "clients", *prior_check, "client", "where",
                              "sync", "change", "edit", "add", "opened", "shelve", "describe"])
            self.assertEqual(called[-2], ("shelve", "-c", "777", kit.SPEC, kit.PATCH))
            form = (work / "client.form").read_bytes()
            if previous:
                self.assertEqual(receipt["previous_client_spec"], previous.decode())
                self.assertEqual((work / "previous-client.form").read_bytes(), previous)
                expected_form = previous.split(b"View:")[0].replace(b"/old/client", bytes(work / "client"))
                self.assertEqual(form, expected_form + kit.client_view() + b"\n")
            else:
                self.assertIsNone(receipt["previous_client_spec"])
                self.assertFalse((work / "previous-client.form").exists())
                self.assertIn(b"Owner: fixture-user\n", form)
                self.assertIn(f"Root: {work}/client\n".encode(), form)

    def test_client_absent_creates_fixed_two_file_client(self):
        self.verify_shelf_sequence(None)

    def test_client_present_and_clean_changes_only_root_and_view(self):
        self.verify_shelf_sequence(PREVIOUS)

    def test_existing_client_with_opened_files_or_wrong_owner_stops(self):
        listed = [{b"client": kit.CLIENT.encode()}]
        for prior, rows, trips, error in (
                (PREVIOUS, [{b"depotFile": kit.SPEC.encode()}], 3, "has opened files"),
                (PREVIOUS.replace(b"fixture-user", b"another-user"), [], 2, "Owner")):
            with (self.subTest(error=error),
                  patch.object(kit, "p4", side_effect=[listed, prior, rows]) as p4,
                  self.assertRaisesRegex(ValueError, error)):
                kit.prepare_client("fixture-user", HERE / "unused")
            self.assertEqual(p4.call_count, trips)
            self.assertTrue(all(call.args[0][0] in ("clients", "client", "opened") for call in p4.call_args_list))
            self.assertEqual(p4.call_args_list[1].args, (["client", "-o", kit.CLIENT],))

    def test_only_explicit_no_opened_response_counts_as_empty(self):
        args = ["opened"]
        no_open = {b"code": b"error", b"generic": 17, b"data": b"File(s) not opened on this client.\n"}
        commands = [subprocess.CompletedProcess(args, 1, marshal.dumps(record), b"") for record in
                    (no_open, no_open | {b"data": b"Perforce password invalid or unset.\n"})]
        with patch.object(kit.subprocess, "run", side_effect=commands):
            self.assertEqual(kit.p4(args, kit.CLIENT, tagged=True), [])
            with self.assertRaisesRegex(ValueError, "password invalid"):
                kit.p4(args, kit.CLIENT, tagged=True)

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
