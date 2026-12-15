import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from lite.repo_audit import base_recheck, native_coverage as audit
from lite.repo_audit import read_coverage as review
from lite.repo_audit.make_native import DELIMITER, payload, targets


HERE = Path(__file__).resolve().parent


class CoverageTest(unittest.TestCase):
    def test_candidate_directives_and_paste_block(self):
        conf = (HERE.parent / "candidate/generated/TIZEN_KantSU2e_Lite_Clang_build.conf").read_text()
        arm, x86 = (targets(conf, arch) for arch in audit.ARCHES)
        self.assertIn("clang-accel-x86_64-armv7l", arm)
        self.assertNotIn("clang-accel-x86_64-armv7l", x86)
        self.assertNotIn("qemu-accel-x86_64-aarch64", arm)
        self.assertIn("gcc-warning-build-env", arm)
        self.assertNotIn("gcc-warning-build-env", x86)
        for selected in (arm, x86):
            self.assertTrue({"clang", "llvm-devel", "llvm", "libllvm", "perl", "rpm-build"} <= selected.keys())
            self.assertTrue(any("VMinstall" in label for label in selected["perl"]))
        data = payload()
        paste = (HERE / "native-base-20261022.1-command.txt").read_bytes()
        header, embedded = paste.split(b" <<'" + DELIMITER + b"'\n", 1)
        self.assertEqual(embedded, data + DELIMITER + b"\n")
        self.assertIn(hashlib.sha256(data).hexdigest().encode(), header)
        subprocess.run(["bash", "-n"], input=paste, check=True)
        env = {"__name__": "workstation_fixture"}
        exec(compile(data, "native-fixture", "exec"), env)
        self.assertEqual(env["TARGETS"]["armv7l"], arm)

    def test_qb_base_reports_each_architecture_and_target_arch_accelerators(self):
        calls = []
        def fixture(source, capabilities):
            calls.append(source)
            arch = "armv7l" if "armv7l" in source else "x86_64"
            return {"status": "checked", "repomd_sha256": "fixture", "requirements": {
                name: {"status": "checked", "providers": [[name, "0.4-1.1", arch, "EQ", "0.4-1.1", True, "p.rpm"]]}
                for name in capabilities}}
        inventory = {"sha256": audit.CONF_SHA, "armv7l": {"clang-accel-x86_64-armv7l": ["Preinstall"]},
                     "x86_64": {"clang": ["Support"]}}
        result = base_recheck.base_recheck(inventory, fixture)
        self.assertTrue(result["all_resolve"])
        self.assertIn("clang-accel-x86_64-armv7l 0.4-1.1 (armv7l)", review.render_base(result, "fixture"))
        self.assertEqual(calls, [base_recheck.QB_BASE + f"repos/base/{arch}/packages/" for arch in audit.ARCHES])

    def test_extract_requirements_from_multiple_solver_lines(self):
        raw = (b"[ 1s] nothing provides shared-mime-info needed by libgio\n"
               b"  nothing provides libssl.so.3()(64bit) >= 3.1 needed by test\n"
               b"nothing provides /usr/bin/dbus-send, nothing provides pkgconfig(extra)\n"
               b"have choice for dbus(x86-64) needed by x: dbus dbus-compat\n"
               b"unresolvable: dependency report incomplete\n")
        rows, manual = audit.diagnostics(raw)
        self.assertEqual([row[1] for row in rows],
                         ["shared-mime-info", "libssl.so.3()(64bit) >= 3.1", "/usr/bin/dbus-send",
                          "pkgconfig(extra)", "dbus(x86-64)"])
        self.assertEqual(audit.requirement(rows[1][1]), ("libssl.so.3()(64bit)", "GE", "3.1"))
        self.assertIsNone(audit.requirement("(dbus or dbus-broker)"))
        self.assertEqual(len(manual), 1)

    def test_verified_primary_providers_versions_filelists_and_corruption(self):
        primary = b'''<metadata xmlns="http://linux.duke.edu/metadata/common"
                               xmlns:rpm="http://linux.duke.edu/metadata/rpm" packages="1">
          <package type="rpm"><name>dbus-compat</name><arch>armv7l</arch>
            <version epoch="1" ver="1.12" rel="8"/><location href="armv7l/dbus-compat.rpm"/>
            <format><rpm:provides>
              <rpm:entry name="dbus" flags="EQ" epoch="1" ver="1.12" rel="8"/>
              <rpm:entry name="dbus-legacy"/>
            </rpm:provides></format>
          </package></metadata>'''
        filelists = b'''<filelists xmlns="http://linux.duke.edu/metadata/filelists" packages="1">
          <package pkgid="id" name="dbus-compat" arch="armv7l"><version epoch="1" ver="1.12" rel="8"/>
            <file>/usr/bin/dbus-send</file></package></filelists>'''
        with tempfile.TemporaryDirectory(dir=HERE) as location:
            root = Path(location)
            rp = root / "repodata"
            rp.mkdir()
            parts = []
            for label, raw in (("primary", primary), ("filelists", filelists)):
                compressed = gzip.compress(raw)
                href = f"{label}.xml.gz"
                (rp / href).write_bytes(compressed)
                parts.append(f'<data type="{label}"><location href="repodata/{href}"/>'
                             f'<checksum type="sha256">{audit.digest(compressed)}</checksum>'
                             f'<open-checksum type="sha256">{audit.digest(raw)}</open-checksum>'
                             f'<open-size>{len(raw)}</open-size></data>')
            (rp / "repomd.xml").write_text('<repomd xmlns="http://linux.duke.edu/metadata/repo">'
                                          + "".join(parts) + '</repomd>')
            queries = ["dbus >= 1:1.12", "dbus > 1:1.99", "dbus-compat", "dbus-legacy = 1.0",
                       "/usr/bin/dbus-send", "missing"]
            found = audit.repository(root, queries, audit.RPMVersion())["requirements"]
            self.assertEqual(found["dbus >= 1:1.12"]["providers"][0][:6],
                             ["dbus-compat", "1:1.12-8", "armv7l", "EQ", "1:1.12-8", True])
            self.assertIs(found["dbus > 1:1.99"]["providers"][0][5], False)
            self.assertIsNone(found["dbus-legacy = 1.0"]["providers"][0][5])
            self.assertEqual(found["/usr/bin/dbus-send"]["providers"][0][-1], "filelists")
            self.assertEqual(found["missing"], {"status": "checked", "providers": []})
            (rp / "primary.xml.gz").write_bytes(b"wrong content")
            with self.assertRaisesRegex(ValueError, "checksum"):
                audit.repository(root, queries, audit.RPMVersion())

    def test_base_decision_separates_provider_gap_from_unavailable_evidence(self):
        wanted = {arch: {name: ["Clang"] for name in review.TOOLCHAIN} for arch in audit.ARCHES}
        wanted["armv7l"].update({review.ACCEL: ["Preinstall"], "dbus": ["PM capability check"]})
        result = {"schema": audit.SCHEMA, "gbs_summary_sha256": audit.GBS_SHA, "buildconf_sha256": audit.CONF_SHA,
                  "repos": {}, "queries": wanted, "log_issues": []}
        for arch, queries in wanted.items():
            for label in review.LABELS:
                needs = {}
                for name in queries:
                    present = label == "gcc-lite-base" and name != "clang"
                    provider_arch = "x86_64" if name == review.ACCEL else arch
                    needs[name] = {"status": "checked", "providers":
                                   [[name, "1.2-3", provider_arch, "", "", True, "x.rpm"]] if present else []}
                result["repos"][f"{label}/{arch}"] = {"status": "checked", "requirements": needs}
        self.assertIn("OBS migration is on the critical path", review.decision(result)[2])
        self.assertIn("dbus 1.2-3 (armv7l)", review.render(result, "fixture"))
        copy = json.loads(json.dumps(result))
        copy["repos"]["gcc-lite-base/armv7l"]["status"] = "unavailable"
        self.assertIn("blocks a Base decision", review.decision(copy)[2])


if __name__ == "__main__":
    unittest.main()
