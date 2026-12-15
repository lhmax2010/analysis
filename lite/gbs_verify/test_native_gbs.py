import os
from pathlib import Path
import shutil
import stat
import subprocess
import tarfile
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from lite.gbs_verify import native_gbs as gbs
from lite.gbs_verify.make_native import DELIMITER, payload_bytes


HERE = Path(__file__).resolve().parent


class NativeGBSTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=HERE)
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)

    def test_only_pinned_repositories_are_read(self):
        with patch.object(gbs, "fetch", return_value=b"<repomd/>") as fetch:
            chosen, urls, hashes = gbs.repository_inputs(self.work)
        self.assertEqual(chosen, gbs.PRODUCT)
        for arch in gbs.ARCHES:
            self.assertTrue(urls[f"base/{arch}"].startswith(gbs.BASE))
            self.assertTrue(urls[f"product/{arch}"].startswith(gbs.PRODUCT))
            self.assertIn(hashes[f"product/{arch}"], [gbs.file_sha(p) for p in self.work.glob("repomd-*")])
        self.assertEqual(fetch.call_count, 4)
        with patch.object(gbs, "fetch", side_effect=HTTPError(gbs.PRODUCT, 404, "expired", None, None)) as fetch:
            with self.assertRaises(HTTPError):
                gbs.repository_inputs(self.work)
            self.assertEqual(fetch.call_count, 1)

    def test_product_gate_rejects_missing_and_ineligible_providers(self):
        evidence = {"requirements": {name: {"status": "checked", "providers": [
            [name, "1.0", "armv7l", "EQ", "1.0", True, "fixture.rpm"]]}
            for name in gbs.PRODUCT_CAPABILITIES}}
        with patch("lite.repo_audit.native_coverage.repository", return_value=evidence) as repository:
            self.assertEqual(gbs.product_gate(gbs.PRODUCT, b"repomd"), evidence)
            repository.assert_called_once_with(gbs.PRODUCT, gbs.PRODUCT_CAPABILITIES, repomd=b"repomd")
            evidence["requirements"]["dbus"]["providers"][0][2] = "x86_64"
            evidence["requirements"]["shared-mime-info"]["providers"].clear()
            with self.assertRaisesRegex(ValueError, "missing required capabilities: dbus, shared-mime-info"):
                gbs.product_gate(gbs.PRODUCT, b"repomd")

    def test_failed_product_gate_stops_before_p4_staging(self):
        repo = {"product/armv7l": gbs.PRODUCT}
        (self.work / "repomd-product-armv7l.xml").write_bytes(b"pinned")
        with (patch.object(gbs, "repository_inputs", return_value=(gbs.PRODUCT, repo, {})),
              patch.object(gbs, "product_gate", side_effect=ValueError("missing required capabilities: dbus")),
              patch.object(gbs, "stage") as stage, patch.object(gbs, "summary_packet") as packet):
            self.assertEqual(gbs.audit(self.work, b"a", b"b", b"c", {"product-lib": "//fixture"}), 2)
        stage.assert_not_called()
        self.assertIn("missing required capabilities: dbus", packet.call_args.args[1]["audit_error"])

    def test_p4_immutable_revision_print(self):
        root = "//TIZEN/[MAIN]/lib"
        data = [{"depotFile": root + "/foo%40bar", "rev": "3", "change": "5", "type": "text+x"}]
        seen = []
        def run(argv, **kwargs):
            seen.append(argv)
            staged = Path(argv[4])
            staged.write_bytes(b"staged bytes")
            staged.chmod(0o444)
            return subprocess.CompletedProcess(argv, 0, b"", b"")
        with patch.object(gbs, "p4_files", return_value=data), patch.object(gbs.subprocess, "run", side_effect=run):
            rows = gbs.print_head(root, self.work / "source")
        self.assertEqual(seen[0][:4], ["p4", "print", "-q", "-o"])
        self.assertEqual(seen[0][-1], root + "/foo%40bar#3")
        self.assertEqual(rows[0]["sha256"], gbs.digest(b"staged bytes"))
        self.assertEqual(stat.S_IMODE((self.work / "source/foo@bar").stat().st_mode), 0o755)
        with self.assertRaises(ValueError):
            gbs.relative_depot("a/../b")

    def test_stage_read_only_spec_source0_and_packaging_patch(self):
        scope = "//TIZEN/fixture"
        spec_path, archive_path, patch_path = ("packaging/fixture.spec", "packaging/fixture-1.0.tar.gz",
                                               "packaging/vendor.patch")
        original = self.work / "print-input"
        (original / "packaging").mkdir(parents=True)
        (original / spec_path).write_text("Name: fixture\nVersion: 1.0\nSource0: %{name}-%{version}.tar.gz\n"
                                         "Patch0: vendor.patch\n%prep\n%setup -q\n%build\n: compile\n")
        (original / patch_path).write_bytes(b"retained vendor patch\n")
        tree = self.work / "fixture-1.0"
        tree.mkdir()
        (tree / "source.c").write_text("int main(void) { return 0; }\n")
        with tarfile.open(original / archive_path, "w:gz") as archive:
            archive.add(tree, arcname=tree.name)
        rows = [{"depotFile": scope + "/" + file, "rev": "1", "change": "10", "type": "text"}
                for file in (spec_path, archive_path, patch_path)]
        for file in (spec_path, archive_path, patch_path):
            (original / file).chmod(0o444)
        run = subprocess.run
        unarchive = gbs.materialize_source0

        def print_fixture(argv, **kwargs):
            if argv[:2] == ["p4", "print"]:
                relative = argv[-1].removeprefix(scope + "/").removesuffix("#1")
                shutil.copy2(original / relative, Path(argv[4]))
                return subprocess.CompletedProcess(argv, 0, b"", b"")
            return run(argv, **kwargs)

        def check_staged_modes(root, spec):
            for file in (spec_path, archive_path, patch_path):
                self.assertEqual(stat.S_IMODE((root / file).stat().st_mode), 0o644)
            return unarchive(root, spec)

        with (patch.object(gbs, "p4_files", return_value=rows),
              patch.object(gbs.subprocess, "run", side_effect=print_fixture),
              patch.object(gbs, "materialize_source0", side_effect=check_staged_modes)):
            stage, metadata = gbs.stage(self.work, "x86_64-package", [scope], os.environ.copy())
        self.assertIn("LITE_GBS_PROBE phase=prep", (stage / spec_path).read_text())
        self.assertTrue((stage / "source.c").is_file())
        self.assertFalse((stage / archive_path).exists())
        self.assertEqual(metadata["source0_sha256"], gbs.file_sha(original / archive_path))
        self.assertEqual((stage / patch_path).read_bytes(), (original / patch_path).read_bytes())
        self.assertTrue(all(stat.S_IMODE((original / path).stat().st_mode) == 0o444
                            for path in (spec_path, archive_path, patch_path)))

    def test_refuses_to_chmod_linked_stage_files(self):
        unchanged = self.work / "original"
        unchanged.write_text("source")
        unchanged.chmod(0o444)
        linked = self.work / "linked"
        linked.symlink_to(unchanged)
        with self.assertRaises(OSError):
            gbs.staged_file_sha(linked, "text")
        linked.unlink()
        os.link(unchanged, linked)
        with self.assertRaisesRegex(ValueError, "private"):
            gbs.staged_file_sha(linked, "text")
        self.assertEqual(stat.S_IMODE(unchanged.stat().st_mode), 0o444)

    def test_lane_blockers_name_the_operation(self):
        feed = {"product/armv7l": "http://fixture/"}
        report = {}
        scopes = {"product-lib": "//TIZEN/fixture"}
        audit = self.work / "audit"
        audit.mkdir()
        (audit / "repomd-product-armv7l.xml").write_bytes(b"pinned")
        source = self.work / "source"
        source.mkdir()
        with (patch.object(gbs, "repository_inputs", return_value=(gbs.PRODUCT, feed, {"product/armv7l": gbs.digest(b"r")})),
              patch.object(gbs, "config_text", return_value=""),
              patch.object(gbs, "product_gate", return_value={}),
              patch.object(gbs, "stage", return_value=(source, {"scope": "//TIZEN/fixture", "spec": "fixture.spec"})),
              patch.object(gbs, "exec_metadata", side_effect=PermissionError("fixture access denied")),
              patch.object(gbs, "fetch", return_value=b"r"),
              patch.object(gbs, "summary_packet", side_effect=lambda _, data: report.update(data))):
            self.assertEqual(gbs.audit(audit, b"GCC", b"Clang", b"patch", scopes), 3)
        self.assertTrue(report["repository_metadata_unchanged"])
        self.assertEqual([row["status"] for row in report["lanes"]], ["blocked", "blocked"])
        for row in report["lanes"]:
            self.assertRegex(row["reason"], r"^run GBS build \(.+/gbs.log\): fixture access denied$")

    def test_arm_mapping_spans(self):
        sections = """  [ 7] .text PROGBITS 00000100 000800 000040 00 AX 0 0 4
  [ 8] .data PROGBITS 00000200 000900 000040 00 WA 0 0 4"""
        symbols = """1: 00000100 0 NOTYPE LOCAL DEFAULT 7 $a.0
  2: 00000120 0 NOTYPE LOCAL DEFAULT 7 $t
  3: 00000130 0 NOTYPE LOCAL DEFAULT 7 $d
  4: 00000200 0 NOTYPE LOCAL DEFAULT 8 $a"""
        measured = gbs.classify_sections(sections, symbols)
        self.assertEqual((measured["arm_bytes"], measured["thumb_bytes"], measured["mapping_data_bytes"]),
                         (32, 16, 16))
        self.assertEqual(measured["instruction_mode"], "mixed")
        self.assertIsNone(gbs.classify_sections(sections, ""))

    def test_build_log_capture(self):
        log = self.work / "build.log"
        log.write_text("[   2s] LITE_GBS_PROBE phase=build optflags=-O2 -mthumb\n"
                       "[   3s] LITE_GBS_PROBE phase=build CC=armv7l-tizen-linux-clang\n"
                       "[   9s] disasm.h: error: SOSEHInfo [-Werror,-Wnontrivial-memcall]\n"
                       "[  10s] error: Bad exit status\n")
        first, values, _, diagnostic = gbs.extract_build_evidence([log])
        self.assertTrue(diagnostic)
        self.assertTrue(first["line"].startswith("disasm.h"))
        self.assertEqual(values["build"]["mthumb_count"], 1)
        self.assertEqual(values["build"]["CC"], "armv7l-tizen-linux-clang")

    def test_matrix_requires_positive_builds_and_negative_control(self):
        probe = {"build": {"optflags": "-Os -mthumb", "toolchain": "clang", "CC": "clang", "CXX": "clang++"}}
        good = {"package": "coreclr-patched", "lane": "Clang", "status": "pass", "in_root": probe}
        negative = {"package": "coreclr-unpatched", "lane": "Clang", "status": "fail", "sos_memcall_diagnostic": True}
        self.assertEqual(gbs.evaluate_matrix([good, negative]), [])
        self.assertEqual(len(gbs.evaluate_matrix([dict(good, in_root={}), dict(negative, sos_memcall_diagnostic=False)])), 2)

    @unittest.skipUnless(shutil.which("gbs") and shutil.which("rpmspec"), "GBS and RPM fixture tools")
    def test_real_gbs_export_instrumented_source0(self):
        source = self.work / "source"
        packaging = source / "packaging"
        packaging.mkdir(parents=True)
        spec = packaging / "fixture.spec"
        spec.write_text("Name: fixture\nVersion: 1.0\nRelease: 1\nSummary: test\nLicense: MIT\n"
                        "Source0: %{name}-%{version}.tar.gz\n%description\nFixture\n"
                        "%prep\n%setup -q\n%build\n: compile\n%install\n: install\n")
        tree = self.work / "fixture-1.0"
        tree.mkdir()
        (tree / "fixture.c").write_text("int main(void) { return 0; }\n")
        with tarfile.open(packaging / "fixture-1.0.tar.gz", "w:gz") as archive:
            archive.add(tree, arcname=tree.name)
        receipt = gbs.materialize_source0(source, spec)
        self.assertEqual(receipt["kind"], "tracked_source0_repacked_by_gbs")
        gbs.instrument(spec)
        env = os.environ | {"TMPDIR": str(self.work)}
        gbs.make_git(source, env)
        dest = self.work / "export"
        dest.mkdir()
        config = self.work / "gbs.conf"
        config.write_text("[general]\n")
        exported = subprocess.run(["gbs", "-c", str(config), "export", str(source), "-o", str(dest),
                                   "--spec", spec.name, "--fallback-to-native", "--outdir-directly"],
                                  cwd=source, env=env, capture_output=True, text=True, timeout=40)
        self.assertEqual(exported.returncode, 0, exported.stdout + exported.stderr)
        with tarfile.open(dest / "fixture-1.0.tar.gz") as archive:
            self.assertIn("fixture-1.0/fixture.c", archive.getnames())
        parsed = subprocess.check_output(["rpmspec", "-P", str(dest / spec.name)], text=True)
        self.assertIn("LITE_GBS_PROBE phase=build optflags=%s", parsed)
        self.assertIn("LITE_GBS_PROBE phase=prep toolchain=%s", parsed)

    def test_launcher_contains_pinned_candidate_and_patch(self):
        command = (HERE / "native-gbs-command.txt").read_bytes()
        header, body = command.split(b" <<'" + DELIMITER + b"'\n", 1)
        payload = payload_bytes()
        self.assertIn(gbs.digest(payload).encode(), header)
        self.assertEqual(body, payload + DELIMITER + b"\n")
        subprocess.run(["bash", "-n"], input=command, check=True)
        scope = {"__name__": "fixture"}
        exec(payload, scope)
        self.assertEqual(gbs.digest(scope["resource"]("clang")), gbs.CLANG_SHA)
        self.assertIn(b"tv-viewer-app", scope["resource"]("cases"))
        self.assertEqual(scope["resource"]("disasm_patch"),
                         (HERE.parent / "coreclr-diagnostics/fix-clang22-disasm-nontrivial-memcall.patch").read_bytes())
        tampered = command.replace(b"Local two-lane Lite GBS", b"Changed Lite GBS", 1)
        rejected = subprocess.run(["bash"], input=tampered, capture_output=True)
        self.assertEqual(rejected.returncode, 2)
        self.assertIn(b"LITE_PAYLOAD_SHA256_MISMATCH", rejected.stderr)


if __name__ == "__main__":
    unittest.main()
