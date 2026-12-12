import os
from pathlib import Path
import shutil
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

    def test_package_roster_and_deterministic_candidates(self):
        arm = gbs.roster(b'<package revision="//TIZEN/libmm-common/...@2"/>\n'
                         b'<package revision="//TIZEN/tv-viewer-app/...@3"/>')
        x86 = gbs.roster(b'<packages><package revision="//TIZEN/gcc-warning-build-env/...@19"/>'
                         b'<package revision="//TIZEN/abc/...@33"/></packages>')
        result = gbs.choose_sources(arm, x86)
        self.assertEqual(result["product-lib"], ["//TIZEN/libmm-common"])
        self.assertEqual(result["org.tizen.tv-viewer"], ["//TIZEN/tv-viewer-app"])
        self.assertEqual(result["x86_64-package"], ["//TIZEN/gcc-warning-build-env", "//TIZEN/abc"])
        with self.assertRaisesRegex(ValueError, "ambiguous CL"):
            gbs.roster(b'<package revision="//TIZEN/libmm-common/...@2"/>\n'
                       b'<package revision="//TIZEN/libmm-common/...@3"/>')

    def test_qb_fallback_replaces_product_for_both_arches(self):
        def fetch(url):
            if url.startswith(gbs.PRODUCT) and "x86_64" in url:
                raise HTTPError(url, 410, "expired", None, None)
            return f"<repomd>{url}</repomd>".encode()
        with patch.object(gbs, "fetch", side_effect=fetch):
            chosen, urls, hashes = gbs.repository_inputs(self.work)
        self.assertEqual(chosen, gbs.FALLBACK)
        for arch in gbs.ARCHES:
            self.assertTrue(urls[f"base/{arch}"].startswith(gbs.BASE))
            self.assertTrue(urls[f"product/{arch}"].startswith(gbs.FALLBACK))
            self.assertIn(hashes[f"product/{arch}"], [gbs.file_sha(p) for p in self.work.glob("repomd-*")])
        with patch.object(gbs, "fetch", side_effect=HTTPError("http://fixture/", 403, "forbidden", None, None)):
            with self.assertRaises(HTTPError):
                gbs.repository_inputs(self.work)

    def test_p4_immutable_revision_print(self):
        root = "//TIZEN/[MAIN]/lib"
        data = [{"depotFile": root + "/foo%40bar", "rev": "3", "change": "5", "type": "text+x"}]
        seen = []
        def run(argv, **kwargs):
            seen.append(argv)
            Path(argv[4]).write_bytes(b"staged bytes")
            return subprocess.CompletedProcess(argv, 0, b"", b"")
        with patch.object(gbs, "p4_files", return_value=data), patch.object(gbs.subprocess, "run", side_effect=run):
            rows = gbs.print_head(root, self.work / "source")
        self.assertEqual(seen[0][:4], ["p4", "print", "-q", "-o"])
        self.assertEqual(seen[0][-1], root + "/foo%40bar#3")
        self.assertEqual(rows[0]["sha256"], gbs.digest(b"staged bytes"))
        self.assertTrue((self.work / "source/foo@bar").stat().st_mode & 0o111)
        with self.assertRaises(ValueError):
            gbs.relative_depot("a/../b")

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
        self.assertEqual(scope["resource"]("disasm_patch"),
                         (HERE.parent / "coreclr-diagnostics/fix-clang22-disasm-nontrivial-memcall.patch").read_bytes())
        tampered = command.replace(b"Local two-lane Lite GBS", b"Changed Lite GBS", 1)
        rejected = subprocess.run(["bash"], input=tampered, capture_output=True)
        self.assertEqual(rejected.returncode, 2)
        self.assertIn(b"LITE_PAYLOAD_SHA256_MISMATCH", rejected.stderr)


if __name__ == "__main__":
    unittest.main()
